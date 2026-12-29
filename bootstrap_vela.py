import os
import sys
import subprocess
from pathlib import Path

INSTALL_DIR = Path.home() / ".vela" / "vela-core"
GLOBAL_ENV_PATH = Path.home() / ".vela" / ".env"

FILES = {
    "pyproject.toml": r'''[build-system]
requires = ["setuptools>=68.0"]
build-backend = "setuptools.build_meta"

[project]
name = "vela-core"
version = "1.1.0"
description = "Vela Master Core, App Builder Skills, and PranAI CLI & SDK"
requires-python = ">=3.10"
dependencies = [
    "google-genai",
    "python-dotenv",
]

[project.scripts]
vela = "vela_core.cli:main"

[tool.setuptools.packages.find]
include = ["vela_core*"]
''',
    "vela_core/__init__.py": r'''from .engine import VelaEngine, DEFAULT_MODEL, GLOBAL_ENV_PATH

__all__ = ["VelaEngine", "DEFAULT_MODEL", "GLOBAL_ENV_PATH"]
''',
    "vela_core/engine.py": r'''import os
import re
import shlex
import shutil
import platform
import subprocess
import sys
from pathlib import Path
from importlib.metadata import version, PackageNotFoundError
from google import genai
from google.genai import types
from dotenv import load_dotenv

GLOBAL_ENV_PATH = Path.home() / ".vela" / ".env"
DEFAULT_MODEL = "gemini-3.8-flash"

IGNORE_DIRS = {
    ".git", ".venv", "venv", "node_modules", "__pycache__",
    ".pytest_cache", ".mypy_cache", "dist", "build",
}
PROTECTED_PARTS = {".git", ".env", ".venv", "venv", "node_modules", "__pycache__"}
ALLOWED_EXECUTABLES = {"python", "python3", "pytest", "pip", "npm", "npx", "node", "ruff"}


def load_vela_env(project_root: Path | None = None) -> None:
    if project_root:
        local_env = project_root / ".env"
        if local_env.exists():
            load_dotenv(dotenv_path=local_env, override=False)
    if GLOBAL_ENV_PATH.exists():
        load_dotenv(dotenv_path=GLOBAL_ENV_PATH, override=False)


class VelaEngine:
    """Vela Master Core + App Builder Skills + PranAI สำหรับสร้างและต่อยอดแอปจริง"""

    def __init__(self, project_root: str | Path = ".", model: str | None = None):
        self.root = Path(project_root).resolve()
        self.root.mkdir(parents=True, exist_ok=True)
        load_vela_env(self.root)
        self.model = model or os.getenv("VELA_MODEL", DEFAULT_MODEL)

        if not (os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")):
            raise RuntimeError(
                "ไม่พบ GEMINI_API_KEY หรือ GOOGLE_API_KEY "
                "(รัน `vela --set-key YOUR_API_KEY` เพื่อตั้งค่าถาวร)"
            )

        self.client = genai.Client()
        self.tools = self._build_tools()
        self.chat = self.client.chats.create(
            model=self.model,
            config=types.GenerateContentConfig(
                system_instruction=(
                    "คุณคือ Vela Master Core ที่บูรณาการ Vela App Builder Skills และ PranAI "
                    f"โฟลเดอร์โปรเจกต์ปัจจุบันคือ: {self.root}\n"
                    "แนวทางปฏิบัติ:\n"
                    "1. สำรวจไฟล์ที่มีอยู่จริงด้วย list_project_files / read_project_file ก่อนแก้ไขหรือต่อยอด\n"
                    "2. สร้างหรือแก้ไขไฟล์แอปจริงด้วย create_app_scaffold และ write_project_file\n"
                    "3. หลังเขียนโค้ดแอปแล้ว ให้ใช้ run_app_command รัน pytest หรือสคริปต์ตรวจสอบความถูกต้องเสมอ\n"
                    "4. ห้ามรัน dev server แบบเปิดค้างหน้าจอผ่าน run_app_command (ให้เทสผ่าน pytest/TestClient แทน)\n"
                    "5. ใช้ pranai_verify_source เมื่อต้องการข้อมูลไลบรารีหรือเอกสารล่าสุดจากเว็บ\n"
                    "ห้ามสมมติผลลัพธ์ที่ไม่ได้เกิดจากการเรียก tool จริง"
                ),
                tools=self.tools,
            ),
        )

    def _safe_path(self, relative_path: str = "") -> Path:
        clean = relative_path.strip().lstrip("/\\")
        target = (self.root / clean).resolve() if clean else self.root
        if target != self.root and self.root not in target.parents:
            raise ValueError("ไม่อนุญาตให้เข้าถึงเส้นทางนอกโปรเจกต์ปัจจุบัน")
        if target != self.root:
            for part in target.relative_to(self.root).parts:
                if part in PROTECTED_PARTS or part.startswith(".env"):
                    raise ValueError(f"ไม่อนุญาตให้เข้าถึงไฟล์/โฟลเดอร์ที่ป้องกันไว้: {part}")
        return target

    def _build_tools(self) -> list:
        engine = self

        def check_pranai_status() -> dict:
            """ตรวจสอบความพร้อมของระบบ PranAI, SDK, โมเดล และโฟลเดอร์โปรเจกต์"""
            try:
                sdk_ver = version("google-genai")
            except PackageNotFoundError:
                sdk_ver = "not-installed"
            return {
                "system": "PranAI & Vela Master Core",
                "ready": sdk_ver != "not-installed" and engine.root.exists(),
                "python_version": platform.python_version(),
                "google_genai_sdk": sdk_ver,
                "model": engine.model,
                "project_root": str(engine.root),
                "writable": os.access(engine.root, os.W_OK),
                "global_env_exists": GLOBAL_ENV_PATH.exists(),
            }

        def pranai_verify_source(query: str) -> dict:
            """ค้นหาและตรวจสอบข้อมูลล่าสุดพร้อมแหล่งอ้างอิงผ่าน Google Search Grounding

            Args:
                query: คำค้นหรือประเด็นที่ต้องการตรวจสอบ
            """
            res = engine.client.models.generate_content(
                model=engine.model,
                contents=query,
                config=types.GenerateContentConfig(
                    tools=[types.Tool(google_search=types.GoogleSearch())],
                ),
            )
            sources = []
            candidate = res.candidates[0] if res.candidates else None
            metadata = getattr(candidate, "grounding_metadata", None)
            chunks = getattr(metadata, "grounding_chunks", None) or []
            for chunk in chunks:
                web = getattr(chunk, "web", None)
                if web:
                    sources.append({
                        "title": getattr(web, "title", ""),
                        "uri": getattr(web, "uri", ""),
                    })
            return {"verified": len(sources) > 0, "summary": res.text, "sources": sources}

        def list_project_files(subpath: str = "", max_items: int = 200) -> dict:
            """แสดงรายการไฟล์ในโปรเจกต์ปัจจุบัน"""
            target = engine._safe_path(subpath)
            if not target.exists():
                return {"exists": False, "items": []}
            items = []
            for current_root, dirs, files in os.walk(target):
                dirs[:] = sorted(d for d in dirs if d not in IGNORE_DIRS and not d.startswith(".env"))
                for name in sorted(files):
                    if name.startswith(".env"):
                        continue
                    full_path = Path(current_root) / name
                    items.append(str(full_path.relative_to(engine.root)))
                    if len(items) >= max_items:
                        return {"exists": True, "truncated": True, "items": items}
            return {"exists": True, "truncated": False, "items": items}

        def read_project_file(relative_path: str, max_chars: int = 30000) -> dict:
            """อ่านเนื้อหาไฟล์ภายในโปรเจกต์ปัจจุบัน

            Args:
                relative_path: เส้นทางไฟล์เทียบจากโปรเจกต์
                max_chars: จำนวนตัวอักษรสูงสุดที่อ่าน
            """
            target = engine._safe_path(relative_path)
            if not target.is_file():
                return {"found": False, "path": relative_path}
            text = target.read_text(encoding="utf-8", errors="replace")
            return {
                "found": True,
                "path": str(target.relative_to(engine.root)),
                "truncated": len(text) > max_chars,
                "content": text[:max_chars],
            }

        def write_project_file(relative_path: str, content: str) -> dict:
            """สร้างหรือแก้ไขไฟล์ภายในโปรเจกต์ปัจจุบัน

            Args:
                relative_path: เส้นทางไฟล์เทียบจากโปรเจกต์
                content: เนื้อหาไฟล์ที่ต้องการบันทึก
            """
            target = engine._safe_path(relative_path)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding="utf-8")
            return {
                "status": "saved",
                "path": str(target.relative_to(engine.root)),
                "bytes": len(content.encode("utf-8")),
            }

        def create_app_scaffold(app_name: str = ".", app_type: str = "fastapi") -> dict:
            """สร้างโครงสร้างแอปที่รันและทดสอบได้จริง

            Args:
                app_name: ชื่อโฟลเดอร์แอป (ใส่ "." เพื่อสร้างในโฟลเดอร์โปรเจกต์ปัจจุบันโดยตรง)
                app_type: รูปแบบแอป ("fastapi", "cli", "agent")
            """
            if app_name.strip() == ".":
                app_root = engine.root
                display_name = engine.root.name
            else:
                safe_name = re.sub(r"[^a-zA-Z0-9_-]", "-", app_name).strip("-")
                if not safe_name:
                    return {"status": "error", "message": "ชื่อแอปไม่ถูกต้อง"}
                app_root = engine._safe_path(safe_name)
                display_name = safe_name

            for d in ("src", "tests"):
                (app_root / d).mkdir(parents=True, exist_ok=True)

            if app_type == "fastapi":
                files = {
                    "requirements.txt": "fastapi\nuvicorn\nhttpx\npytest\n",
                    "src/__init__.py": "",
                    "src/app.py": (
                        "from fastapi import FastAPI\n"
                        "from fastapi.responses import HTMLResponse\n\n"
                        f'app = FastAPI(title="{display_name}")\n\n'
                        '@app.get("/", response_class=HTMLResponse)\n'
                        "def home():\n"
                        f'    return "<h1>{display_name}</h1><p>Powered by Vela Master Core</p>"\n\n'
                        '@app.get("/api/health")\n'
                        "def health():\n"
                        '    return {"status": "ok", "app": "' + display_name + '"}\n'
                    ),
                    "tests/test_app.py": (
                        "from fastapi.testclient import TestClient\n"
                        "from src.app import app\n\n"
                        "client = TestClient(app)\n\n"
                        "def test_health():\n"
                        '    res = client.get("/api/health")\n'
                        "    assert res.status_code == 200\n"
                        '    assert res.json()["status"] == "ok"\n'
                    ),
                }
            elif app_type == "agent":
                files = {
                    "requirements.txt": "vela-core\npytest\n",
                    "src/__init__.py": "",
                    "src/main.py": (
                        "from vela_core import VelaEngine\n\n"
                        "def run_task(prompt: str) -> str:\n"
                        '    with VelaEngine(project_root=".") as vela:\n'
                        "        return vela.ask(prompt)\n\n"
                        'if __name__ == "__main__":\n'
                        '    print(run_task("ตรวจสอบสถานะระบบและสรุปไฟล์ในโปรเจกต์"))\n'
                    ),
                    "tests/test_app.py": (
                        "import src.main\n\n"
                        "def test_import():\n"
                        "    assert callable(src.main.run_task)\n"
                    ),
                }
            else:
                files = {
                    "requirements.txt": "pytest\n",
                    "src/__init__.py": "",
                    "src/main.py": (
                        "def main() -> str:\n"
                        f'    return "Hello from {display_name}"\n\n'
                        'if __name__ == "__main__":\n'
                        "    print(main())\n"
                    ),
                    "tests/test_app.py": (
                        "from src.main import main\n\n"
                        "def test_main():\n"
                        '    assert "Hello" in main()\n'
                    ),
                }

            created = []
            for rel, body in files.items():
                fp = app_root / rel
                if not fp.exists():
                    fp.write_text(body, encoding="utf-8")
                    created.append(str(fp.relative_to(engine.root)))
            return {
                "status": "completed",
                "app_name": display_name,
                "app_type": app_type,
                "created_files": created,
            }

        def run_app_command(command: str, timeout_sec: int = 60) -> dict:
            """รันคำสั่งทดสอบ บิลด์ หรือติดตั้งแพ็กเกจจริงภายในโฟลเดอร์โปรเจกต์ (รองรับ python, pytest, pip, npm, npx, node, ruff)

            Args:
                command: คำสั่งที่ต้องการรัน เช่น "pytest" หรือ "python src/main.py"
                timeout_sec: เวลาสูงสุดต่อการรัน (วินาที, สูงสุด 120)
            """
            parts = shlex.split(command, posix=(os.name != "nt"))
            if not parts:
                return {"ok": False, "error": "คำสั่งว่างเปล่า"}

            exe_name = Path(parts[0]).name.lower()
            if exe_name not in ALLOWED_EXECUTABLES:
                return {
                    "ok": False,
                    "error": f"ไม่อนุญาตคำสั่ง `{exe_name}` (อนุญาตเฉพาะ: {sorted(ALLOWED_EXECUTABLES)})",
                }

            if exe_name in {"python", "python3"}:
                cmd = [sys.executable, *parts[1:]]
            elif exe_name == "pip":
                cmd = [sys.executable, "-m", "pip", *parts[1:]]
            elif exe_name == "pytest":
                cmd = [sys.executable, "-m", "pytest", *parts[1:]]
            else:
                resolved = shutil.which(parts[0])
                if not resolved:
                    return {"ok": False, "error": f"ไม่พบโปรแกรม `{parts[0]}` ในเครื่อง"}
                cmd = [resolved, *parts[1:]]

            try:
                proc = subprocess.run(
                    cmd,
                    cwd=str(engine.root),
                    capture_output=True,
                    text=True,
                    timeout=min(max(timeout_sec, 5), 120),
                )
                return {
                    "ok": proc.returncode == 0,
                    "returncode": proc.returncode,
                    "stdout": proc.stdout[-8000:],
                    "stderr": proc.stderr[-8000:],
                }
            except subprocess.TimeoutExpired:
                return {"ok": False, "error": f"คำสั่งใช้เวลานานเกิน {timeout_sec} วินาที"}

        return [
            check_pranai_status,
            pranai_verify_source,
            list_project_files,
            read_project_file,
            write_project_file,
            create_app_scaffold,
            run_app_command,
        ]

    def ask(self, prompt: str) -> str:
        response = self.chat.send_message(prompt)
        return response.text or ""

    def close(self) -> None:
        self.client.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self.close()
''',
    "vela_core/cli.py": r'''import os
import sys
import json
import argparse
from .engine import VelaEngine, GLOBAL_ENV_PATH, DEFAULT_MODEL


def save_global_api_key(api_key: str) -> None:
    GLOBAL_ENV_PATH.parent.mkdir(parents=True, exist_ok=True)
    lines = []
    if GLOBAL_ENV_PATH.exists():
        lines = [
            line for line in GLOBAL_ENV_PATH.read_text(encoding="utf-8").splitlines()
            if not line.startswith("GEMINI_API_KEY=")
        ]
    lines.append(f"GEMINI_API_KEY={api_key.strip()}")
    GLOBAL_ENV_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    if os.name != "nt":
        os.chmod(GLOBAL_ENV_PATH, 0o600)
    print(f"✅ บันทึก API Key ถาวรไว้ที่: {GLOBAL_ENV_PATH}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Vela Master Core + App Builder + PranAI CLI")
    parser.add_argument("prompt", nargs="*", help="คำสั่งที่ต้องการให้ Vela ทำงานทันที")
    parser.add_argument("--root", default=".", help="โฟลเดอร์โปรเจกต์เป้าหมาย (ค่าเริ่มต้น: ปัจจุบัน)")
    parser.add_argument("--model", default=None, help=f"ระบุโมเดล (ค่าเริ่มต้น: {DEFAULT_MODEL})")
    parser.add_argument("--set-key", dest="api_key", help="บันทึก GEMINI_API_KEY แบบถาวร")
    parser.add_argument("--status", action="store_true", help="ตรวจสอบสถานะระบบทันที")
    args = parser.parse_args()

    if args.api_key:
        save_global_api_key(args.api_key)
        return

    try:
        with VelaEngine(project_root=args.root, model=args.model) as vela:
            if args.status:
                print(json.dumps(vela.tools[0](), ensure_ascii=False, indent=2))
                return

            if args.prompt:
                print(vela.ask(" ".join(args.prompt)))
                return

            print(f"🚀 Vela Master Core พร้อมใช้งาน (โมเดล: {vela.model})")
            print(f"📁 โปรเจกต์ที่เชื่อมต่อ: {vela.root}")
            print("พิมพ์คำสั่งเพื่อสร้าง/แก้ไข/ทดสอบแอป หรือพิมพ์ 'exit' เพื่อออก\n")

            while True:
                user_input = input("คุณ > ").strip()
                if not user_input:
                    continue
                if user_input.lower() in {"exit", "quit", "q"}:
                    print("👋 ปิดระบบ Vela เรียบร้อย")
                    break
                print(f"\nVela > {vela.ask(user_input)}\n")

    except Exception as e:
        print(f"❌ เกิดข้อผิดพลาด: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
''',
}


def main():
    print(f"📦 กำลังสร้างระบบ Vela Core ที่: {INSTALL_DIR}")
    for rel_path, content in FILES.items():
        target = INSTALL_DIR / rel_path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")

    print("⚙️ กำลังติดตั้ง vela-core แบบถาวรลงในระบบ...")
    subprocess.run(
        [sys.executable, "-m", "pip", "install", "-e", str(INSTALL_DIR)],
        check=True,
    )

    has_key = bool(os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY"))
    if not has_key and GLOBAL_ENV_PATH.exists():
        has_key = "GEMINI_API_KEY=" in GLOBAL_ENV_PATH.read_text(encoding="utf-8")

    if not has_key:
        key = input("🔑 ใส่ GEMINI_API_KEY เพื่อบันทึกถาวร (หรือกด Enter เพื่อข้ามไปตั้งทีหลัง): ").strip()
        if key:
            GLOBAL_ENV_PATH.parent.mkdir(parents=True, exist_ok=True)
            GLOBAL_ENV_PATH.write_text(f"GEMINI_API_KEY={key}\n", encoding="utf-8")
            if os.name != "nt":
                os.chmod(GLOBAL_ENV_PATH, 0o600)
            print(f"✅ บันทึก API Key ถาวรไว้ที่ {GLOBAL_ENV_PATH}")

    print("\n🎉 ติดตั้งระบบ Vela Master Core ถาวรเสร็จสมบูรณ์!")
    print("👉 คำสั่งใช้งานทันทีในโฟลเดอร์โปรเจกต์ของคุณ:")
    print("   vela --status")
    print('   vela "สร้างเว็บแอพ FastAPI ชื่อ my-app พร้อมระบบทดสอบแล้วรัน pytest ให้ผ่าน"')


if __name__ == "__main__":
    main()

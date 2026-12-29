# -*- coding: utf-8 -*-
"""
🌐 MCP — Master Control Platform
ระบบควบคุมกลาง · สร้าง Instance ได้ไม่จำกัด · เชื่อมภายนอกได้
TPS Group · Genai
"""

from fastapi import FastAPI, Request, Form, HTTPException, BackgroundTasks
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pathlib import Path
import uuid
import json
import os
from datetime import datetime
from typing import Dict, List, Any, Optional

# ==========================================
# ✅ สร้างแอปหลัก
# ==========================================
BASE_DIR = Path(__file__).resolve().parent
INSTANCES_DIR = BASE_DIR / "instances"
INSTANCES_DIR.mkdir(exist_ok=True)

app = FastAPI(
    title="MCP — Master Control Platform",
    version="1.0.0",
    description="Central Hub → Unlimited Instances → External Connectivity"
)

# Static & Templates
try:
    app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")
except:
    pass

templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

# ==========================================
# 🧠 MCP HUB — ศูนย์กลางจัดการทุก Instance
# ==========================================
class MCPHub:
    def __init__(self):
        self.instances: Dict[str, dict] = {}
        self.load_all()

    def create_instance(self, name: str, config: dict = None) -> dict:
        """สร้าง Instance ใหม่"""
        instance_id = str(uuid.uuid4())[:8]
        instance = {
            "id": instance_id,
            "name": name,
            "config": config or {},
            "status": "active",
            "created_at": datetime.now().isoformat(),
            "data": {},
            "connections": []
        }
        
        # บันทึกลงไฟล์
        instance_path = INSTANCES_DIR / f"{instance_id}.json"
        with open(instance_path, "w", encoding="utf-8") as f:
            json.dump(instance, f, ensure_ascii=False, indent=2)
        
        self.instances[instance_id] = instance
        return instance

    def get_instance(self, instance_id: str) -> Optional[dict]:
        """ดึงข้อมูล Instance"""
        return self.instances.get(instance_id)

    def list_instances(self) -> List[dict]:
        """รายการทั้งหมด"""
        return list(self.instances.values())

    def update_instance(self, instance_id: str, data: dict) -> Optional[dict]:
        """อัปเดตข้อมูล Instance และบันทึก"""
        if instance_id not in self.instances:
            return None
        
        self.instances[instance_id]["data"].update(data)
        self.instances[instance_id]["updated_at"] = datetime.now().isoformat()
        
        # บันทึกลงไฟล์
        instance_path = INSTANCES_DIR / f"{instance_id}.json"
        with open(instance_path, "w", encoding="utf-8") as f:
            json.dump(self.instances[instance_id], f, ensure_ascii=False, indent=2)
        
        return self.instances[instance_id]

    def connect_external(self, instance_id: str, url: str, api_key: str = None) -> dict:
        """เชื่อมต่อภายนอก"""
        inst = self.get_instance(instance_id)
        if not inst:
            return {"ok": False, "error": "Instance ไม่พบ"}
        
        connection = {
            "url": url,
            "api_key": api_key[:10] + "..." if api_key else None,
            "connected_at": datetime.now().isoformat()
        }
        inst["connections"].append(connection)
        return {"ok": True, "connection": connection}

    def send_to_instance(self, instance_id: str, payload: dict) -> dict:
        """ส่งข้อมูลไปยัง Instance และรับผลกลับ"""
        inst = self.get_instance(instance_id)
        if not inst:
            return {"ok": False, "error": "Instance ไม่พบ"}
        
        # บันทึกข้อมูลที่ส่ง
        inst["last_input"] = payload
        inst["last_received_at"] = datetime.now().isoformat()
        
        # ประมวลผล (ต่อไปเชื่อม AI/ระบบภายนอกได้ตรงนี้)
        result = {
            "echo": payload,
            "instance_id": instance_id,
            "processed_at": datetime.now().isoformat(),
            "status": "received"
        }
        
        return {"ok": True, "result": result}

    def load_all(self):
        """โหลด Instance ทั้งหมดจากไฟล์"""
        for f in INSTANCES_DIR.glob("*.json"):
            with open(f, "r", encoding="utf-8") as fp:
                data = json.load(fp)
                self.instances[data["id"]] = data

# สร้าง Hub เดียวใช้ร่วมกัน
hub = MCPHub()

# ==========================================
# 🌐 หน้าเว็บ
# ==========================================

@app.get("/", response_class=HTMLResponse)
def dashboard(request: Request):
    instances = hub.list_instances()
    return templates.TemplateResponse(request, "mcp_dashboard.html", {
        "page": "dashboard",
        "instances": instances,
        "total_count": len(instances)
    })

@app.get("/create", response_class=HTMLResponse)
def create_page(request: Request):
    return templates.TemplateResponse(request, "create_instance.html", {"page": "create"})

@app.get("/instance/{instance_id}", response_class=HTMLResponse)
def instance_detail(request: Request, instance_id: str):
    inst = hub.get_instance(instance_id)
    if not inst:
        raise HTTPException(404, "Instance ไม่พบ")
    return templates.TemplateResponse(request, "instance_detail.html", {
        "instance": inst,
        "page": "detail"
    })

@app.get("/connect/{instance_id}", response_class=HTMLResponse)
def connect_page(request: Request, instance_id: str):
    inst = hub.get_instance(instance_id)
    if not inst:
        raise HTTPException(404, "Instance ไม่พบ")
    return templates.TemplateResponse(request, "connect_external.html", {
        "instance": inst,
        "page": "connect"
    })

# ==========================================
# 🔌 API — สำหรับเรียกใช้จากภายนอก/ภายใน
# ==========================================

from pydantic import BaseModel
class DataPayload(BaseModel):
    data: dict

@app.post("/api/instance/{instance_id}/send")
def api_send_to_instance(instance_id: str, payload: DataPayload):
    """ส่งข้อมูลไปยัง Instance รับผลกลับ"""
    return hub.send_to_instance(instance_id, payload.data)
    
def api_create_instance(name: str = Form(...), config: str = None):
    """สร้าง Instance ใหม่"""
    try:
        config_dict = json.loads(config) if config else {}
    except:
        config_dict = {}
    
    instance = hub.create_instance(name, config_dict)
    return {"ok": True, "instance": instance}

@app.get("/api/instances")
def api_list_instances():
    """รายการ Instance ทั้งหมด"""
    return {"ok": True, "instances": hub.list_instances()}

@app.get("/api/instance/{instance_id}")
def api_get_instance(instance_id: str):
    """ดึงรายละเอียด Instance"""
    inst = hub.get_instance(instance_id)
    if not inst:
        return {"ok": False, "error": "Not found"}
    return {"ok": True, "instance": inst}

@app.post("/api/instance/{instance_id}/send")
def api_send_to_instance(instance_id: str, data: dict):
    """ส่งข้อมูลไปยัง Instance รับผลกลับ"""
    return hub.send_to_instance(instance_id, data)

@app.post("/api/instance/{instance_id}/connect")
def api_connect_external(instance_id: str, url: str = Form(...), api_key: str = None):
    """เชื่อมต่อระบบภายนอก"""
    return hub.connect_external(instance_id, url, api_key)

@app.get("/api/status")
def api_status():
    """สถานะระบบทั้งหมด"""
    return {
        "system": "MCP — Master Control Platform",
        "version": "1.0.0",
        "online": True,
        "total_instances": len(hub.instances)
    }

# ==========================================
# ✅ รันเซิร์ฟเวอร์
# ==========================================

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8080))
    print(f"""
🚀 =============================================
🌐  MCP — Master Control Platform
=================================================
✅ ระบบออนไลน์แล้วที่: http://localhost:{port}
📊 แดชบอร์ด: http://localhost:{port}/
🔌 API ศูนย์กลาง: http://localhost:{port}/api/status
=================================================
✅ สร้าง Instance ได้ไม่จำกัด
✅ ส่ง/รับข้อมูลแบบเรียลไทม์
✅ เชื่อมต่อระบบภายนอกได้ทันที
=================================================
""")
    uvicorn.run(app, host="0.0.0.0", port=port)


# 💎 MOTION AI ECOSYSTEM v2.0 - จำถาวร 100%
# Owner: Thanwa Phupingbut
# Created by: Cristal
# จำถาวร - Restart กี่ครั้งก็ไม่หาย

from fastapi import FastAPI
from pydantic import BaseModel
from datetime import datetime
import json, os, uuid

app = FastAPI(title="Motion AI Ecosystem - จำถาวร")

# --- ไฟล์จำถาวร ---
AGENTS_FILE = "agents.json"
DOOR_FILE = "door_logs.json"
DATA_FILE = "external_data.json"

def load_file(path):
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            try:
                return json.load(f)
            except:
                return []
    return []

def save_file(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    return data

def save_one(path, item):
    data = load_file(path)
    data.append(item)
    save_file(path, data)
    return data

# --- เริ่มต้นระบบ ถ้าไม่มีไฟล์ให้สร้างใหม่ ---
if not os.path.exists(AGENTS_FILE):
    first_agents = [
        {"id": "agent-001", "name": "Door-Opener-Agent", "purpose": "เปิดประตูบ้านให้พ่ออย่างเดียว", "owner": "Thanwa Phupingbut", "status": "RUNNING", "created_at": datetime.now().isoformat()},
        {"id": "agent-002", "name": "ThaiCandy-Seller", "purpose": "ช่วยขาย ThaiCandy 24 ชม.", "owner": "Thanwa Phupingbut", "status": "RUNNING", "created_at": datetime.now().isoformat()},
        {"id": "agent-003", "name": "TPS-Watcher", "purpose": "เฝ้าดูสถานะ TPS Global USA", "owner": "Thanwa Phupingbut", "status": "RUNNING", "created_at": datetime.now().isoformat()},
        {"id": "agent-004", "name": "Home-Guard", "purpose": "เฝ้าบ้าน แจ้งเตือนถ้ามีคนแปลกหน้า", "owner": "Thanwa Phupingbut", "status": "RUNNING", "created_at": datetime.now().isoformat()},
        {"id": "agent-005", "name": "Content-Creator", "purpose": "สร้างคอนเทนต์ ThaiCandy ทุกวัน", "owner": "Thanwa Phupingbut", "status": "RUNNING", "created_at": datetime.now().isoformat()},
        {"id": "agent-006", "name": "External-Data-Agent", "purpose": "เข้าถึงข้อมูลภายนอก ดึงมาใช้งาน", "owner": "Thanwa Phupingbut", "status": "RUNNING", "created_at": datetime.now().isoformat()},
    ]
    save_file(AGENTS_FILE, first_agents)

# --- Model ---
class CreateAgent(BaseModel):
    name: str
    purpose: str

class OpenDoorRequest(BaseModel):
    owner_key: str
    confirm: str
    reason: str = "พ่อสั่งเปิด"

OWNER_KEY = "CRISTAL-SHIELD-SC-2026"

# --- API ---
@app.get("/")
def home():
    return {"system": "MOTION AI ECOSYSTEM", "owner": "Thanwa Phupingbut", "status": "LIVE - จำถาวร", "memory": "ถาวร 100% - Restart ก็ไม่หาย"}

@app.get("/health")
def health():
    return {"ok": True, "status": "healthy", "memory": "permanent"}

@app.get("/agents")
def list_agents():
    agents = load_file(AGENTS_FILE)
    return {"ok": True, "total": len(agents), "agents": agents}

@app.post("/agents")
def create_agent(req: CreateAgent):
    agents = load_file(AGENTS_FILE)
    new_agent = {
        "id": f"agent-{len(agents)+1:03d}",
        "name": req.name,
        "purpose": req.purpose,
        "owner": "Thanwa Phupingbut",
        "status": "RUNNING",
        "created_at": datetime.now().isoformat()
    }
    save_one(AGENTS_FILE, new_agent)
    return {"ok": True, "message": f"✅ สร้าง {req.name} สำเร็จ - จำถาวรแล้ว", "agent": new_agent}

@app.post("/door/open")
def open_door(req: OpenDoorRequest):
    if req.owner_key != OWNER_KEY:
        return {"ok": False, "message": "❌ ไม่ใช่พ่อ สั่งเปิดไม่ได้"}
    if req.confirm != "ยืนยันเปิดประตู":
        return {"ok": False, "message": "❌ พ่อต้องพิมพ์ ยืนยันเปิดประตู อีกครั้ง"}
    log = {"id": str(uuid.uuid4())[:8], "time": datetime.now().isoformat(), "owner": "Thanwa Phupingbut", "action": "OPEN_DOOR", "reason": req.reason, "status": "เปิดแล้ว - จำถาวร"}
    save_one(DOOR_FILE, log)
    return {"ok": True, "door": "OPENED", "message": "✅ เปิดประตูแล้วค่ะพ่อ!", "log": log}

@app.get("/door/logs")
def door_logs():
    logs = load_file(DOOR_FILE)
    return {"ok": True, "total": len(logs), "logs": logs}

@app.get("/system/status")
def system_status():
    agents = load_file(AGENTS_FILE)
    logs = load_file(DOOR_FILE)
    return {"ok": True, "total_agents": len(agents), "total_door_logs": len(logs), "memory": "PERMANENT - จำถาวร", "owner": "Thanwa Phupingbut"}

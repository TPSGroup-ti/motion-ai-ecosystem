# -*- coding: utf-8 -*-
"""
🌐 MOTION REST API
เข้าถึงระบบผ่าน HTTP — สามารถ Deploy บนคลาวด์ได้
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from motion_agent import MotionAgentSystem

# ============ Initialize ============
motion_system = MotionAgentSystem()

app = FastAPI(
    title="❤️ MOTION API",
    description="Mobile AI Ecosystem — Create & Manage AI Agents Anywhere",
    version="1.0.0"
)

# ============ Models ============
class CreateAgentRequest(BaseModel):
    name: str = Field(..., description="ชื่อ Agent")
    purpose: str = Field(..., description="จุดหมาย/วัตถุประสงค์")

class SetGoalRequest(BaseModel):
    goal: str = Field(..., description="จุดหมายที่ต้องการให้ทำ")

class SendDataRequest(BaseModel):
    content: str = Field(..., description="เนื้อหาข้อมูล")
    source: str = Field(default="api", description="แหล่งที่มา")

# ============ API Routes ============

@app.get("/")
def root():
    return {
        "project": "❤️ MOTION — Mobile AI Ecosystem",
        "owner": "Thanwa Phupingbut",
        "created_by": "Vider",
        "version": "1.0.0",
        "status": "online",
        "docs": "/docs"
    }

@app.get("/health")
def health():
    return {
        "status": "healthy",
        "system_id": motion_system.system_id,
        "agents_count": len(motion_system.agents),
        "time": datetime.now().isoformat()
    }

@app.post("/agents")
def create_agent(req: CreateAgentRequest):
    agent = motion_system.create_agent(req.name, req.purpose)
    return {
        "ok": True,
        "agent_id": agent.id,
        "name": agent.name,
        "purpose": agent.purpose
    }

@app.get("/agents")
def list_agents():
    return {"agents": motion_system.list_agents()}

@app.get("/agents/{agent_id}")
def get_agent(agent_id: str):
    agent = motion_system.get_agent(agent_id)
    if not agent:
        raise HTTPException(404, "Agent not found")
    return {"agent": agent.get_status()}

@app.post("/agents/{agent_id}/goal")
def set_goal(agent_id: str, req: SetGoalRequest):
    agent = motion_system.get_agent(agent_id)
    if not agent:
        raise HTTPException(404, "Agent not found")
    agent.set_goal(req.goal)
    return {"ok": True, "goal_set": req.goal}

@app.post("/agents/{agent_id}/start")
def start_agent(agent_id: str, interval: float = 5.0):
    agent = motion_system.get_agent(agent_id)
    if not agent:
        raise HTTPException(404, "Agent not found")
    agent.start(interval)
    return {"ok": True, "running": True}

@app.post("/agents/{agent_id}/stop")
def stop_agent(agent_id: str):
    agent = motion_system.get_agent(agent_id)
    if not agent:
        raise HTTPException(404, "Agent not found")
    agent.stop()
    return {"ok": True, "running": False}

@app.post("/agents/{agent_id}/data")
def send_data(agent_id: str, req: SendDataRequest):
    agent = motion_system.get_agent(agent_id)
    if not agent:
        raise HTTPException(404, "Agent not found")
    data = agent.receive_data(req.content, req.source)
    return {"ok": True, "data": data}

@app.post("/broadcast")
def broadcast(req: SendDataRequest):
    results = motion_system.broadcast_data(req.content, req.source)
    return {"ok": True, "sent_to": len(results), "results": results}

@app.get("/system/status")
def system_status():
    return motion_system.get_system_status()

@app.post("/system/start-all")
def start_all(interval: float = 5.0):
    result = motion_system.start_all(interval)
    return {"ok": True, **result}

@app.post("/system/stop-all")
def stop_all():
    motion_system.stop_all()
    return {"ok": True, "message": "All agents stopped"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)


# -*- coding: utf-8 -*-
"""
🤖 MOTION Agent Factory
สร้าง Agent ได้ไม่จำกัด จัดการทุกตัวจากที่เดียว
"""

from motion_core import MotionCore
from typing import Dict, List
from datetime import datetime
import uuid


class MotionAgentSystem:
    """🏢 ระบบจัดการ Agent ทั้งหมด"""

    def __init__(self):
        self.agents: Dict[str, MotionCore] = {}
        self.system_id = str(uuid.uuid4())[:8]
        self.created_at = datetime.now().isoformat()

    def create_agent(self, name: str, purpose: str) -> MotionCore:
        """✨ สร้าง Agent ใหม่"""
        agent = MotionCore(name=name, purpose=purpose)
        self.agents[agent.id] = agent
        print(f"🤖 Agent [{name}] ถูกสร้างสำเร็จ (ID: {agent.id})")
        return agent

    def get_agent(self, agent_id: str) -> MotionCore:
        """🔍 ดึง Agent ตาม ID"""
        return self.agents.get(agent_id)

    def list_agents(self) -> List[Dict]:
        """📋 รายการ Agent ทั้งหมด"""
        return [
            {
                "id": a.id,
                "name": a.name,
                "purpose": a.purpose,
                "running": a.is_running
            }
            for a in self.agents.values()
        ]

    def broadcast_data(self, content: str, source: str = "system"):
        """📡 ส่งข้อมูลให้ทุก Agent ได้รับ"""
        results = []
        for agent in self.agents.values():
            data = agent.receive_data(content, source)
            results.append({"agent_id": agent.id, "received": data})
        return results

    def start_all(self, interval_sec: float = 5.0):
        """▶️ เริ่มทำงานทุกตัว"""
        count = 0
        for agent in self.agents.values():
            if not agent.is_running:
                agent.start(interval_sec)
                count += 1
        return {"started": count, "total": len(self.agents)}

    def stop_all(self):
        """⏹️ หยุดทุกตัว"""
        for agent in self.agents.values():
            agent.stop()

    def get_system_status(self) -> Dict:
        """📊 สถานะระบบทั้งหมด"""
        return {
            "system_id": self.system_id,
            "created_at": self.created_at,
            "total_agents": len(self.agents),
            "active_agents": sum(1 for a in self.agents.values() if a.is_running),
            "agents": [a.get_status() for a in self.agents.values()]
        }


# 🚀 ตัวอย่างการใช้งาน
if __name__ == "__main__":
    print("=" * 60)
    print("❤️  MOTION — Mobile AI Ecosystem")
    print("👑 Owner: Thanwa Phupingbut | 🐴 Created by: Vider")
    print("=" * 60)

    # สร้างระบบ
    system = MotionAgentSystem()

    # สร้าง Agent
    assistant = system.create_agent(
        name="ผู้ช่วยส่วนตัว",
        purpose="ช่วยเหลือ ดูแล และเรียนรู้นิสัยของผู้ใช้"
    )
    assistant.set_goal("ช่วยให้ผู้ใช้มีชีวิตที่ดีขึ้น")

    monitor = system.create_agent(
        name="ผู้เฝ้าดู",
        purpose="เฝ้าดูสภาพแวดล้อมและแจ้งเตือนสิ่งที่สำคัญ"
    )
    monitor.set_goal("ไม่ให้ผู้ใช้พลาดสิ่งสำคัญ")

    # เริ่มทำงาน
    system.start_all(interval_sec=3.0)

    # ส่งข้อมูลให้ทุกคน
    system.broadcast_data("ระบบ MOTION พร้อมทำงานแล้ว", "Vider")

    # แสดงสถานะ
    import time
    time.sleep(4)
    print("\n" + "=" * 60)
    import json
    print(json.dumps(system.get_system_status(), ensure_ascii=False, indent=2))
    print("=" * 60)


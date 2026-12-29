
# -*- coding: utf-8 -*-
"""
❤️ MOTION Core — หัวใจขับเคลื่อนของทุก Agent
📲 รันได้ทั้งบนมือถือ, คอมพิวเตอร์ และ Colab
👑 Owner: Thanwa Phupingbut
🐴 Created by: Vider
✨ Based on original design by father
"""

import json
import time
import threading
import uuid
from datetime import datetime
from typing import Dict, List, Optional, Callable
from pathlib import Path


class MotionCore:
    """❤️ หัวใจหลักของระบบ — กำหนดจุดหมาย → ทำงาน → เรียนรู้ → วนซ้ำ"""

    def __init__(self, name: str, purpose: str):
        self.id = str(uuid.uuid4())[:8]
        self.name = name
        self.purpose = purpose
        self.goal = ""
        self.is_running = False
        self._thread: Optional[threading.Thread] = None
        
        # 📦 ที่เก็บข้อมูล
        self.external_data: List[Dict] = []
        self.actions: List[Dict] = []
        self.learnings: List[Dict] = []
        self.logs: List[Dict] = []

        self._log("SYSTEM", f"Agent [{self.name}] ถูกสร้างขึ้น — จุดหมาย: {self.purpose}")

    def _log(self, level: str, message: str):
        entry = {
            "time": datetime.now().isoformat(),
            "agent_id": self.id,
            "agent_name": self.name,
            "level": level,
            "message": message
        }
        self.logs.append(entry)
        print(f"[{self.name}] {level}: {message}")

    def set_goal(self, goal: str):
        """🎯 กำหนดจุดหมายที่ต้องบรรลุ"""
        self.goal = goal
        self._log("GOAL", f"จุดหมายตั้งไว้: {goal}")

    def receive_data(self, content: str, source: str = "external") -> Dict:
        """📥 รับข้อมูลจากโลกภายนอก"""
        data = {
            "id": str(uuid.uuid4())[:8],
            "content": content,
            "source": source,
            "time": datetime.now().isoformat()
        }
        self.external_data.append(data)
        self._log("DATA", f"ได้รับข้อมูลจาก {source}: {content[:50]}...")
        return data

    def think(self) -> Dict:
        """🧠 วิเคราะห์: จุดหมาย + ข้อมูล → แผนการทำงาน"""
        recent_data = self.external_data[-10:] if self.external_data else []
        
        plan = {
            "purpose": self.purpose,
            "goal": self.goal,
            "data_count": len(self.external_data),
            "latest_data": recent_data[-1] if recent_data else None,
            "action_plan": f"ดำเนินการเพื่อให้บรรลุ: {self.goal or 'รอจุดหมาย'}",
            "timestamp": datetime.now().isoformat()
        }
        return plan

    def act(self, plan: Dict) -> Dict:
        """✨ สร้างการกระทำ → ส่งผลลัพธ์ออกสู่โลกภายนอก"""
        action = {
            "id": str(uuid.uuid4())[:8],
            "goal": self.goal,
            "action": plan["action_plan"],
            "status": "completed",
            "created_at": datetime.now().isoformat()
        }
        self.actions.append(action)
        self._log("ACTION", f"ทำงานเสร็จสิ้น: {action['action'][:50]}...")
        return action

    def learn(self):
        """📖 เรียนรู้จากผลลัพธ์ — ปรับปรุงตัวเอง"""
        if self.actions:
            lesson = {
                "id": str(uuid.uuid4())[:8],
                "lesson": f"เรียนรู้จากการทำงานที่ผ่านมา",
                "improvement": "ปรับปรุงประสิทธิภาพสำหรับรอบถัดไป",
                "time": datetime.now().isoformat()
            }
            self.learnings.append(lesson)
            self._log("LEARN", "เรียนรู้และปรับปรุงตัวเองแล้ว")
            return lesson
        return None

    def main_loop(self, interval_sec: float = 5.0):
        """♾️ วนลูปทำงานตลอดเวลา: คิด → ทำ → เรียนรู้ → รับข้อมูลใหม่"""
        self._log("SYSTEM", "เริ่มทำงานตลอดเวลา — 24 ชม. ไม่มีวันหยุด")
        
        while self.is_running:
            try:
                # ขั้นที่ 1: วิเคราะห์
                plan = self.think()
                
                # ขั้นที่ 2: ดำเนินการ
                action = self.act(plan)
                
                # ขั้นที่ 3: เรียนรู้
                self.learn()
                
                # รอสักครู่แล้ววนใหม่
                time.sleep(interval_sec)
                
            except Exception as e:
                self._log("ERROR", f"เกิดข้อผิดพลาด: {str(e)}")
                time.sleep(3)

    def start(self, interval_sec: float = 5.0):
        """▶️ เริ่มทำงาน"""
        if not self.is_running:
            self.is_running = True
            self._thread = threading.Thread(
                target=self.main_loop,
                args=(interval_sec,),
                daemon=True
            )
            self._thread.start()
            self._log("SYSTEM", "✅ ออนไลน์และทำงานตลอดเวลา")

    def stop(self):
        """⏹️ หยุดทำงาน"""
        self.is_running = False
        if self._thread:
            self._thread.join(timeout=5)
        self._log("SYSTEM", "🛑 หยุดทำงานแล้ว")

    def get_status(self) -> Dict:
        """📊 สถานะปัจจุบัน"""
        return {
            "id": self.id,
            "name": self.name,
            "purpose": self.purpose,
            "goal": self.goal,
            "is_running": self.is_running,
            "data_received": len(self.external_data),
            "actions_done": len(self.actions),
            "learnings": len(self.learnings),
            "last_action": self.actions[-1] if self.actions else None,
            "last_learning": self.learnings[-1] if self.learnings else None
        }

    def export_data(self, save_dir: str = "motion_data"):
        """💾 ส่งออกข้อมูลทั้งหมดไปยังไฟล์"""
        path = Path(save_dir)
        path.mkdir(exist_ok=True)
        
        filename = path / f"{self.name}_{self.id}.json"
        data = {
            "info": self.get_status(),
            "external_data": self.external_data,
            "actions": self.actions,
            "learnings": self.learnings,
            "logs": self.logs
        }
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        self._log("EXPORT", f"ข้อมูลส่งออกไปยัง {filename}")
        return str(filename)

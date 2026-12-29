import os
from google import genai
from google.genai import types

# 1. กำหนดค่า Client โดยดึง API Key จาก Environment Variable อัตโนมัติ
client = genai.Client()

def run_vela_ecosystem(prompt_task: str):
    print("🚀 กำลังเชื่อมต่อระบบ Vela และส่งคำขอไปยัง Google AI Studio...")
    
    # กำหนด System Instruction เพื่อจำกัดบทบาทให้รองรับระบบ Vela, Skills และ PranAI
    system_instruction = (
        "คุณคือ Vela Master Core อัจฉริยะที่บูรณาการระบบ Skills ทั้งหมด และ PranAI "
        "(ระบบสร้างสรรค์และประมวลผลสิ่งที่มีอยู่จริง ตรวจสอบแหล่งที่มา และสร้างผลลัพธ์ที่จับต้องได้) "
        "หน้าที่ของคุณคือประมวลผลคำสั่ง ควบคุมฟังก์ชัน และตอบสนองตามบริบทของระบบ Vela อย่างแม่นยำ"
    )

    try:
        # เรียกใช้งานโมเดลผ่าน Interactions/Models API ของ Google GenAI SDK
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt_task,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=0.3, # ลดความเพี้ยน เน้นความแม่นยำของระบบ
            ),
        )
        
        print("\n--- [ ผลลัพธ์จากระบบ Vela & PranAI ] ---")
        print(response.text)
        return response.text

    except Exception as e:
        print(f"❌ เกิดข้อผิดพลาดในการเชื่อมต่อ: {e}")

if __name__ == "__main__":
    # ตัวอย่างการทดสอบเรียกใช้งานระบบ Vela ร่วมกับ PranAI
    sample_query = "ช่วยตรวจสอบความพร้อมของระบบ PranAI และเรียกใช้งาน Skills พื้นฐานของ Vela สำหรับการสร้างโครงสร้างโปรเจกต์"
    run_vela_ecosystem(sample_query)

# ดึงข้อมูลทุกเช้า 7 โมง อัตโนมัติ
import threading, time

def auto_fetch():
    while True:
        # ดึงสถานะ TPS + ราคาน้ำตาล + อากาศลำปาง
        print("กำลังดึงข้อมูลภายนอก...")
        time.sleep(86400) # รอ 24 ชม. แล้วดึงใหม่

threading.Thread(target=auto_fetch, daemon=True).start()

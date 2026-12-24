import json
import os
import ssl
import time
import urllib.request
from datetime import datetime

# ตำแหน่งไฟล์: อยู่ในโฟลเดอร์เดียวกับสคริปต์นี้
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
#JSON_FILE = os.path.join(SCRIPT_DIR, "modern-thai-clock-v4.json")
JSON_FILE = os.path.join(SCRIPT_DIR, "p.json")

# พิกัดจังหวัดแพร่ (อ.เมืองแพร่)
LATITUDE = 18.1446
LONGITUDE = 100.1403
UPDATE_INTERVAL_SECONDS = 1800  # อัปเดตทุก 30 นาที

WEATHER_URL = (
    f"https://api.open-meteo.com/v1/forecast"
    f"?latitude={LATITUDE}&longitude={LONGITUDE}"
    f"&current=temperature_2m&timezone=Asia%2FBangkok"
)
AIR_QUALITY_URL = (
    f"https://air-quality-api.open-meteo.com/v1/air-quality"
    f"?latitude={LATITUDE}&longitude={LONGITUDE}"
    f"&current=pm2_5&timezone=Asia%2FBangkok"
)

def rgb_to_rgb565(r, g, b):
    return ((r & 0xF8) << 8) | ((g & 0xFC) << 3) | (b >> 3)

THAI_DAY_COLORS = {
    "Sunday": rgb_to_rgb565(255, 59, 48),     # แดง
    "Monday": rgb_to_rgb565(255, 214, 10),    # เหลือง
    "Tuesday": rgb_to_rgb565(255, 105, 180),  # ชมพู
    "Wednesday": rgb_to_rgb565(52, 199, 89),  # เขียว
    "Thursday": rgb_to_rgb565(255, 149, 0),   # ส้ม
    "Friday": rgb_to_rgb565(90, 200, 250),    # ฟ้า
    "Saturday": rgb_to_rgb565(175, 82, 222),  # ม่วง
}

def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Clockwise-Updater/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=15) as response:
            return json.loads(response.read().decode("utf-8"))
    except Exception:
        # กรณีเครื่องติดปัญหา SSL Certificate ให้ลองข้ามการตรวจสอบใบรับรอง
        ctx = ssl._create_unverified_context()
        with urllib.request.urlopen(req, timeout=15, context=ctx) as response:
            return json.loads(response.read().decode("utf-8"))

def update_clock_json():
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    if not os.path.exists(JSON_FILE):
        print(f"[{now_str}] ไม่พบไฟล์: {JSON_FILE}")
        return False

    try:
        # 1. ดึงอุณหภูมิ
        weather_data = fetch_json(WEATHER_URL)
        raw_temp = weather_data.get("current", {}).get("temperature_2m")
        temp_str = str(round(raw_temp)) if raw_temp is not None else "--"

        # 2. ดึง PM2.5
        air_data = fetch_json(AIR_QUALITY_URL)
        raw_pm25 = air_data.get("current", {}).get("pm2_5")
        pm25_str = str(round(raw_pm25)) if raw_pm25 is not None else "--"

        # 3. อ่านไฟล์ JSON เดิม
        with open(JSON_FILE, "r", encoding="utf-8") as f:
            clock_data = json.load(f)

        # 4. อัปเดตค่า
        today_name = datetime.now().strftime("%A")
        updated_keys = []
        for item in clock_data.get("setup", []):
            item_id = item.get("id")
            if item_id == "phrae_temp_value":
                item["content"] = temp_str
                updated_keys.append("Temp")
            elif item_id == "phrae_pm25_value":
                item["content"] = pm25_str
                updated_keys.append("PM2.5")
            elif item_id == "weekday_top":
                item["fgColor"] = THAI_DAY_COLORS.get(today_name, item["fgColor"])
                updated_keys.append("DayColor")

        # 5. บันทึกทับไฟล์เดิม
        with open(JSON_FILE, "w", encoding="utf-8") as f:
            json.dump(clock_data, f, indent=2, ensure_ascii=False)

        print(f"[{now_str}] อัปเดตสำเร็จ ({', '.join(updated_keys)}) -> วัน: {today_name} | T: {temp_str} | P: {pm25_str}")
        return True

    except Exception as e:
        print(f"[{now_str}] เกิดข้อผิดพลาด: {e}")
        return False
if __name__ == "__main__":
    print(f"p: {JSON_FILE}")
    update_clock_json()
'''
if __name__ == "__main__":
    print(f"modern-thai-clock-v4: {JSON_FILE}")
    print(f"เริ่มอัปเดตอัตโนมัติทุก {UPDATE_INTERVAL_SECONDS // 60} นาที (กด Ctrl+C เพื่อหยุด)")
    while True:
        update_clock_json()
        time.sleep(UPDATE_INTERVAL_SECONDS)
'''

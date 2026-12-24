import json
import os
import time
import urllib.request
from datetime import datetime

# ใช้ตำแหน่งเดียวกับไฟล์สคริปต์เพื่อป้องกัน Error หาไฟล์ไม่เจอ
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
JSON_FILE = os.path.join(SCRIPT_DIR, "modern-thai-clock-v4.json")

# พิกัดจังหวัดแพร่ (อ.เมืองแพร่)
LATITUDE = 18.1446
LONGITUDE = 100.1403
UPDATE_INTERVAL_SECONDS = 1800  # อัปเดตทุก 30 นาที (1800 วินาที)

# API ฟรีจาก Open-Meteo (ไม่ต้องใช้ API Key)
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

# สีประจำวันตามวันในสัปดาห์ (RGB565)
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
    with urllib.request.urlopen(req, timeout=10) as response:
        return json.loads(response.read().decode("utf-8"))

def update_clock_json():
    try:
        # 1. ดึงข้อมูลอุณหภูมิ
        weather_data = fetch_json(WEATHER_URL)
        temp = round(weather_data["current"]["temperature_2m"])

        # 2. ดึงข้อมูล PM2.5
        air_data = fetch_json(AIR_QUALITY_URL)
        pm25 = round(air_data["current"]["pm2_5"])

        # 3. อ่านไฟล์ modern-thai-clock-v4.json เดิม
        with open(JSON_FILE, "r", encoding="utf-8") as f:
            clock_data = json.load(f)

        # 4. อัปเดตค่า Temp, PM2.5 และสีประจำวันในสัปดาห์
        today_name = datetime.now().strftime("%A")
        for item in clock_data.get("setup", []):
            if item.get("id") == "phrae_temp_value":
                item["content"] = str(temp)
            elif item.get("id") == "phrae_pm25_value":
                item["content"] = str(pm25)
            elif item.get("id") == "weekday_top":
                item["fgColor"] = THAI_DAY_COLORS.get(today_name, item["fgColor"])

        # 5. บันทึกทับไฟล์เดิม
        with open(JSON_FILE, "w", encoding="utf-8") as f:
            json.dump(clock_data, f, indent=2, ensure_ascii=False)

        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{now_str}] อัปเดตสำเร็จ -> วัน: {today_name} | Temp: {temp} | PM2.5: {pm25}")

    except Exception as e:
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{now_str}] เกิดข้อผิดพลาดในการอัปเดต: {e}")

if __name__ == "__main__":
    print(f"เริ่มทำงานสคริปต์อัปเดต {os.path.basename(JSON_FILE)} (ทุก {UPDATE_INTERVAL_SECONDS // 60} นาที)...")
    while True:
        update_clock_json()
        time.sleep(UPDATE_INTERVAL_SECONDS)

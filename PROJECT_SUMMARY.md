# 🎯 RTSP Camera Viewer - Quick Summary

## ✅ ไฟล์สำคัญที่ใช้งาน

### 🔧 Core Files
1. **`simple_rtsp_server.py`** - เซิร์ฟเวอร์หลัก (Flask web server)
2. **`quick_rtsp_test.py`** - ทดสอบการเชื่อมต่อแบบรวดเร็ว
3. **`start_camera_server.bat`** - เริ่มระบบแบบ Windows
4. **`requirements.txt`** - Python dependencies  
5. **`IpCamera.ipynb`** - Jupyter notebook สำหรับทดสอบ

### 📁 Directories
- `docs/` - เอกสารและคู่มือ
- `web/` - ไฟล์ web เสริม
- `vue-camera-viewer/` - Vue.js frontend (ทางเลือก)
- `snapshots/` - ภาพที่บันทึก
- `snapshot_images/` - ภาพจากการใช้งาน

## 🚀 วิธีใช้งาน

### แบบง่าย (Windows)
```bash
# Double-click
start_camera_server.bat
```

### แบบ Command Line
```bash
# Install dependencies
pip install -r requirements.txt

# Start server
python simple_rtsp_server.py
```

### เปิดเบราว์เซอร์
```
http://localhost:5000
```

## 📡 การตั้งค่ากล้อง

- **Camera Name:** Camera1
- **RTSP URL:** `rtsp://admin:88888888@192.168.1.115:10554/tcp/av0_0`
- คลิก "เชื่อมต่อกล้อง"

## 📸 ฟีเจอร์

✅ **Live MJPEG Streaming** - สตรีมแบบเรียลไทม์  
✅ **Snapshot Capture** - ถ่ายภาพและบันทึก  
✅ **Multi-Camera** - รองรับกล้องหลายตัว  
✅ **Web Interface** - ใช้งานผ่านเบราว์เซอร์  
✅ **Status Monitor** - แสดงสถานะกล้อง  

## 🔧 การแก้ปัญหา

### เชื่อมต่อไม่ได้
1. ทดสอบด้วย: `python quick_rtsp_test.py`
2. ตรวจสอบ IP address และ port
3. ตรวจสอบ username/password

### Server ไม่เริ่ม
1. ติดตั้ง dependencies: `pip install -r requirements.txt`
2. ตรวจสอบ port 5000 ว่าถูกใช้งานหรือไม่

---
**พร้อมใช้งาน!** 🎉 Server ทำงานที่ http://localhost:5000

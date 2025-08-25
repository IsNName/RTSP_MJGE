📋 **การใช้งาน RTSP Camera Viewer Project**

## 🚀 **เริ่มต้นใช้งานแบบง่าย**

### 1. **เปิดโปรแกรมหลัก:**
   ```bash
   # วิธีที่ 1: ใช้ไฟล์ batch (แนะนำ)
   double-click ที่ start_camera_server.bat
   
   # วิธีที่ 2: รันด้วย Python
   python simple_rtsp_server.py
   ```

### 2. **เปิดเบราว์เซอร์:**
   - ไปที่: http://localhost:5000
   - ใส่ชื่อกล้อง: `Camera1` 
   - RTSP URL จะถูกใส่ไว้แล้ว
   - คลิก "เชื่อมต่อกล้อง"

## 🎯 **ไฟล์สำคัญ**

### **ไฟล์หลักที่ใช้งาน:**
- `simple_rtsp_server.py` - ⭐ **เซิร์ฟเวอร์หลัก**
- `start_camera_server.bat` - เปิดโปรแกรมง่ายๆ
- `quick_rtsp_test.py` - ทดสอบเชื่อมต่อเร็วๆ
- `test_camera_connection.py` - ทดสอบแบบละเอียด
- `IpCamera.ipynb` - Jupyter notebook สำหรับวิเคราะห์

### **โฟลเดอร์:**
- `snapshot_images/` - ภาพที่ถ่ายจากกล้อง
- `docs/` - เอกสารคู่มือ
- `web/` - ไฟล์เว็บเสริม
- `unused/` - เซิร์ฟเวอร์รุ่นเก่า (ไม่จำเป็น)

## 🎥 **การตั้งค่ากล้อง**

### **กล้องปัจจุบัน (192.168.1.115):**
- URL: `rtsp://admin:88888888@192.168.1.115:10554/tcp/av0_0`
- ผลการทดสอบ: ✅ เชื่อมต่อได้ (FPS: ~16.5)
- ความละเอียด: 640x480

### **การเปลี่ยนกล้อง:**
1. แก้ไข RTSP URL ในเว็บ interface
2. หรือแก้ไขในไฟล์ `simple_rtsp_server.py` บรรทัด default URL

## 🛠️ **การแก้ปัญหา**

### **กรณีเชื่อมต่อไม่ได้:**
1. ตรวจสอบ IP ของกล้อง: `ping 192.168.1.115`
2. ทดสอบด้วย: `python quick_rtsp_test.py`
3. ลองเปลี่ยน password หรือ username
4. ตรวจสอบ firewall

### **กรณี Python error:**
1. ติดตั้ง requirements: `pip install -r requirements.txt`
2. ใช้ virtual environment: `.venv\Scripts\activate`

## 📊 **ฟีเจอร์ที่มี**

✅ **Live Streaming** - MJPEG แบบเรียลไทม์  
✅ **Snapshot** - ถ่ายภาพและบันทึก  
✅ **Web Interface** - ใช้งานผ่านเบราว์เซอร์  
✅ **Multi-camera** - รองรับกล้องหลายตัว  
✅ **Status Monitor** - แสดงสถานะการทำงาน  
✅ **Auto Reconnect** - เชื่อมต่อใหม่อัตโนมัติ  

## 🌐 **Endpoints**

- `http://localhost:5000/` - หน้าหลัก
- `http://localhost:5000/stream/Camera1` - Live stream
- `http://localhost:5000/snapshot/Camera1` - ถ่ายภาพ
- `http://localhost:5000/camera_info/Camera1` - ข้อมูลกล้อง

## 🎯 **สรุปสถานะ**

**✅ โปรเจ็คพร้อมใช้งาน 100%**
- เซิร์ฟเวอร์ทำงานเสถียร
- กล้องเชื่อมต่อได้
- เว็บ interface สมบูรณ์  
- มีระบบ error handling
- มีเอกสารครบถ้วน

**🚀 การใช้งาน:** แค่ double-click ที่ `start_camera_server.bat` และเปิด http://localhost:5000

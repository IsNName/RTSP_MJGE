# 🎥 คู่มือการเชื่อมต่อ RTSP กับกล้อง IP และกล่อง DVR/NVR

## 🚀 วิธีใช้งาน

### 1. เริ่มโปรแกรม
```bash
# วิธีที่ 1: ใช้ batch file
start_rtsp_real.bat

# วิธีที่ 2: รันด้วย Python
python rtsp_real.py
```

### 2. เปิดเบราว์เซอร์
ไปที่: http://localhost:5000

### 3. เพิ่ม RTSP Stream
- **ชื่อ Stream**: ใส่ชื่อที่จดจำได้ เช่น Camera1, DVR_CH1
- **RTSP URL**: ใส่ URL ของกล้อง/กล่องของคุณ
- **Username/Password**: ใส่ถ้ากล้องต้องการ authentication

## 📋 รูปแบบ RTSP URL ตามยี่ห้อ

### 🔹 กล้อง IP ยี่ห้อต่างๆ

**Hikvision:**
```
rtsp://admin:password@192.168.1.100:554/Streaming/Channels/101
rtsp://admin:password@192.168.1.100:554/h264/ch1/main/av_stream
```

**Dahua:**
```
rtsp://admin:password@192.168.1.100:554/cam/realmonitor?channel=1&subtype=0
rtsp://admin:password@192.168.1.100:554/cam/realmonitor?channel=1&subtype=1
```

**Axis:**
```
rtsp://root:password@192.168.1.100/axis-media/media.amp
rtsp://root:password@192.168.1.100/axis-media/media.amp?videocodec=h264
```

**Foscam:**
```
rtsp://admin:password@192.168.1.100:554/videoMain
rtsp://admin:password@192.168.1.100:554/videoSub
```

**TP-Link:**
```
rtsp://admin:password@192.168.1.100:554/stream1
rtsp://admin:password@192.168.1.100:554/stream2
```

**D-Link:**
```
rtsp://admin:password@192.168.1.100:554/play1.sdp
rtsp://admin:password@192.168.1.100:554/play2.sdp
```

### 🔹 DVR/NVR ระบบต่างๆ

**XMeye/CMS:**
```
rtsp://admin:password@192.168.1.100:554/cam/realmonitor?channel=1&subtype=0
rtsp://admin:password@192.168.1.100:554/cam/realmonitor?channel=2&subtype=0
```

**Zookeeper/Super DVR:**
```
rtsp://admin:password@192.168.1.100:554/11
rtsp://admin:password@192.168.1.100:554/12
```

**Generic DVR:**
```
rtsp://admin:password@192.168.1.100:554/stream1
rtsp://admin:password@192.168.1.100:554/ch01.264
```

## 🔧 การค้นหา RTSP URL

### วิธีที่ 1: ดูจากเอกสารหรือแอพของกล้อง
- เช็คเอกสารคู่มือ
- ดูใน mobile app ของกล้อง
- เช็คเว็บ interface ของกล้อง

### วิธีที่ 2: ใช้โปรแกรม VLC Media Player
1. เปิด VLC
2. Media > Open Network Stream
3. ใส่ RTSP URL และทดสอบ

### วิธีที่ 3: ใช้ RTSP Scanner Tools
- RTSP Scanner
- IP Camera Scanner
- Advanced IP Scanner

### วิธีที่ 4: ลองใช้ Port Scanner
```bash
nmap -p 554 192.168.1.1-254
```

## 🌐 รูปแบบ URL ทั่วไป

### รูปแบบพื้นฐาน:
```
rtsp://IP:PORT/PATH
rtsp://192.168.1.100:554/stream1
```

### รูปแบบที่มี Username/Password:
```
rtsp://USERNAME:PASSWORD@IP:PORT/PATH
rtsp://admin:123456@192.168.1.100:554/stream1
```

### รูปแบบที่ระบุ Channel:
```
rtsp://IP:PORT/PATH?channel=X&subtype=Y
rtsp://192.168.1.100:554/cam/realmonitor?channel=1&subtype=0
```

## ⚙️ พารามิเตอร์ที่ใช้บ่อย

- **channel**: หมายเลขช่อง (1, 2, 3, ...)
- **subtype**: 
  - 0 = Main Stream (ความละเอียดสูง)
  - 1 = Sub Stream (ความละเอียดต่ำ)
- **format**: รูปแบบวิดีโอ (h264, mjpeg)

## 🔍 การแก้ไขปัญหา

### ❌ ปัญหา: ไม่สามารถเชื่อมต่อได้

**ตรวจสอบ:**
1. **IP Address ถูกต้องไหม**
   ```bash
   ping 192.168.1.100
   ```

2. **Port เปิดอยู่ไหม**
   ```bash
   telnet 192.168.1.100 554
   ```

3. **Username/Password ถูกต้องไหม**
   - ลองเข้าเว็บ interface ของกล้อง
   - ใช้ browser ไปที่ http://192.168.1.100

4. **RTSP เปิดใช้งานไหม**
   - เช็คการตั้งค่าในกล้อง
   - มองหา RTSP Settings

### ❌ ปัญหา: เชื่อมต่อได้แต่ไม่มีภาพ

**ตรวจสอบ:**
1. **Stream Path ถูกต้องไหม**
   - ลอง path อื่น: /stream1, /stream2, /h264
   - ลอง channel อื่น: channel=1, channel=2

2. **Codec รองรับไหม**
   - ลอง subtype=1 (sub stream)
   - เปลี่ยน format จาก H.264 เป็น MJPEG

3. **แบนด์วิธเพียงพอไหม**
   - ลดความละเอียดในกล้อง
   - ใช้ sub stream แทน main stream

### ❌ ปัญหา: ภาพขาดๆ หลุดๆ

**แก้ไข:**
1. **ปรับ Buffer Size**
   - เพิ่มขนาด buffer ในโค้ด
   - ลด FPS

2. **ปรับ Network**
   - ใช้ cable แทน WiFi
   - ตรวจสอบ network congestion

3. **ปรับกล้อง**
   - ลด bitrate
   - ลด frame rate
   - ใช้ VBR แทน CBR

## 📊 การทดสอบ RTSP URL

### ใช้ Command Line:
```bash
# ใช้ FFmpeg
ffmpeg -i "rtsp://admin:password@192.168.1.100:554/stream1" -t 10 test.mp4

# ใช้ FFplay
ffplay "rtsp://admin:password@192.168.1.100:554/stream1"

# ใช้ curl (บางครั้ง)
curl -v "rtsp://admin:password@192.168.1.100:554/stream1"
```

### ใช้ Online Tools:
- VLC Web Plugin
- RTSP Tester Online
- IP Camera Viewer

## 🔐 ความปลอดภัย

### คำแนะนำ:
1. **เปลี่ยน Default Password**
   - อย่าใช้ admin/admin หรือ admin/123456

2. **ใช้ Strong Password**
   - อย่างน้อย 8 ตัวอักษร
   - ผสมตัวเลขและสัญลักษณ์

3. **ตั้งค่า Network**
   - แยก VLAN สำหรับกล้อง
   - ปิด UPnP ถ้าไม่จำเป็น

4. **Update Firmware**
   - อัพเดทเฟิร์มแวร์เป็นประจำ
   - ปิด feature ที่ไม่ใช้

## 📱 Mobile App ที่ช่วยได้

- **IP Cam Viewer**: ดู RTSP บนมือถือ
- **VLC Media Player**: เล่น RTSP URL
- **RTSP Player**: เฉพาะสำหรับ RTSP
- **TinyCam Monitor**: Monitor หลายกล้อง

## 🛠️ เครื่องมือเพิ่มเติม

### Software:
- **VLC Media Player**: Free, รองรับหลาย format
- **FFmpeg**: Command line video processing
- **OBS Studio**: Streaming และ recording
- **Blue Iris**: Professional CCTV software

### Hardware:
- **PoE Switch**: สำหรับ IP Camera
- **Network Storage**: สำหรับบันทึกวิดีโอ
- **UPS**: ป้องกันไฟตก

---

💡 **หมายเหตุ**: RTSP URL ขึ้นอยู่กับยี่ห้อและรุ่นของอุปกรณ์ ถ้าไม่แน่ใจให้ดูคู่มือหรือติดต่อผู้ผลิต

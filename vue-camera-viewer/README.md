# Vue RTSP Camera Viewer

Vue.js frontend สำหรับระบบ RTSP Camera Viewer

## 🚀 การติดตั้งและใช้งาน

### 1. ติดตั้ง Dependencies

```bash
cd vue-camera-viewer
npm install
```

### 2. เริ่มต้น Development Server

```bash
npm run dev
```

เปิดเบราว์เซอร์ที่ `http://localhost:3000`

### 3. เริ่ม Backend (Python Flask)

ใน terminal แยก:

```bash
cd ..
python simple_rtsp_server.py
```

Backend จะรันที่ `http://localhost:5000`

## 📁 โครงสร้างโปรเจ็ค

```
vue-camera-viewer/
├── src/
│   ├── components/
│   │   ├── CameraSetup.vue      # ฟอร์มเชื่อมต่อกล้อง
│   │   ├── CameraList.vue       # รายชื่อกล้องที่เชื่อมต่อ
│   │   ├── CameraStream.vue     # แสดงสตรีมจากกล้อง
│   │   └── CameraControls.vue   # ควบคุมกล้อง
│   ├── stores/
│   │   └── camera.js            # Pinia store จัดการ state
│   ├── App.vue                  # Component หลัก
│   └── main.js                  # Entry point
├── package.json
├── vite.config.js               # Vite configuration + proxy
└── index.html
```

## ✨ ฟีเจอร์

### 🎥 การจัดการกล้อง
- เชื่อมต่อกล้อง RTSP หลายตัว
- เลือกดูสตรีมจากกล้องที่ต้องการ
- ตรวจสอบสถานะการเชื่อมต่อ real-time
- ลบกล้องที่ไม่ต้องการ

### 📺 การแสดงผล
- **MJPEG Stream**: แสดงวิดีโอสด real-time
- **Snapshot Mode**: ถ่ายภาพเป็นครั้งคราว
- Fullscreen viewer
- เปิดสตรีมในหน้าต่างใหม่

### 🎛️ การควบคุม
- ถ่ายภาพเดี่ยว
- ถ่ายภาพต่อเนื่อง 5 ภาพ
- บันทึกวิดีโอ (กำลังพัฒนา)
- Auto Snapshot ตามช่วงเวลาที่กำหนด
- ปรับคุณภาพภาพ

### 📊 การแสดงข้อมูล
- FPS ปัจจุบัน
- จำนวนเฟรมทั้งหมด
- เวลาทำงาน
- สถานะการเชื่อมต่อ

## 🔧 การตั้งค่า

### Vite Proxy Configuration

ไฟล์ `vite.config.js` ได้ตั้งค่า proxy ให้:
- `/api/*` → `http://localhost:5000/*`

### Axios Configuration

```javascript
// stores/camera.js
axios.defaults.baseURL = 'http://localhost:5000'
```

## 📱 Responsive Design

- Desktop: Grid layout 2 คอลัมน์
- Mobile: Stack layout 1 คอลัมน์
- Modern glass morphism design

## 🎨 UI/UX Features

- **Glass Morphism**: พื้นหลัง blur สวยงาม
- **Gradient Background**: พื้นหลังไล่สี
- **Real-time Status**: แสดงสถานะแบบ real-time
- **Loading States**: แสดงสถานะการโหลด
- **Error Handling**: จัดการ error อย่างสวยงาม

## 🔄 State Management (Pinia)

Store หลัก `useCameraStore()` จัดการ:
- รายชื่อกล้องทั้งหมด
- กล้องที่เลือกใช้งาน
- ข้อมูลสถานะของกล้อง
- การเชื่อมต่อ API

## 🚀 การ Build สำหรับ Production

```bash
npm run build
```

Files จะถูกสร้างใน folder `dist/`

## 📝 การใช้งานร่วมกับ Backend

Frontend นี้ออกแบบให้ทำงานร่วมกับ Flask backend ที่มีอยู่:

- `POST /add_camera` - เพิ่มกล้อง
- `POST /remove_camera` - ลบกล้อง  
- `GET /stream/<name>` - MJPEG stream
- `GET /snapshot/<name>` - ถ่ายภาพ
- `GET /camera_info/<name>` - ข้อมูลกล้อง

## 🎯 Future Enhancements

- HLS streaming support
- WebRTC integration
- Motion detection
- Multi-camera grid view
- Recording to file
- Settings persistence

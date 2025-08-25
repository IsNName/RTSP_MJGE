# 📷 วิธีการดึง Snapshot ทุก 10-20 วินาทีด้วย VLC

## 🚀 วิธีที่ 1: ใช้ VLC Command Line (แนะนำ)

### ขั้นตอนการตั้งค่า:

#### 1. สร้าง Batch Script สำหรับ VLC
สร้างไฟล์ `vlc_snapshot.bat`:

```batch
@echo off
echo 🎥 เริ่ม VLC Snapshot Capture
echo ============================

REM ตั้งค่า RTSP URL และโฟลเดอร์
set RTSP_URL=rtsp://admin:88888888@192.168.1.115:10554/tcp/av0_0
set OUTPUT_DIR=C:\snapshot_images
set INTERVAL=10

REM สร้างโฟลเดอร์ถ้ายังไม่มี
if not exist "%OUTPUT_DIR%" mkdir "%OUTPUT_DIR%"

echo 📡 RTSP URL: %RTSP_URL%
echo 📁 บันทึกที่: %OUTPUT_DIR%
echo ⏱️ ถ่ายภาพทุก: %INTERVAL% วินาที
echo.

REM รัน VLC แบบ headless พร้อมถ่ายภาพ
"C:\Program Files\VideoLAN\VLC\vlc.exe" ^
    "%RTSP_URL%" ^
    --intf dummy ^
    --dummy-quiet ^
    --extraintf http ^
    --http-password vlc ^
    --video-filter scene ^
    --scene-format jpg ^
    --scene-ratio 1 ^
    --scene-prefix camera_ ^
    --scene-path "%OUTPUT_DIR%" ^
    --run-time 0 ^
    --scene-replace ^
    vlc://quit

echo.
echo ✅ เสร็จสิ้น!
pause
```

#### 2. สร้าง Web Interface อ่านภาพ
สร้างไฟล์ `snapshot_viewer.html`:

```html
<!DOCTYPE html>
<html lang="th">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>📷 Snapshot Viewer</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            margin: 20px;
            background-color: #f0f0f0;
        }
        .container {
            max-width: 800px;
            margin: 0 auto;
            background: white;
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        .snapshot-container {
            text-align: center;
            margin: 20px 0;
        }
        .snapshot-image {
            max-width: 100%;
            height: auto;
            border: 2px solid #ccc;
            border-radius: 5px;
        }
        .controls {
            margin: 20px 0;
            text-align: center;
        }
        button {
            background: #007acc;
            color: white;
            border: none;
            padding: 10px 20px;
            margin: 5px;
            border-radius: 5px;
            cursor: pointer;
        }
        button:hover {
            background: #005a9e;
        }
        .status {
            margin: 10px 0;
            padding: 10px;
            background: #e9ecef;
            border-radius: 5px;
        }
        .auto-refresh {
            color: #28a745;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>📷 Snapshot Viewer</h1>
        
        <div class="controls">
            <button onclick="refreshImage()">🔄 รีเฟรชภาพ</button>
            <button onclick="toggleAutoRefresh()" id="autoBtn">⏱️ เปิดรีเฟรชอัตโนมัติ</button>
            <button onclick="downloadImage()">💾 ดาวน์โหลดภาพ</button>
        </div>
        
        <div class="status" id="status">
            📸 คลิก "รีเฟรชภาพ" เพื่อดูภาพล่าสุด
        </div>
        
        <div class="snapshot-container">
            <img id="snapshot" class="snapshot-image" 
                 src="snapshot_images/camera_00001.jpg" 
                 alt="Camera Snapshot"
                 onerror="handleImageError()">
        </div>
    </div>

    <script>
        let autoRefresh = false;
        let refreshInterval;
        
        function refreshImage() {
            const img = document.getElementById('snapshot');
            const status = document.getElementById('status');
            
            // เพิ่ม timestamp เพื่อบังคับรีเฟรช
            const timestamp = new Date().getTime();
            img.src = 'snapshot_images/camera_00001.jpg?' + timestamp;
            
            status.innerHTML = '🔄 กำลังโหลดภาพ... เวลา: ' + new Date().toLocaleTimeString();
            
            img.onload = function() {
                status.innerHTML = '✅ อัพเดทภาพเรียบร้อย เวลา: ' + new Date().toLocaleTimeString();
            };
        }
        
        function toggleAutoRefresh() {
            const btn = document.getElementById('autoBtn');
            const status = document.getElementById('status');
            
            if (autoRefresh) {
                // หยุดรีเฟรชอัตโนมัติ
                clearInterval(refreshInterval);
                autoRefresh = false;
                btn.textContent = '⏱️ เปิดรีเฟรชอัตโนมัติ';
                status.classList.remove('auto-refresh');
            } else {
                // เริ่มรีเฟรชอัตโนมัติทุก 15 วินาที
                refreshInterval = setInterval(refreshImage, 15000);
                autoRefresh = true;
                btn.textContent = '⏹️ หยุดรีเฟรชอัตโนมัติ';
                status.classList.add('auto-refresh');
                status.innerHTML = '🔄 รีเฟรชอัตโนมัติทุก 15 วินาที';
            }
        }
        
        function downloadImage() {
            const img = document.getElementById('snapshot');
            const link = document.createElement('a');
            link.download = 'camera_snapshot_' + new Date().toISOString().replace(/[:.]/g, '-') + '.jpg';
            link.href = img.src;
            link.click();
        }
        
        function handleImageError() {
            const status = document.getElementById('status');
            status.innerHTML = '❌ ไม่พบไฟล์ภาพ กรุณาตรวจสอบว่า VLC ทำงานอยู่';
        }
        
        // รีเฟรชภาพครั้งแรกเมื่อโหลดหน้า
        window.onload = function() {
            setTimeout(refreshImage, 1000);
        };
    </script>
</body>
</html>
```

## 🚀 วิธีที่ 2: ใช้ Python Script (ยืดหยุ่นกว่า)

```python
import cv2
import time
import os
from datetime import datetime
import threading

class RTSPSnapshotter:
    def __init__(self, rtsp_url, output_dir="snapshots", interval=10):
        self.rtsp_url = rtsp_url
        self.output_dir = output_dir
        self.interval = interval
        self.running = False
        self.cap = None
        
        # สร้างโฟลเดอร์ถ้ายังไม่มี
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
    
    def start_capture(self):
        """เริ่มถ่ายภาพ"""
        self.running = True
        
        try:
            self.cap = cv2.VideoCapture(self.rtsp_url)
            
            if not self.cap.isOpened():
                print(f"❌ ไม่สามารถเชื่อมต่อ RTSP: {self.rtsp_url}")
                return False
            
            print(f"✅ เชื่อมต่อ RTSP สำเร็จ")
            print(f"📁 บันทึกภาพที่: {self.output_dir}")
            print(f"⏱️ ถ่ายภาพทุก: {self.interval} วินาที")
            
            # เริ่ม thread สำหรับถ่ายภาพ
            capture_thread = threading.Thread(target=self._capture_loop, daemon=True)
            capture_thread.start()
            
            return True
            
        except Exception as e:
            print(f"❌ เกิดข้อผิดพลาด: {e}")
            return False
    
    def _capture_loop(self):
        """Loop สำหรับถ่ายภาพ"""
        while self.running:
            try:
                ret, frame = self.cap.read()
                
                if ret:
                    # สร้างชื่อไฟล์พร้อม timestamp
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    filename = f"camera_{timestamp}.jpg"
                    filepath = os.path.join(self.output_dir, filename)
                    
                    # บันทึกภาพ
                    cv2.imwrite(filepath, frame)
                    print(f"📸 บันทึกภาพ: {filename}")
                    
                    # สร้างลิงก์ current.jpg สำหรับเว็บ
                    current_path = os.path.join(self.output_dir, "current.jpg")
                    cv2.imwrite(current_path, frame)
                    
                else:
                    print("⚠️ ไม่สามารถอ่านเฟรมได้")
                
            except Exception as e:
                print(f"❌ เกิดข้อผิดพลาดในการถ่ายภาพ: {e}")
            
            # รอตาม interval ที่กำหนด
            time.sleep(self.interval)
    
    def stop_capture(self):
        """หยุดถ่ายภาพ"""
        self.running = False
        if self.cap:
            self.cap.release()
        print("🛑 หยุดการถ่ายภาพแล้ว")

# ตัวอย่างการใช้งาน
if __name__ == "__main__":
    # ตั้งค่า RTSP URL
    rtsp_url = "rtsp://admin:88888888@192.168.1.115:10554/tcp/av0_0"
    
    # สร้าง snapshotter
    snapshotter = RTSPSnapshotter(
        rtsp_url=rtsp_url,
        output_dir="snapshot_images",
        interval=15  # ถ่ายทุก 15 วินาที
    )
    
    # เริ่มถ่ายภาพ
    if snapshotter.start_capture():
        try:
            print("📸 กำลังถ่ายภาพ... กด Ctrl+C เพื่อหยุด")
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            snapshotter.stop_capture()
            print("✅ เสร็จสิ้น")
```

## 🌐 วิธีที่ 3: Web-based Simple Server

```python
from flask import Flask, render_template, send_from_directory, jsonify
import os
import glob
from datetime import datetime

app = Flask(__name__)

SNAPSHOT_DIR = "snapshot_images"

@app.route('/')
def index():
    return '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>📷 Snapshot Dashboard</title>
        <meta http-equiv="refresh" content="20">
        <style>
            body { font-family: Arial; margin: 40px; background: #f0f0f0; }
            .container { max-width: 900px; margin: 0 auto; background: white; padding: 20px; border-radius: 10px; }
            .snapshot { text-align: center; margin: 20px 0; }
            .snapshot img { max-width: 100%; border: 2px solid #ccc; border-radius: 5px; }
            .info { background: #e9ecef; padding: 15px; border-radius: 5px; margin: 20px 0; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>📷 Camera Snapshot Dashboard</h1>
            
            <div class="info">
                <strong>🕒 หน้านี้จะรีเฟรชอัตโนมัติทุก 20 วินาที</strong><br>
                เวลาปัจจุบัน: ''' + datetime.now().strftime("%Y-%m-%d %H:%M:%S") + '''
            </div>
            
            <div class="snapshot">
                <img src="/snapshot/current.jpg?''' + str(int(datetime.now().timestamp())) + '''" 
                     alt="Latest Snapshot" 
                     onerror="this.src='data:image/svg+xml,<svg xmlns=\\"http://www.w3.org/2000/svg\\" width=\\"400\\" height=\\"300\\"><rect width=\\"100%\\" height=\\"100%\\" fill=\\"lightgray\\"/><text x=\\"50%\\" y=\\"50%\\" text-anchor=\\"middle\\" dy=\\".3em\\">No Image Available</text></svg>'">
            </div>
            
            <div class="info">
                📁 ไฟล์ทั้งหมด: <span id="fileCount">กำลังโหลด...</span><br>
                📸 ภาพล่าสุด: <span id="lastUpdate">กำลังโหลด...</span>
            </div>
        </div>
        
        <script>
            fetch('/info')
                .then(response => response.json())
                .then(data => {
                    document.getElementById('fileCount').textContent = data.file_count;
                    document.getElementById('lastUpdate').textContent = data.last_update;
                });
        </script>
    </body>
    </html>
    '''

@app.route('/snapshot/<filename>')
def snapshot(filename):
    return send_from_directory(SNAPSHOT_DIR, filename)

@app.route('/info')
def info():
    try:
        files = glob.glob(os.path.join(SNAPSHOT_DIR, "*.jpg"))
        file_count = len(files)
        
        if files:
            latest_file = max(files, key=os.path.getctime)
            last_update = datetime.fromtimestamp(os.path.getctime(latest_file)).strftime("%Y-%m-%d %H:%M:%S")
        else:
            last_update = "ไม่มีไฟล์"
            
        return jsonify({
            'file_count': file_count,
            'last_update': last_update
        })
    except:
        return jsonify({
            'file_count': 0,
            'last_update': 'ข้อผิดพลาด'
        })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000, debug=False)
```

## 📋 วิธีใช้งานทั้ง 3 แบบ:

### 🥇 **วิธีที่ 1 - VLC (แนะนำ):**
1. แก้ไข RTSP URL ในไฟล์ `.bat`
2. รัน `vlc_snapshot.bat`
3. เปิด `snapshot_viewer.html` ในเบราว์เซอร์

### 🥈 **วิธีที่ 2 - Python Script:**
1. แก้ไข RTSP URL ในโค้ด
2. รัน `python snapshot_script.py`
3. เปิด `snapshot_viewer.html` ในเบราว์เซอร์

### 🥉 **วิธีที่ 3 - Web Dashboard:**
1. รันใดวิธีก็ได้ข้างบนเพื่อสร้างภาพ
2. รัน `python web_dashboard.py`
3. เปิด `http://localhost:8000`

## ✨ ข้อดีของวิธี Snapshot:

- **ประหยัดแบนด์วิธ**: ใช้น้อยมาก
- **เสถียร**: ไม่มีปัญหาการขาดการเชื่อมต่อ
- **ง่าย**: ตั้งค่าและใช้งานง่าย
- **ยืดหยุ่น**: ปรับ interval ได้ตามต้องการ
- **เก็บประวัติ**: บันทึกภาพทั้งหมดไว้ได้

คุณอยากลองวิธีไหนก่อนครับ? 📸✨

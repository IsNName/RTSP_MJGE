#!/usr/bin/env python3
"""
RTSP Camera Server - ใช้งานง่าย
เชื่อมต่อกล้อง RTSP และแสดงผ่านเว็บ
"""

import cv2
import numpy as np
from flask import Flask, Response, render_template, jsonify, request
from flask_cors import CORS
import threading
import time
import io
import base64
from PIL import Image
import json
from datetime import datetime

app = Flask(__name__)
CORS(app)

class CameraStreamer:
    def __init__(self):
        self.cameras = {}
        self.running = False
        
    def add_camera(self, name, rtsp_url):
        """เพิ่มกล้อง"""
        print(f"กำลังเชื่อมต่อกล้อง: {name}")
        print(f"RTSP URL: {rtsp_url}")
        
        camera_info = {
            'url': rtsp_url,
            'cap': None,
            'frame': None,
            'frame_lock': threading.Lock(),
            'connected': False,
            'frame_count': 0,
            'start_time': time.time()
        }
        
        # เชื่อมต่อกล้อง
        cap = cv2.VideoCapture(rtsp_url)
        
        if cap.isOpened():
            camera_info['cap'] = cap
            camera_info['connected'] = True
            self.cameras[name] = camera_info
            
            # เริ่ม thread สำหรับอ่านเฟรม
            thread = threading.Thread(target=self._update_frames, args=(name,))
            thread.daemon = True
            thread.start()
            
            print(f"เชื่อมต่อกล้อง {name} สำเร็จ")
            return True
        else:
            cap.release()
            print(f"ไม่สามารถเชื่อมต่อกล้อง {name} ได้")
            return False
    
    def _update_frames(self, name):
        """อัพเดทเฟรมอย่างต่อเนื่อง"""
        camera = self.cameras[name]
        cap = camera['cap']
        
        while self.running and camera['connected']:
            ret, frame = cap.read()
            
            if ret:
                # เพิ่มข้อมูลลงบนภาพ
                frame = self._add_overlay(frame, name, camera)
                
                with camera['frame_lock']:
                    camera['frame'] = frame.copy()
                    camera['frame_count'] += 1
            else:
                print(f"ไม่สามารถอ่านเฟรมจากกล้อง {name}")
                camera['connected'] = False
                break
                
            time.sleep(0.033)  # ~30 FPS
        
        cap.release()
        print(f"หยุดการอ่านเฟรมจากกล้อง {name}")
    
    def _add_overlay(self, frame, name, camera):
        """เพิ่มข้อมูลลงบนภาพ"""
        height, width = frame.shape[:2]
        
        # ข้อมูลที่จะแสดง
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        fps = camera['frame_count'] / (time.time() - camera['start_time']) if time.time() > camera['start_time'] else 0
        
        # กล่องพื้นหลัง
        cv2.rectangle(frame, (10, 10), (400, 80), (0, 0, 0), -1)
        cv2.rectangle(frame, (10, 10), (400, 80), (255, 255, 255), 2)
        
        # ข้อความ
        cv2.putText(frame, f"Camera: {name}", (20, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        cv2.putText(frame, f"Time: {current_time}", (20, 50), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        cv2.putText(frame, f"FPS: {fps:.1f} | Frames: {camera['frame_count']}", (20, 70), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        return frame
    
    def get_frame(self, name):
        """ดึงเฟรมล่าสุด"""
        if name not in self.cameras:
            return None
            
        camera = self.cameras[name]
        if not camera['connected'] or camera['frame'] is None:
            return None
            
        with camera['frame_lock']:
            return camera['frame'].copy()
    
    def get_camera_info(self, name):
        """ดึงข้อมูลกล้อง"""
        if name not in self.cameras:
            return {'connected': False}
            
        camera = self.cameras[name]
        return {
            'connected': camera['connected'],
            'frame_count': camera['frame_count'],
            'fps': camera['frame_count'] / (time.time() - camera['start_time']) if time.time() > camera['start_time'] else 0,
            'uptime': time.time() - camera['start_time']
        }
    
    def start(self):
        """เริ่มระบบ"""
        self.running = True
        print("ระบบพร้อมทำงาน")
    
    def stop(self):
        """หยุดระบบ"""
        self.running = False
        for name, camera in self.cameras.items():
            if camera['cap']:
                camera['cap'].release()
        print("หยุดระบบแล้ว")

# สร้าง instance
camera_streamer = CameraStreamer()

def generate_mjpeg(camera_name):
    """สร้าง MJPEG stream"""
    while True:
        frame = camera_streamer.get_frame(camera_name)
        
        if frame is not None:
            # แปลงเป็น JPEG
            ret, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
            
            if ret:
                frame_bytes = buffer.tobytes()
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
            else:
                # ถ้าแปลงไม่ได้ ส่งภาพว่าง
                time.sleep(0.1)
        else:
            # ถ้าไม่มีเฟรม รอแล้วลองใหม่
            time.sleep(0.1)

@app.route('/')
def index():
    """หน้าหลัก"""
    return '''
    <!DOCTYPE html>
    <html lang="th">
    <head>
        <meta charset="UTF-8">
        <title>🎥 RTSP Camera Viewer</title>
        <style>
            body { 
                font-family: Arial, sans-serif; 
                margin: 20px; 
                background: #f0f0f0;
            }
            .container { 
                max-width: 1200px; 
                margin: 0 auto; 
                background: white;
                padding: 20px;
                border-radius: 10px;
                box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            }
            h1 { 
                color: #333; 
                text-align: center;
            }
            .setup-form { 
                background: #f9f9f9; 
                padding: 20px; 
                border-radius: 5px; 
                margin-bottom: 20px;
            }
            .form-group { 
                margin-bottom: 15px; 
            }
            label { 
                display: block; 
                font-weight: bold; 
                margin-bottom: 5px;
            }
            input[type="text"] { 
                width: 100%; 
                padding: 8px; 
                border: 1px solid #ccc; 
                border-radius: 3px;
                box-sizing: border-box;
            }
            button { 
                background: #007acc; 
                color: white; 
                border: none; 
                padding: 10px 20px; 
                border-radius: 5px; 
                cursor: pointer;
                margin: 5px;
            }
            button:hover { 
                background: #005a99; 
            }
            .camera-view { 
                text-align: center; 
                margin-top: 20px;
            }
            .camera-view img { 
                max-width: 100%; 
                border: 2px solid #ddd; 
                border-radius: 5px;
            }
            .status { 
                padding: 10px; 
                border-radius: 5px; 
                margin: 10px 0;
            }
            .success { 
                background: #d4edda; 
                color: #155724; 
                border: 1px solid #c3e6cb;
            }
            .error { 
                background: #f8d7da; 
                color: #721c24; 
                border: 1px solid #f5c6cb;
            }
            .info-panel {
                background: #e7f3ff;
                padding: 15px;
                border-radius: 5px;
                margin: 10px 0;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🎥 RTSP Camera Viewer</h1>
            
            <div class="setup-form">
                <h3>📡 เชื่อมต่อกล้อง RTSP</h3>
                <div class="form-group">
                    <label>ชื่อกล้อง:</label>
                    <input type="text" id="cameraName" value="Camera1" placeholder="เช่น Camera1, Lobby, etc.">
                </div>
                <div class="form-group">
                    <label>RTSP URL:</label>
                    <input type="text" id="rtspUrl" value="rtsp://admin:88888888@192.168.1.115:10554/tcp/av0_0" placeholder="rtsp://username:password@ip:port/path">
                </div>
                <button onclick="addCamera()">เชื่อมต่อกล้อง</button>
                <button onclick="removeCamera()">ยกเลิกการเชื่อมต่อ</button>
                <button onclick="refreshInfo()">อัพเดทข้อมูล</button>
            </div>
            
            <div id="status"></div>
            <div id="cameraInfo" class="info-panel" style="display:none;"></div>
            
            <div class="camera-view">
                <h3>Live Stream</h3>
                <div id="streamContainer">
                    <p>กรุณาเชื่อมต่อกล้องก่อน</p>
                </div>
            </div>
        </div>
        
        <script>
            let currentCamera = null;
            
            function addCamera() {
                const name = document.getElementById('cameraName').value;
                const url = document.getElementById('rtspUrl').value;
                
                if (!name || !url) {
                    showStatus('กรุณาใส่ชื่อกล้องและ RTSP URL', 'error');
                    return;
                }
                
                showStatus('กำลังเชื่อมต่อกล้อง...', 'info');
                
                fetch('/add_camera', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({name: name, rtsp_url: url})
                })
                .then(response => response.json())
                .then(data => {
                    if (data.success) {
                        showStatus('เชื่อมต่อกล้องสำเร็จ!', 'success');
                        currentCamera = name;
                        showStream(name);
                        refreshInfo();
                    } else {
                        showStatus('ไม่สามารถเชื่อมต่อกล้องได้: ' + data.message, 'error');
                    }
                })
                .catch(error => {
                    showStatus('เกิดข้อผิดพลาด: ' + error, 'error');
                });
            }
            
            function removeCamera() {
                if (!currentCamera) {
                    showStatus('ไม่มีกล้องที่เชื่อมต่ออยู่', 'error');
                    return;
                }
                
                fetch('/remove_camera', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({name: currentCamera})
                })
                .then(response => response.json())
                .then(data => {
                    showStatus('ยกเลิกการเชื่อมต่อกล้องแล้ว', 'info');
                    currentCamera = null;
                    document.getElementById('streamContainer').innerHTML = '<p>กรุณาเชื่อมต่อกล้องก่อน</p>';
                    document.getElementById('cameraInfo').style.display = 'none';
                });
            }
            
            function showStream(cameraName) {
                const container = document.getElementById('streamContainer');
                container.innerHTML = `
                    <img src="/stream/${cameraName}" alt="Camera ${cameraName}" style="max-width: 100%; height: auto;">
                    <p>สตรีมจาก: ${cameraName}</p>
                    <p>
                        <a href="/stream/${cameraName}" target="_blank">เปิดในหน้าต่างใหม่</a> | 
                        <a href="/snapshot/${cameraName}" target="_blank">ถ่ายภาพ</a>
                    </p>
                `;
            }
            
            function refreshInfo() {
                if (!currentCamera) return;
                
                fetch(`/camera_info/${currentCamera}`)
                .then(response => response.json())
                .then(data => {
                    const infoDiv = document.getElementById('cameraInfo');
                    if (data.connected) {
                        infoDiv.innerHTML = `
                            <h4>ข้อมูลกล้อง: ${currentCamera}</h4>
                            <p>สถานะ: เชื่อมต่อแล้ว</p>
                            <p>FPS: ${data.fps.toFixed(1)}</p>
                            <p>เฟรมทั้งหมด: ${data.frame_count}</p>
                            <p>เวลาทำงาน: ${Math.floor(data.uptime)} วินาที</p>
                        `;
                        infoDiv.style.display = 'block';
                    } else {
                        infoDiv.style.display = 'none';
                    }
                });
            }
            
            function showStatus(message, type) {
                const statusDiv = document.getElementById('status');
                statusDiv.innerHTML = `<div class="status ${type}">${message}</div>`;
            }
            
            // อัพเดทข้อมูลทุก 5 วินาที
            setInterval(refreshInfo, 5000);
        </script>
    </body>
    </html>
    '''

@app.route('/add_camera', methods=['POST'])
def add_camera():
    """เพิ่มกล้อง"""
    data = request.get_json()
    name = data.get('name')
    rtsp_url = data.get('rtsp_url')
    
    if not name or not rtsp_url:
        return jsonify({'success': False, 'message': 'ต้องระบุชื่อและ RTSP URL'})
    
    success = camera_streamer.add_camera(name, rtsp_url)
    
    return jsonify({
        'success': success,
        'message': 'เชื่อมต่อสำเร็จ' if success else 'ไม่สามารถเชื่อมต่อได้'
    })

@app.route('/remove_camera', methods=['POST'])
def remove_camera():
    """ลบกล้อง"""
    data = request.get_json()
    name = data.get('name')
    
    if name in camera_streamer.cameras:
        camera = camera_streamer.cameras[name]
        camera['connected'] = False
        if camera['cap']:
            camera['cap'].release()
        del camera_streamer.cameras[name]
    
    return jsonify({'success': True, 'message': 'ลบสำเร็จ'})

@app.route('/stream/<camera_name>')
def video_feed(camera_name):
    """MJPEG stream"""
    return Response(generate_mjpeg(camera_name),
                   mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/snapshot/<camera_name>')
def snapshot(camera_name):
    """ถ่ายภาพ"""
    frame = camera_streamer.get_frame(camera_name)
    
    if frame is not None:
        ret, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 95])
        if ret:
            return Response(buffer.tobytes(), mimetype='image/jpeg')
    
    return jsonify({'error': 'ไม่สามารถถ่ายภาพได้'})

@app.route('/camera_info/<camera_name>')
def camera_info(camera_name):
    """ข้อมูลกล้อง"""
    info = camera_streamer.get_camera_info(camera_name)
    return jsonify(info)

if __name__ == '__main__':
    print("RTSP Camera Server")
    print("=" * 40)
    print("Server: http://localhost:5000")
    print("เปิดเบราว์เซอร์และใส่ข้อมูลกล้อง")
    print("=" * 40)
    
    camera_streamer.start()
    
    try:
        app.run(host='0.0.0.0', port=5000, debug=False, threaded=True)
    except KeyboardInterrupt:
        print("\nหยุด server...")
        camera_streamer.stop()
        print("เรียบร้อย")

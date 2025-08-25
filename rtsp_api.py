#!/usr/bin/env python3
"""
RTSP Camera API - Tutorial
เขียน API สำหรับ RTSP Camera จากเริ่มต้น
"""

# Import libraries ที่จำเป็น
import cv2
from flask import Flask, jsonify, request, Response
from flask_cors import CORS
import threading
import time
from datetime import datetime
import json
import base64

# สร้าง Flask App
app = Flask(__name__)
CORS(app)


# สร้าง Class สำหรับจัดการกล้อง
class CameraManager:
    def __init__(self):
        # เก็บข้อมูลกล้องทั้งหมด
        self.cameras = {}
        self.active_streams = {}
    
    def add_camera(self, camera_id, rtsp_url, name=None):
        """เพิ่มกล้องใหม่"""
        try:
            # ทดสอบการเชื่อมต่อ
            cap = cv2.VideoCapture(rtsp_url)
            if not cap.isOpened():
                cap.release()
                return False, "ไม่สามารถเชื่อมต่อ RTSP URL ได้"
            
            # ดึงข้อมูลเบื้องต้น
            ret, frame = cap.read()
            if ret and frame is not None:
                height, width = frame.shape[:2]
                cap.release()
                
                # บันทึกข้อมูลกล้อง
                self.cameras[camera_id] = {
                    'id': camera_id,
                    'name': name or f"Camera {camera_id}",
                    'rtsp_url': rtsp_url,
                    'width': width,
                    'height': height,
                    'status': 'active',
                    'created_at': datetime.now().isoformat(),
                    'last_frame': None,
                    'frame_count': 0
                }
                return True, "เพิ่มกล้องสำเร็จ"
            else:
                cap.release()
                return False, "ไม่สามารถอ่านข้อมูลจากกล้องได้"
                
        except Exception as e:
            return False, f"เกิดข้อผิดพลาด: {str(e)}"
    
    def remove_camera(self, camera_id):
        """ลบกล้อง"""
        if camera_id in self.cameras:
            # หยุด stream ถ้ามี
            if camera_id in self.active_streams:
                self.stop_stream(camera_id)
            
            del self.cameras[camera_id]
            return True, "ลบกล้องสำเร็จ"
        else:
            return False, "ไม่พบกล้องที่ระบุ"
    
    def get_camera_list(self):
        """ดึงรายชื่อกล้องทั้งหมด"""
        return list(self.cameras.values())
    
    def get_camera_info(self, camera_id):
        """ดึงข้อมูลกล้องตัวเดียว"""
        if camera_id in self.cameras:
            return self.cameras[camera_id]
        else:
            return None
    
    def start_stream(self, camera_id):
        """เริ่มสตรีม"""
        if camera_id not in self.cameras:
            return False
        
        if camera_id in self.active_streams:
            return True  # สตรีมอยู่แล้ว
        
        camera_info = self.cameras[camera_id]
        cap = cv2.VideoCapture(camera_info['rtsp_url'])
        
        if cap.isOpened():
            self.active_streams[camera_id] = {
                'cap': cap,
                'frame': None,
                'frame_lock': threading.Lock(),
                'running': True
            }
            
            # เริ่ม thread สำหรับอ่านเฟรม
            thread = threading.Thread(target=self._stream_worker, args=(camera_id,))
            thread.daemon = True
            thread.start()
            
            return True
        else:
            cap.release()
            return False
    
    def stop_stream(self, camera_id):
        """หยุดสตรีม"""
        if camera_id in self.active_streams:
            stream_info = self.active_streams[camera_id]
            stream_info['running'] = False
            stream_info['cap'].release()
            del self.active_streams[camera_id]
    
    def _stream_worker(self, camera_id):
        """Worker สำหรับอ่านเฟรมอย่างต่อเนื่อง"""
        stream_info = self.active_streams[camera_id]
        cap = stream_info['cap']
        
        while stream_info['running']:
            ret, frame = cap.read()
            if ret:
                # เพิ่ม overlay ข้อมูล
                frame = self._add_overlay(frame, camera_id)
                
                with stream_info['frame_lock']:
                    stream_info['frame'] = frame.copy()
                    self.cameras[camera_id]['frame_count'] += 1
            else:
                break
            
            time.sleep(0.033)  # ~30 FPS
    
    def _add_overlay(self, frame, camera_id):
        """เพิ่มข้อมูลลงบนเฟรม"""
        camera_info = self.cameras[camera_id]
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # พื้นหลัง
        cv2.rectangle(frame, (10, 10), (350, 70), (0, 0, 0), -1)
        cv2.rectangle(frame, (10, 10), (350, 70), (255, 255, 255), 2)
        
        # ข้อความ
        cv2.putText(frame, f"Camera: {camera_info['name']}", (20, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        cv2.putText(frame, f"Time: {current_time}", (20, 50), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
        cv2.putText(frame, f"Frames: {camera_info['frame_count']}", (20, 65), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
        
        return frame
    
    def get_frame(self, camera_id):
        """ดึงเฟรมล่าสุด"""
        if camera_id not in self.active_streams:
            return None
        
        stream_info = self.active_streams[camera_id]
        if stream_info['frame'] is not None:
            with stream_info['frame_lock']:
                return stream_info['frame'].copy()
        return None
    
    def capture_snapshot(self, camera_id):
        """ถ่ายภาพ"""
        frame = self.get_frame(camera_id)
        if frame is not None:
            # บันทึกภาพ
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"snapshot_{camera_id}_{timestamp}.jpg"
            cv2.imwrite(f"snapshots/{filename}", frame)
            
            return True, filename
        else:
            return False, "ไม่สามารถดึงเฟรมได้"


# สร้าง instance ของ CameraManager
camera_manager = CameraManager()

# สร้าง generator สำหรับ MJPEG stream
def generate_mjpeg(camera_id):
    """สร้าง MJPEG stream"""
    camera_manager.start_stream(camera_id)
    
    while True:
        frame = camera_manager.get_frame(camera_id)
        if frame is not None:
            ret, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
            if ret:
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')
        time.sleep(0.033)  # ~30 FPS

# API Routes

# Route สำหรับดู API documentation
@app.route('/')
def api_docs():
    """API Documentation"""
    return jsonify({
        'api_name': 'RTSP Camera API',
        'version': '1.0',
        'description': 'API สำหรับจัดการกล้อง RTSP',
        'endpoints': {
            'GET /': 'API Documentation',
            'POST /api/cameras': 'เพิ่มกล้องใหม่',
            'GET /api/cameras': 'ดูรายชื่อกล้องทั้งหมด',
            'GET /api/cameras/{id}': 'ดูข้อมูลกล้องตัวเดียว',
            'DELETE /api/cameras/{id}': 'ลบกล้อง',
            'GET /api/cameras/{id}/stream': 'ดึง MJPEG stream',
            'POST /api/cameras/{id}/snapshot': 'ถ่ายภาพ'
        },
        'example_usage': {
            'add_camera': {
                'method': 'POST',
                'url': '/api/cameras',
                'body': {
                    'id': 'camera1',
                    'name': 'Front Door Camera',
                    'rtsp_url': 'rtsp://admin:password@192.168.1.100:554/stream'
                }
            }
        }
    })


# Route สำหรับเพิ่มกล้อง (POST)
@app.route('/api/cameras', methods=['POST'])
def create_camera():
    """เพิ่มกล้องใหม่"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'ไม่พบข้อมูล JSON'}), 400
        
        camera_id = data.get('id')
        rtsp_url = data.get('rtsp_url')
        name = data.get('name')
        
        if not camera_id or not rtsp_url:
            return jsonify({'error': 'ต้องระบุ id และ rtsp_url'}), 400
        
        success, message = camera_manager.add_camera(camera_id, rtsp_url, name)
        
        if success:
            return jsonify({
                'success': True,
                'message': message,
                'camera': camera_manager.get_camera_info(camera_id)
            }), 201
        else:
            return jsonify({'error': message}), 400
            
    except Exception as e:
        return jsonify({'error': f'เกิดข้อผิดพลาด: {str(e)}'}), 500


# Route สำหรับดูรายชื่อกล้อง (GET)
@app.route('/api/cameras', methods=['GET'])
def list_cameras():
    """ดูรายชื่อกล้องทั้งหมด"""
    cameras = camera_manager.get_camera_list()
    return jsonify({
        'total': len(cameras),
        'cameras': cameras
    })


# Route สำหรับดูข้อมูลกล้องตัวเดียว (GET)
@app.route('/api/cameras/<camera_id>', methods=['GET'])
def get_camera(camera_id):
    """ดูข้อมูลกล้องตัวเดียว"""
    camera = camera_manager.get_camera_info(camera_id)
    if camera:
        return jsonify(camera)
    else:
        return jsonify({'error': 'ไม่พบกล้องที่ระบุ'}), 404


# Route สำหรับลบกล้อง (DELETE)
@app.route('/api/cameras/<camera_id>', methods=['DELETE'])
def delete_camera(camera_id):
    """ลบกล้อง"""
    success, message = camera_manager.remove_camera(camera_id)
    
    if success:
        return jsonify({'success': True, 'message': message})
    else:
        return jsonify({'error': message}), 404


# Route สำหรับดึง stream (GET)
@app.route('/api/cameras/<camera_id>/stream', methods=['GET'])
def get_stream(camera_id):
    """ดึง MJPEG stream"""
    if camera_id not in camera_manager.cameras:
        return jsonify({'error': 'ไม่พบกล้องที่ระบุ'}), 404
    
    return Response(generate_mjpeg(camera_id),
                   mimetype='multipart/x-mixed-replace; boundary=frame')


# Route สำหรับถ่ายภาพ (POST)
@app.route('/api/cameras/<camera_id>/snapshot', methods=['POST'])
def take_snapshot(camera_id):
    """ถ่ายภาพ"""
    if camera_id not in camera_manager.cameras:
        return jsonify({'error': 'ไม่พบกล้องที่ระบุ'}), 404
    
    # เริ่มสตรีมก่อน (ถ้ายังไม่เริ่ม)
    camera_manager.start_stream(camera_id)
    time.sleep(1)  # รอให้เฟรมพร้อม
    
    success, filename = camera_manager.capture_snapshot(camera_id)
    
    if success:
        return jsonify({
            'success': True,
            'message': 'ถ่ายภาพสำเร็จ',
            'filename': filename,
            'timestamp': datetime.now().isoformat()
        })
    else:
        return jsonify({'error': filename}), 500


if __name__ == '__main__':
    # สร้างโฟลเดอร์สำหรับ snapshots
    import os
    if not os.path.exists('snapshots'):
        os.makedirs('snapshots')
    
    # แสดงข้อมูล API
    print("🚀 RTSP Camera API Server")
    print("=" * 50)
    print("📡 API Server: http://localhost:8000")
    print("📖 API Documentation: http://localhost:8000/")
    print("🎯 Endpoints:")
    print("   POST /api/cameras - เพิ่มกล้อง")
    print("   GET  /api/cameras - ดูรายชื่อกล้อง") 
    print("   GET  /api/cameras/{id} - ดูข้อมูลกล้อง")
    print("   DELETE /api/cameras/{id} - ลบกล้อง")
    print("   GET  /api/cameras/{id}/stream - ดู stream")
    print("   POST /api/cameras/{id}/snapshot - ถ่ายภาพ")
    print("=" * 50)
    print("💡 ตัวอย่างการใช้งาน:")
    print("   curl -X POST http://localhost:8000/api/cameras \\")
    print('        -H "Content-Type: application/json" \\')
    print('        -d \'{"id":"cam1","name":"Camera 1","rtsp_url":"rtsp://..."}\'')
    print("=" * 50)
    
    # รัน server
    app.run(host='0.0.0.0', port=8000, debug=True, threaded=True)

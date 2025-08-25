"""
Simple WebRTC Signaling Server
สำหรับทดสอบ WebRTC streaming

Requirements:
pip install flask flask-socketio flask-cors

Run with: python webrtc_server.py
"""

from flask import Flask, render_template, request
from flask_socketio import SocketIO, emit, join_room, leave_room
from flask_cors import CORS
import json
import uuid

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key'
CORS(app, resources={r"/*": {"origins": "*"}})
socketio = SocketIO(app, cors_allowed_origins="*")

# เก็บข้อมูล clients ที่เชื่อมต่อ
clients = {}
rooms = {}

@app.route('/')
def index():
    """หน้าทดสอบ WebRTC"""
    return '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>WebRTC Test</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 40px; }
            .video-container { margin: 20px 0; }
            video { width: 300px; height: 200px; border: 1px solid #ccc; }
            button { margin: 5px; padding: 10px; }
            .log { background: #f0f0f0; padding: 10px; margin: 10px 0; height: 200px; overflow-y: scroll; }
        </style>
        <script src="/socket.io/socket.io.js"></script>
    </head>
    <body>
        <h1>🚀 WebRTC Test</h1>
        
        <div class="video-container">
            <h3>Local Video (กล้องของคุณ)</h3>
            <video id="localVideo" autoplay muted></video>
            <br>
            <button onclick="startLocalVideo()">เริ่มกล้อง</button>
            <button onclick="stopLocalVideo()">หยุดกล้อง</button>
        </div>
        
        <div class="video-container">
            <h3>Remote Video (กล้องของอีกฝ่าย)</h3>
            <video id="remoteVideo" autoplay></video>
        </div>
        
        <div>
            <h3>Controls</h3>
            Room ID: <input type="text" id="roomId" value="test-room">
            <button onclick="joinRoom()">เข้าร่วมห้อง</button>
            <button onclick="leaveRoom()">ออกจากห้อง</button>
            <button onclick="startCall()">เริ่มโทร</button>
            <button onclick="endCall()">วางสาย</button>
        </div>
        
        <div class="log" id="log"></div>
        
        <script>
            const socket = io();
            let localStream = null;
            let remoteStream = null;
            let peerConnection = null;
            let currentRoom = null;
            
            const configuration = {
                iceServers: [
                    { urls: 'stun:stun.l.google.com:19302' },
                    { urls: 'stun:stun1.l.google.com:19302' }
                ]
            };
            
            function log(message) {
                const logDiv = document.getElementById('log');
                logDiv.innerHTML += new Date().toLocaleTimeString() + ': ' + message + '<br>';
                logDiv.scrollTop = logDiv.scrollHeight;
            }
            
            async function startLocalVideo() {
                try {
                    localStream = await navigator.mediaDevices.getUserMedia({
                        video: true,
                        audio: true
                    });
                    document.getElementById('localVideo').srcObject = localStream;
                    log('✅ เปิดกล้องสำเร็จ');
                } catch (error) {
                    log('❌ ไม่สามารถเปิดกล้องได้: ' + error.message);
                }
            }
            
            function stopLocalVideo() {
                if (localStream) {
                    localStream.getTracks().forEach(track => track.stop());
                    localStream = null;
                    document.getElementById('localVideo').srcObject = null;
                    log('🛑 หยุดกล้องแล้ว');
                }
            }
            
            function joinRoom() {
                const roomId = document.getElementById('roomId').value;
                if (roomId) {
                    currentRoom = roomId;
                    socket.emit('join_room', { room: roomId });
                }
            }
            
            function leaveRoom() {
                if (currentRoom) {
                    socket.emit('leave_room', { room: currentRoom });
                    currentRoom = null;
                }
            }
            
            async function startCall() {
                if (!localStream) {
                    log('❌ กรุณาเปิดกล้องก่อน');
                    return;
                }
                
                if (!currentRoom) {
                    log('❌ กรุณาเข้าร่วมห้องก่อน');
                    return;
                }
                
                try {
                    peerConnection = new RTCPeerConnection(configuration);
                    
                    // เพิ่ม local stream
                    localStream.getTracks().forEach(track => {
                        peerConnection.addTrack(track, localStream);
                    });
                    
                    // รับ remote stream
                    peerConnection.ontrack = (event) => {
                        log('📺 รับ remote stream');
                        document.getElementById('remoteVideo').srcObject = event.streams[0];
                    };
                    
                    // ICE candidates
                    peerConnection.onicecandidate = (event) => {
                        if (event.candidate) {
                            socket.emit('ice_candidate', {
                                room: currentRoom,
                                candidate: event.candidate
                            });
                        }
                    };
                    
                    // สร้าง offer
                    const offer = await peerConnection.createOffer();
                    await peerConnection.setLocalDescription(offer);
                    
                    socket.emit('offer', {
                        room: currentRoom,
                        offer: offer
                    });
                    
                    log('📞 ส่ง offer แล้ว');
                    
                } catch (error) {
                    log('❌ เกิดข้อผิดพลาด: ' + error.message);
                }
            }
            
            function endCall() {
                if (peerConnection) {
                    peerConnection.close();
                    peerConnection = null;
                    document.getElementById('remoteVideo').srcObject = null;
                    log('📞 วางสายแล้ว');
                }
            }
            
            // Socket event handlers
            socket.on('joined_room', (data) => {
                log('🚪 เข้าร่วมห้อง: ' + data.room);
            });
            
            socket.on('left_room', (data) => {
                log('🚪 ออกจากห้อง: ' + data.room);
            });
            
            socket.on('user_joined', (data) => {
                log('👤 มีคนเข้าร่วมห้อง: ' + data.user_id);
            });
            
            socket.on('user_left', (data) => {
                log('👤 มีคนออกจากห้อง: ' + data.user_id);
            });
            
            socket.on('offer', async (data) => {
                log('📞 รับ offer');
                
                if (!localStream) {
                    log('❌ กรุณาเปิดกล้องก่อน');
                    return;
                }
                
                try {
                    peerConnection = new RTCPeerConnection(configuration);
                    
                    // เพิ่ม local stream
                    localStream.getTracks().forEach(track => {
                        peerConnection.addTrack(track, localStream);
                    });
                    
                    // รับ remote stream
                    peerConnection.ontrack = (event) => {
                        log('📺 รับ remote stream');
                        document.getElementById('remoteVideo').srcObject = event.streams[0];
                    };
                    
                    // ICE candidates
                    peerConnection.onicecandidate = (event) => {
                        if (event.candidate) {
                            socket.emit('ice_candidate', {
                                room: currentRoom,
                                candidate: event.candidate
                            });
                        }
                    };
                    
                    await peerConnection.setRemoteDescription(data.offer);
                    const answer = await peerConnection.createAnswer();
                    await peerConnection.setLocalDescription(answer);
                    
                    socket.emit('answer', {
                        room: currentRoom,
                        answer: answer
                    });
                    
                    log('📞 ส่ง answer แล้ว');
                    
                } catch (error) {
                    log('❌ เกิดข้อผิดพลาด: ' + error.message);
                }
            });
            
            socket.on('answer', async (data) => {
                log('📞 รับ answer');
                try {
                    await peerConnection.setRemoteDescription(data.answer);
                } catch (error) {
                    log('❌ เกิดข้อผิดพลาด: ' + error.message);
                }
            });
            
            socket.on('ice_candidate', async (data) => {
                log('🧊 รับ ICE candidate');
                try {
                    await peerConnection.addIceCandidate(data.candidate);
                } catch (error) {
                    log('❌ เกิดข้อผิดพลาด: ' + error.message);
                }
            });
            
            socket.on('error', (data) => {
                log('❌ Error: ' + data.message);
            });
            
            log('🔌 เชื่อมต่อ WebSocket แล้ว');
        </script>
    </body>
    </html>
    '''

@socketio.on('connect')
def handle_connect():
    client_id = str(uuid.uuid4())
    clients[request.sid] = {
        'id': client_id,
        'room': None
    }
    print(f"✅ Client connected: {client_id}")

@socketio.on('disconnect')
def handle_disconnect():
    if request.sid in clients:
        client = clients[request.sid]
        if client['room']:
            leave_room(client['room'])
            emit('user_left', {'user_id': client['id']}, room=client['room'])
        del clients[request.sid]
        print(f"❌ Client disconnected: {client['id']}")

@socketio.on('join_room')
def handle_join_room(data):
    room = data['room']
    client = clients.get(request.sid)
    
    if not client:
        emit('error', {'message': 'Client not found'})
        return
    
    # ออกจากห้องเก่า (ถ้ามี)
    if client['room']:
        leave_room(client['room'])
        emit('user_left', {'user_id': client['id']}, room=client['room'])
    
    # เข้าห้องใหม่
    join_room(room)
    client['room'] = room
    
    # แจ้งคนอื่นในห้อง
    emit('user_joined', {'user_id': client['id']}, room=room, include_self=False)
    emit('joined_room', {'room': room})
    
    print(f"🚪 {client['id']} joined room: {room}")

@socketio.on('leave_room')
def handle_leave_room(data):
    room = data['room']
    client = clients.get(request.sid)
    
    if not client:
        emit('error', {'message': 'Client not found'})
        return
    
    if client['room'] == room:
        leave_room(room)
        client['room'] = None
        emit('user_left', {'user_id': client['id']}, room=room)
        emit('left_room', {'room': room})
        print(f"🚪 {client['id']} left room: {room}")

@socketio.on('offer')
def handle_offer(data):
    room = data['room']
    offer = data['offer']
    client = clients.get(request.sid)
    
    if not client or client['room'] != room:
        emit('error', {'message': 'Not in the specified room'})
        return
    
    # ส่ง offer ไปยังคนอื่นในห้อง
    emit('offer', {'offer': offer}, room=room, include_self=False)
    print(f"📞 Offer sent in room: {room}")

@socketio.on('answer')
def handle_answer(data):
    room = data['room']
    answer = data['answer']
    client = clients.get(request.sid)
    
    if not client or client['room'] != room:
        emit('error', {'message': 'Not in the specified room'})
        return
    
    # ส่ง answer ไปยังคนอื่นในห้อง
    emit('answer', {'answer': answer}, room=room, include_self=False)
    print(f"📞 Answer sent in room: {room}")

@socketio.on('ice_candidate')
def handle_ice_candidate(data):
    room = data['room']
    candidate = data['candidate']
    client = clients.get(request.sid)
    
    if not client or client['room'] != room:
        emit('error', {'message': 'Not in the specified room'})
        return
    
    # ส่ง ICE candidate ไปยังคนอื่นในห้อง
    emit('ice_candidate', {'candidate': candidate}, room=room, include_self=False)

if __name__ == '__main__':
    print("🚀 เริ่มต้น WebRTC Signaling Server")
    print("=" * 50)
    print("📡 Server URL: http://localhost:3000")
    print("💡 เปิดหลายแท็บเพื่อทดสอบการเชื่อมต่อระหว่างกัน")
    print("=" * 50)
    
    socketio.run(app, host='0.0.0.0', port=3000, debug=False)

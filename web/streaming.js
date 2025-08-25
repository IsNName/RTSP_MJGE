// Global variables
let mjpegImg = null;
let snapshotInterval = null;
let hlsVideo = null;
let webrtcPeerConnection = null;
let localStream = null;

// URLs สำหรับเชื่อมต่อกับ RTSP Server จริง
const SERVER_URLS = {
    base: 'http://localhost:5000',
    mjpeg: (streamName) => `http://localhost:5000/stream/${streamName}`,
    snapshot: (streamName) => `http://localhost:5000/snapshot/${streamName}`,
    hls: null, // ยังไม่รองรับ
    webrtc: 'http://localhost:3000'
};

// Demo URLs - สำหรับทดสอบเมื่อไม่มี RTSP Server
const DEMO_URLS = {
    mjpeg: 'https://picsum.photos/640/480?random=',
    hls: 'https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/BigBuckBunny.mp4',
    snapshot: 'https://picsum.photos/640/480?random=',
    webrtc: null // จะใช้กล้องของเครื่องแทน
};

// MJPEG Functions
function startMJPEG() {
    const container = document.getElementById('mjpeg-container');
    const status = document.getElementById('mjpeg-status');
    
    // ลองใช้ RTSP Server จริงก่อน (ถ้าเชื่อมต่อ stream ไว้แล้ว)
    const streamName = 'Camera1'; // ชื่อ stream ที่เชื่อมต่อไว้
    
    // สร้าง img element สำหรับ MJPEG
    mjpegImg = document.createElement('img');
    mjpegImg.style.width = '100%';
    mjpegImg.style.height = '100%';
    mjpegImg.style.objectFit = 'cover';
    
    // ลองใช้ RTSP Server จริงก่อน
    mjpegImg.src = SERVER_URLS.mjpeg(streamName);
    
    mjpegImg.onload = function() {
        status.className = 'status connected';
        status.textContent = `เชื่อมต่อ ${streamName} แล้ว - RTSP Server`;
    };
    
    mjpegImg.onerror = function() {
        // ถ้าไม่ได้ ใช้ demo แทน
        console.log('RTSP Server ไม่พร้อม, ใช้ demo แทน');
        mjpegImg.src = DEMO_URLS.mjpeg + Date.now();
        
        mjpegImg.onload = function() {
            status.className = 'status connected';
            status.textContent = 'เชื่อมต่อแล้ว - แสดงภาพ Demo';
            
            // อัพเดทภาพทุก 1 วินาที สำหรับ demo
            mjpegInterval = setInterval(() => {
                mjpegImg.src = DEMO_URLS.mjpeg + Date.now();
            }, 1000);
        };
        
        mjpegImg.onerror = function() {
            status.className = 'status disconnected';
            status.textContent = 'ไม่สามารถเชื่อมต่อได้ (ไม่มี RTSP Server และไม่มีอินเทอร์เน็ต)';
        };
    };
    
    container.innerHTML = '';
    container.appendChild(mjpegImg);
    
    status.className = 'status loading';
    status.textContent = 'กำลังเชื่อมต่อ...';
}

function stopMJPEG() {
    const container = document.getElementById('mjpeg-container');
    const status = document.getElementById('mjpeg-status');
    
    if (mjpegInterval) {
        clearInterval(mjpegInterval);
        mjpegInterval = null;
    }
    
    container.innerHTML = '<div>คลิกเริ่มเพื่อดู MJPEG Stream</div>';
    status.className = 'status disconnected';
    status.textContent = 'หยุดการเชื่อมต่อแล้ว';
}

// HLS Functions
function startHLS() {
    const video = document.getElementById('hls-video');
    const source = document.getElementById('hls-source');
    const status = document.getElementById('hls-status');
    
    status.className = 'status loading';
    status.textContent = 'กำลังโหลด HLS...';
    
    // ใช้วิดีโอ demo แทน HLS จริง
    source.src = DEMO_URLS.hls;
    video.load();
    
    video.onloadstart = function() {
        status.className = 'status loading';
        status.textContent = 'กำลังโหลดวิดีโอ...';
    };
    
    video.oncanplay = function() {
        status.className = 'status connected';
        status.textContent = 'พร้อมเล่น - วิดีโอ Demo';
        video.play().catch(e => {
            console.log('Auto-play prevented:', e);
            status.textContent = 'พร้อมเล่น - คลิกปุ่ม Play';
        });
    };
    
    video.onerror = function() {
        status.className = 'status disconnected';
        status.textContent = 'ไม่สามารถโหลดวิดีโอได้';
    };
    
    // สำหรับ HLS จริง คุณสามารถใช้ hls.js library
    /*
    if (Hls.isSupported()) {
        const hls = new Hls();
        hls.loadSource('YOUR_HLS_URL.m3u8');
        hls.attachMedia(video);
    }
    */
}

function stopHLS() {
    const video = document.getElementById('hls-video');
    const status = document.getElementById('hls-status');
    
    video.pause();
    video.currentTime = 0;
    
    status.className = 'status disconnected';
    status.textContent = 'หยุดการเล่นแล้ว';
}

// Snapshot Functions
function startSnapshot() {
    const container = document.getElementById('snapshot-container');
    const status = document.getElementById('snapshot-status');
    
    // ลองใช้ RTSP Server จริงก่อน
    const streamName = 'Camera1';
    
    // สร้าง img element สำหรับ snapshot
    const img = document.createElement('img');
    img.style.width = '100%';
    img.style.height = '100%';
    img.style.objectFit = 'cover';
    
    container.innerHTML = '';
    container.appendChild(img);
    
    status.className = 'status connected';
    status.textContent = 'กำลังถ่ายภาพต่อเนื่อง...';
    
    // ฟังก์ชันอัพเดท snapshot
    function updateSnapshot() {
        // ลอง RTSP Server ก่อน
        const rtspUrl = SERVER_URLS.snapshot(streamName) + '?t=' + Date.now();
        
        // สร้าง img ใหม่เพื่อทดสอบการโหลด
        const testImg = new Image();
        testImg.onload = function() {
            img.src = rtspUrl;
            status.textContent = `ถ่ายภาพจาก ${streamName} - RTSP Server`;
        };
        testImg.onerror = function() {
            // ถ้าไม่ได้ ใช้ demo
            img.src = DEMO_URLS.snapshot + Date.now();
            status.textContent = 'ถ่ายภาพ - Demo Mode';
        };
        testImg.src = rtspUrl;
    }
    
    updateSnapshot(); // ถ่ายภาพแรก
    snapshotInterval = setInterval(updateSnapshot, 2000);
}

function stopSnapshot() {
    const container = document.getElementById('snapshot-container');
    const status = document.getElementById('snapshot-status');
    
    if (snapshotInterval) {
        clearInterval(snapshotInterval);
        snapshotInterval = null;
    }
    
    container.innerHTML = '<div>คลิกเริ่มเพื่อดูภาพนิ่ง</div>';
    status.className = 'status disconnected';
    status.textContent = 'หยุดการถ่ายภาพแล้ว';
}

function takeSnapshot() {
    const container = document.getElementById('snapshot-container');
    const status = document.getElementById('snapshot-status');
    
    const streamName = 'Camera1';
    
    const img = document.createElement('img');
    img.style.width = '100%';
    img.style.height = '100%';
    img.style.objectFit = 'cover';
    
    // ลอง RTSP Server ก่อน
    const rtspUrl = SERVER_URLS.snapshot(streamName) + '?t=' + Date.now();
    
    // ทดสอบการโหลดก่อน
    const testImg = new Image();
    testImg.onload = function() {
        img.src = rtspUrl;
        status.className = 'status connected';
        status.textContent = `ถ่ายภาพจาก ${streamName} - RTSP Server`;
    };
    testImg.onerror = function() {
        img.src = DEMO_URLS.snapshot + Date.now();
        status.className = 'status connected';
        status.textContent = 'ถ่ายภาพเรียบร้อย - Demo Mode';
    };
    testImg.src = rtspUrl;
    
    container.innerHTML = '';
    container.appendChild(img);
    
    status.className = 'status loading';
    status.textContent = 'กำลังถ่ายภาพ...';
}

// WebRTC Functions
async function startWebRTC() {
    const video = document.getElementById('webrtc-video');
    const status = document.getElementById('webrtc-status');
    
    status.className = 'status loading';
    status.textContent = 'กำลังเชื่อมต่อ WebRTC...';
    
    try {
        // สำหรับ demo นี้ เราจะใช้กล้องของเครื่องแทน
        await testLocalCamera();
        
        status.className = 'status connected';
        status.textContent = 'เชื่อมต่อแล้ว - แสดงกล้องเครื่อง (Demo)';
        
    } catch (error) {
        console.error('WebRTC Error:', error);
        status.className = 'status disconnected';
        status.textContent = 'ไม่สามารถเข้าถึงกล้องได้: ' + error.message;
    }
}

function stopWebRTC() {
    const video = document.getElementById('webrtc-video');
    const status = document.getElementById('webrtc-status');
    
    if (localStream) {
        localStream.getTracks().forEach(track => track.stop());
        localStream = null;
    }
    
    if (webrtcPeerConnection) {
        webrtcPeerConnection.close();
        webrtcPeerConnection = null;
    }
    
    video.srcObject = null;
    status.className = 'status disconnected';
    status.textContent = 'หยุดการเชื่อมต่อแล้ว';
}

async function testLocalCamera() {
    const video = document.getElementById('webrtc-video');
    const status = document.getElementById('webrtc-status');
    
    try {
        status.className = 'status loading';
        status.textContent = 'กำลังขออนุญาตใช้กล้อง...';
        
        localStream = await navigator.mediaDevices.getUserMedia({
            video: { width: 640, height: 480 },
            audio: true
        });
        
        video.srcObject = localStream;
        video.muted = false; // เปิดเสียงเพื่อทดสอบ
        
        status.className = 'status connected';
        status.textContent = 'เชื่อมต่อกล้องเรียบร้อย';
        
    } catch (error) {
        console.error('Camera Error:', error);
        status.className = 'status disconnected';
        if (error.name === 'NotAllowedError') {
            status.textContent = 'ไม่ได้รับอนุญาตใช้กล้อง';
        } else if (error.name === 'NotFoundError') {
            status.textContent = 'ไม่พบกล้อง';
        } else {
            status.textContent = 'เกิดข้อผิดพลาด: ' + error.message;
        }
        throw error;
    }
}

// Real WebRTC Implementation Example (สำหรับการใช้งานจริง)
/*
async function createWebRTCConnection(rtspUrl) {
    const configuration = {
        iceServers: [
            { urls: 'stun:stun.l.google.com:19302' },
            { urls: 'stun:stun1.l.google.com:19302' }
        ]
    };
    
    webrtcPeerConnection = new RTCPeerConnection(configuration);
    
    webrtcPeerConnection.ontrack = (event) => {
        const video = document.getElementById('webrtc-video');
        video.srcObject = event.streams[0];
    };
    
    webrtcPeerConnection.onicecandidate = (event) => {
        if (event.candidate) {
            // ส่ง candidate ไปยัง signaling server
            // sendToSignalingServer({ candidate: event.candidate });
        }
    };
    
    // สร้าง offer และส่งไปยัง signaling server
    const offer = await webrtcPeerConnection.createOffer();
    await webrtcPeerConnection.setLocalDescription(offer);
    
    // ส่ง offer ไปยัง signaling server
    // sendToSignalingServer({ offer: offer });
}
*/

// Utility Functions
function updateStatus(elementId, className, message) {
    const element = document.getElementById(elementId);
    element.className = `status ${className}`;
    element.textContent = message;
}

// Initialize page
document.addEventListener('DOMContentLoaded', function() {
    console.log('🎥 Streaming Test Page Loaded');
    console.log('📝 Instructions:');
    console.log('1. MJPEG: แสดงภาพ demo แบบต่อเนื่อง');
    console.log('2. HLS: เล่นวิดีโอ demo');
    console.log('3. Snapshot: ถ่ายภาพ demo ทุก 2 วินาที');
    console.log('4. WebRTC: ใช้กล้องของเครื่อง (ต้องอนุญาต)');
    
    // Check browser capabilities
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
        console.warn('⚠️ WebRTC may not be fully supported in this browser');
    }
    
    if (!HTMLVideoElement.prototype.canPlayType) {
        console.warn('⚠️ Video playback may not be supported');
    }
});

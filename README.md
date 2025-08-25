# 🎥 RTSP Camera Viewer

Simple and efficient RTSP camera streaming solution for IP cameras and DVR/NVR systems.

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Start the Server
```bash
# Option 1: Python command
python simple_rtsp_server.py

# Option 2: Windows batch file
start_camera_server.bat
```

### 3. Open Web Interface
Navigate to: **http://localhost:5000**

### 4. Add Your Camera
- **Camera Name:** `Camera1`
- **RTSP URL:** `rtsp://admin:88888888@192.168.1.115:10554/tcp/av0_0`
- Click **"เชื่อมต่อกล้อง"**

## 📋 Project Files

### 🔧 Core Files
- `simple_rtsp_server.py` - Main RTSP streaming server
- `quick_rtsp_test.py` - Quick connection test utility
- `start_camera_server.bat` - Easy Windows launcher
- `requirements.txt` - Python dependencies
- `IpCamera.ipynb` - Jupyter testing notebook

### 📁 Directories  
- `docs/` - Documentation and guides
- `web/` - Additional web interface files
- `snapshot_images/` - Captured camera images
- `snapshots/` - Snapshot storage
- `vue-camera-viewer/` - Vue.js frontend (optional)
- `.venv/` - Python virtual environment

## 🎯 Current Configuration

✅ **Status:** Fully operational  
📡 **Camera IP:** 192.168.1.115  
🔗 **RTSP URL:** rtsp://admin:88888888@192.168.1.115:10554/tcp/av0_0  
🌐 **Web Server:** http://localhost:5000  
📸 **Live Streaming:** ✅ Active  
📊 **Snapshots:** ✅ Working  

## 📱 Common RTSP URL Formats

```bash
# Hikvision
rtsp://admin:password@ip:554/Streaming/Channels/101

# Dahua  
rtsp://admin:password@ip:554/cam/realmonitor?channel=1&subtype=0

# TP-Link
rtsp://admin:password@ip:554/stream1

# Generic IP Camera
rtsp://admin:password@ip:554/tcp/av0_0
```

## 📸 Features

- ✅ **Live MJPEG Streaming** - Real-time video in browser
- ✅ **Snapshot Capture** - Save individual frames
- ✅ **Multi-Camera Support** - Multiple cameras simultaneously  
- ✅ **Camera Status Monitor** - FPS, frame count, uptime
- ✅ **Web Interface** - Easy-to-use browser interface
- ✅ **Auto Reconnect** - Automatic reconnection on failure

## 🔧 Quick Commands

```bash
# Test camera connection
python quick_rtsp_test.py

# Start main server
python simple_rtsp_server.py

# Windows quick start
start_camera_server.bat
```

## 📚 Documentation

- `USAGE_QUICK.md` - Quick usage guide
- `streaming_comparison.md` - Streaming methods comparison
- `docs/RTSP_GUIDE.md` - Detailed RTSP guide
- `docs/snapshot_guide.md` - Snapshot functionality guide

---
**Ready to use!** 🚀 Server runs on http://localhost:5000

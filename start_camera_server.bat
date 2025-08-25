@echo off
echo 🎥 RTSP Camera Server Launcher
echo ================================
echo.

:: Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Python is not installed or not in PATH
    echo Please install Python from https://python.org
    pause
    exit /b 1
)

:: Check if virtual environment exists
if exist ".venv\Scripts\activate.bat" (
    echo ✅ Virtual environment found
    call .venv\Scripts\activate.bat
) else (
    echo ⚠️ Virtual environment not found, using system Python
)

:: Check if requirements are installed
echo 🔍 Checking requirements...
python -c "import cv2, flask, flask_cors" >nul 2>&1
if %errorlevel% neq 0 (
    echo 📦 Installing requirements...
    pip install -r requirements.txt
)

echo.
echo 🚀 Starting RTSP Camera Server...
echo ================================
echo 📡 Server will start on: http://localhost:5000
echo 🎥 Camera URL: rtsp://admin:88888888@192.168.1.115:10554/tcp/av0_0
echo 💡 Open your browser to http://localhost:5000
echo ⏹️ Press Ctrl+C to stop the server
echo ================================
echo.

:: Start the server
python simple_rtsp_server.py

pause

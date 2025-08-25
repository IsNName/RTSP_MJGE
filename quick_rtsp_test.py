#!/usr/bin/env python3
# Quick RTSP Test Script
import cv2
from datetime import datetime

url = "rtsp://admin:88888888@192.168.1.115:10554/tcp/av0_0"
print(f"Testing: {url}")

cap = cv2.VideoCapture(url)
if cap.isOpened():
    ret, frame = cap.read()
    if ret:
        filename = f"quick_test_{datetime.now().strftime('%H%M%S')}.jpg"
        cv2.imwrite(filename, frame)
        print(f"✅ Success! Saved: {filename}")
    else:
        print("❌ Cannot read frame")
    cap.release()
else:
    print("❌ Cannot open stream")

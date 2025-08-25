<template>
  <div class="camera-controls">
    <h3>ควบคุมกล้อง</h3>
    
    <div v-if="!cameraStore.activeCamera" class="no-camera">
      <p>กรุณาเลือกกล้องก่อน</p>
    </div>
    
    <div v-else class="controls-container">
      <!-- Quick Actions -->
      <div class="control-section">
        <h4>การถ่ายภาพ</h4>
        <div class="control-buttons">
          <button @click="takeSnapshot" :disabled="snapshotting" class="btn-control">
            {{ snapshotting ? 'กำลังถ่าย...' : 'ถ่ายภาพ' }}
          </button>
          
          <button @click="takeMultipleSnapshots" :disabled="multiSnapshotting" class="btn-control">
            {{ multiSnapshotting ? `ถ่าย ${snapshotCount}/5` : 'ถ่าย 5 ภาพ' }}
          </button>
        </div>
      </div>
      
      <!-- Recording Controls -->
      <div class="control-section">
        <h4>การบันทึก</h4>
        <div class="control-buttons">
          <button
            @click="toggleRecording"
            :class="['btn-control', recording ? 'recording' : '']"
            :disabled="recordingOperation"
          >
            {{ recording ? 'หยุดบันทึก' : 'เริ่มบันทึก' }}
          </button>
          
          <div v-if="recording" class="recording-info">
            <span class="recording-indicator">REC</span>
            <span>{{ recordingTime }}</span>
          </div>
        </div>
      </div>
      
      <!-- Stream Settings -->
      <div class="control-section">
        <h4>ตั้งค่าสตรีม</h4>
        <div class="settings-grid">
          <div class="setting-item">
            <label>ประเภทสตรีม:</label>
            <select v-model="activeCamera.streamType" @change="onStreamTypeChange">
              <option value="mjpeg">MJPEG</option>
              <option value="snapshot">Snapshot</option>
            </select>
          </div>
          
          <div class="setting-item">
            <label>คุณภาพ:</label>
            <select v-model="quality" @change="onQualityChange">
              <option value="high">สูง (95%)</option>
              <option value="medium">ปานกลาง (85%)</option>
              <option value="low">ต่ำ (70%)</option>
            </select>
          </div>
          
          <div class="setting-item">
            <label>Auto Snapshot:</label>
            <div class="toggle-switch">
              <input
                type="checkbox"
                id="autoSnapshot"
                v-model="autoSnapshot"
                @change="onAutoSnapshotChange"
              />
              <label for="autoSnapshot" class="slider"></label>
            </div>
          </div>
          
          <div v-if="autoSnapshot" class="setting-item">
            <label>ช่วงเวลา (วินาที):</label>
            <input
              type="number"
              v-model="autoSnapshotInterval"
              min="5"
              max="300"
              @change="onIntervalChange"
            />
          </div>
        </div>
      </div>
      
      <!-- Camera Info -->
      <div class="control-section">
        <h4>ข้อมูลกล้อง</h4>
        <div v-if="activeCamera.info" class="camera-stats">
          <div class="stat-item">
            <span class="stat-label">FPS:</span>
            <span class="stat-value">{{ activeCamera.info.fps?.toFixed(1) || 0 }}</span>
          </div>
          
          <div class="stat-item">
            <span class="stat-label">เฟรมทั้งหมด:</span>
            <span class="stat-value">{{ activeCamera.info.frame_count || 0 }}</span>
          </div>
          
          <div class="stat-item">
            <span class="stat-label">เวลาทำงาน:</span>
            <span class="stat-value">{{ formatUptime(activeCamera.info.uptime) }}</span>
          </div>
          
          <div class="stat-item">
            <span class="stat-label">สถานะ:</span>
            <span :class="['stat-value', activeCamera.connected ? 'online' : 'offline']">
              {{ activeCamera.connected ? 'เชื่อมต่อ' : 'ขาดการเชื่อมต่อ' }}
            </span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted, onUnmounted } from 'vue'
import { useCameraStore } from '../stores/camera'

const cameraStore = useCameraStore()

const snapshotting = ref(false)
const multiSnapshotting = ref(false)
const snapshotCount = ref(0)
const recording = ref(false)
const recordingOperation = ref(false)
const recordingTime = ref('00:00:00')
const quality = ref('medium')
const autoSnapshot = ref(false)
const autoSnapshotInterval = ref(30)

let recordingStartTime = null
let recordingTimer = null
let autoSnapshotTimer = null

const activeCamera = computed(() => {
  return cameraStore.cameras.find(c => c.name === cameraStore.activeCamera)
})

const takeSnapshot = async () => {
  if (!activeCamera.value) return
  
  snapshotting.value = true
  try {
    const response = await fetch(`/api/snapshot/${activeCamera.value.name}`)
    if (response.ok) {
      // Trigger download
      const blob = await response.blob()
      const url = URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `${activeCamera.value.name}_${new Date().toISOString().replace(/[:.]/g, '-')}.jpg`
      document.body.appendChild(a)
      a.click()
      document.body.removeChild(a)
      URL.revokeObjectURL(url)
    }
  } catch (error) {
    console.error('Snapshot error:', error)
  } finally {
    snapshotting.value = false
  }
}

const takeMultipleSnapshots = async () => {
  if (!activeCamera.value) return
  
  multiSnapshotting.value = true
  snapshotCount.value = 0
  
  for (let i = 1; i <= 5; i++) {
    snapshotCount.value = i
    await takeSnapshot()
    if (i < 5) {
      await new Promise(resolve => setTimeout(resolve, 1000)) // Wait 1 second between shots
    }
  }
  
  multiSnapshotting.value = false
  snapshotCount.value = 0
}

const toggleRecording = async () => {
  recordingOperation.value = true
  
  try {
    if (!recording.value) {
      // Start recording
      recordingStartTime = Date.now()
      recording.value = true
      startRecordingTimer()
    } else {
      // Stop recording
      recording.value = false
      stopRecordingTimer()
      recordingTime.value = '00:00:00'
    }
  } finally {
    recordingOperation.value = false
  }
}

const startRecordingTimer = () => {
  recordingTimer = setInterval(() => {
    const elapsed = Math.floor((Date.now() - recordingStartTime) / 1000)
    const hours = Math.floor(elapsed / 3600)
    const minutes = Math.floor((elapsed % 3600) / 60)
    const seconds = elapsed % 60
    
    recordingTime.value = `${hours.toString().padStart(2, '0')}:${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`
  }, 1000)
}

const stopRecordingTimer = () => {
  if (recordingTimer) {
    clearInterval(recordingTimer)
    recordingTimer = null
  }
}

const onStreamTypeChange = () => {
  // Handle stream type change
  console.log('Stream type changed to:', activeCamera.value.streamType)
}

const onQualityChange = () => {
  // Handle quality change
  console.log('Quality changed to:', quality.value)
}

const onAutoSnapshotChange = () => {
  if (autoSnapshot.value) {
    startAutoSnapshot()
  } else {
    stopAutoSnapshot()
  }
}

const onIntervalChange = () => {
  if (autoSnapshot.value) {
    stopAutoSnapshot()
    startAutoSnapshot()
  }
}

const startAutoSnapshot = () => {
  autoSnapshotTimer = setInterval(() => {
    if (activeCamera.value?.connected) {
      takeSnapshot()
    }
  }, autoSnapshotInterval.value * 1000)
}

const stopAutoSnapshot = () => {
  if (autoSnapshotTimer) {
    clearInterval(autoSnapshotTimer)
    autoSnapshotTimer = null
  }
}

const formatUptime = (seconds) => {
  if (!seconds) return '0 วินาที'
  
  const hours = Math.floor(seconds / 3600)
  const minutes = Math.floor((seconds % 3600) / 60)
  const secs = Math.floor(seconds % 60)
  
  if (hours > 0) {
    return `${hours} ชั่วโมง ${minutes} นาที`
  } else if (minutes > 0) {
    return `${minutes} นาที ${secs} วินาที`
  } else {
    return `${secs} วินาที`
  }
}

// Clean up timers
onUnmounted(() => {
  stopRecordingTimer()
  stopAutoSnapshot()
})

// Watch for camera changes
watch(() => cameraStore.activeCamera, () => {
  // Reset recording state when camera changes
  if (recording.value) {
    recording.value = false
    stopRecordingTimer()
    recordingTime.value = '00:00:00'
  }
})
</script>

<style scoped>
.camera-controls {
  grid-area: controls;
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(10px);
  border-radius: 15px;
  padding: 1.5rem;
  border: 1px solid rgba(255, 255, 255, 0.2);
  max-height: 600px;
  overflow-y: auto;
}

.camera-controls h3 {
  margin-bottom: 1rem;
  color: #fff;
  font-size: 1.2rem;
}

.no-camera {
  text-align: center;
  color: rgba(255, 255, 255, 0.7);
  padding: 2rem;
}

.controls-container {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.control-section {
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
  padding-bottom: 1rem;
}

.control-section:last-child {
  border-bottom: none;
  padding-bottom: 0;
}

.control-section h4 {
  color: #fff;
  font-size: 1rem;
  margin-bottom: 0.75rem;
}

.control-buttons {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.btn-control {
  padding: 0.75rem 1rem;
  background: rgba(255, 255, 255, 0.1);
  color: #fff;
  border: 1px solid rgba(255, 255, 255, 0.3);
  border-radius: 8px;
  font-size: 0.9rem;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn-control:hover:not(:disabled) {
  background: rgba(255, 255, 255, 0.2);
}

.btn-control:disabled {
  opacity: 0.7;
  cursor: not-allowed;
}

.btn-control.recording {
  background: rgba(244, 67, 54, 0.3);
  border-color: #f44336;
  animation: pulse 1.5s infinite;
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.7; }
}

.recording-info {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.5rem;
  background: rgba(244, 67, 54, 0.2);
  border-radius: 6px;
  color: #fff;
  font-family: 'Courier New', monospace;
}

.recording-indicator {
  animation: blink 1s infinite;
}

@keyframes blink {
  0%, 50% { opacity: 1; }
  51%, 100% { opacity: 0; }
}

.settings-grid {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.setting-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 1rem;
}

.setting-item label {
  color: rgba(255, 255, 255, 0.9);
  font-size: 0.9rem;
  min-width: 100px;
}

.setting-item select,
.setting-item input[type="number"] {
  flex: 1;
  padding: 0.5rem;
  background: rgba(255, 255, 255, 0.1);
  color: #fff;
  border: 1px solid rgba(255, 255, 255, 0.3);
  border-radius: 6px;
  font-size: 0.85rem;
}

.toggle-switch {
  position: relative;
  width: 50px;
  height: 24px;
}

.toggle-switch input[type="checkbox"] {
  display: none;
}

.slider {
  position: absolute;
  cursor: pointer;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-color: rgba(255, 255, 255, 0.3);
  transition: 0.4s;
  border-radius: 24px;
}

.slider:before {
  position: absolute;
  content: "";
  height: 18px;
  width: 18px;
  left: 3px;
  bottom: 3px;
  background-color: white;
  transition: 0.4s;
  border-radius: 50%;
}

input:checked + .slider {
  background-color: #4CAF50;
}

input:checked + .slider:before {
  transform: translateX(26px);
}

.camera-stats {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.stat-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0.5rem;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 6px;
}

.stat-label {
  color: rgba(255, 255, 255, 0.8);
  font-size: 0.85rem;
}

.stat-value {
  color: #fff;
  font-weight: 600;
  font-size: 0.85rem;
  font-family: 'Courier New', monospace;
}

.stat-value.online {
  color: #4CAF50;
}

.stat-value.offline {
  color: #f44336;
}

/* Scrollbar styling */
.camera-controls::-webkit-scrollbar {
  width: 4px;
}

.camera-controls::-webkit-scrollbar-track {
  background: rgba(255, 255, 255, 0.1);
  border-radius: 2px;
}

.camera-controls::-webkit-scrollbar-thumb {
  background: rgba(255, 255, 255, 0.3);
  border-radius: 2px;
}
</style>

<template>
  <div class="camera-stream">
    <h3>Live Stream</h3>
    
    <!-- No Active Camera -->
    <div v-if="!cameraStore.activeCamera" class="no-stream">
      <div class="placeholder">
        <span class="camera-icon">VIDEO</span>
        <p>กรุณาเลือกกล้องที่ต้องการดู</p>
        <small>คลิกที่รายชื่อกล้องด้านซ้าย</small>
      </div>
    </div>
    
    <!-- Active Camera Stream -->
    <div v-else class="stream-container">
      <div class="stream-header">
        <h4>{{ activeCamera.name }}</h4>
        <div class="stream-info">
          <span :class="['status-badge', activeCamera.connected ? 'online' : 'offline']">
            {{ activeCamera.connected ? 'เชื่อมต่อ' : 'ขาดการเชื่อมต่อ' }}
          </span>
          <span v-if="activeCamera.info" class="fps-info">
            {{ activeCamera.info.fps?.toFixed(1) || 0 }} FPS
          </span>
        </div>
      </div>
      
      <!-- MJPEG Stream -->
      <div v-if="activeCamera.streamType === 'mjpeg'" class="mjpeg-stream">
        <img
          :src="streamUrl"
          :alt="`Stream from ${activeCamera.name}`"
          class="stream-image"
          @load="onStreamLoad"
          @error="onStreamError"
          @click="openFullscreen"
        />
        
        <div class="stream-overlay" v-if="!streamLoaded">
          <div class="loading-spinner"></div>
          <p>กำลังโหลดสตรีม...</p>
        </div>
      </div>
      
      <!-- Snapshot Mode -->
      <div v-else-if="activeCamera.streamType === 'snapshot'" class="snapshot-mode">
        <div v-if="snapshotUrl" class="snapshot-container">
          <img
            :src="snapshotUrl"
            :alt="`Snapshot from ${activeCamera.name}`"
            class="snapshot-image"
            @click="openFullscreen"
          />
          <div class="snapshot-info">
            <small>ถ่ายเมื่อ: {{ snapshotTime }}</small>
          </div>
        </div>
        
        <div v-else class="snapshot-placeholder">
          <span class="camera-icon">SNAPSHOT</span>
          <p>กดปุ่ม "ถ่ายภาพ" เพื่อดูภาพจากกล้อง</p>
        </div>
      </div>
      
      <!-- Stream Actions -->
      <div class="stream-actions">
        <button @click="openInNewTab" class="btn-action">
          เปิดในหน้าต่างใหม่
        </button>
        
        <button @click="toggleFullscreen" class="btn-action">
          {{ isFullscreen ? 'ย่อ' : 'ขยาย' }}
        </button>
        
        <button @click="refreshStream" class="btn-action" :disabled="refreshingStream">
          {{ refreshingStream ? 'กำลังโหลด...' : 'รีเฟรช' }}
        </button>
      </div>
    </div>
    
    <!-- Fullscreen Modal -->
    <div v-if="showFullscreen" class="fullscreen-modal" @click="closeFullscreen">
      <img
        :src="fullscreenImageUrl"
        class="fullscreen-image"
        @click.stop
      />
      <button @click="closeFullscreen" class="close-btn">ปิด</button>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { useCameraStore } from '../stores/camera'

const cameraStore = useCameraStore()

const streamLoaded = ref(false)
const refreshingStream = ref(false)
const isFullscreen = ref(false)
const showFullscreen = ref(false)
const fullscreenImageUrl = ref('')
const snapshotUrl = ref('')
const snapshotTime = ref('')

const activeCamera = computed(() => {
  return cameraStore.cameras.find(c => c.name === cameraStore.activeCamera)
})

const streamUrl = computed(() => {
  if (!activeCamera.value || !activeCamera.value.connected) return ''
  return `/api/stream/${activeCamera.value.name}?t=${Date.now()}`
})

const onStreamLoad = () => {
  streamLoaded.value = true
}

const onStreamError = () => {
  streamLoaded.value = false
  console.error('Stream loading error')
}

const openFullscreen = () => {
  if (activeCamera.value?.streamType === 'mjpeg') {
    fullscreenImageUrl.value = streamUrl.value
  } else if (snapshotUrl.value) {
    fullscreenImageUrl.value = snapshotUrl.value
  }
  showFullscreen.value = true
}

const closeFullscreen = () => {
  showFullscreen.value = false
  fullscreenImageUrl.value = ''
}

const openInNewTab = () => {
  if (streamUrl.value) {
    window.open(streamUrl.value, '_blank')
  }
}

const toggleFullscreen = () => {
  isFullscreen.value = !isFullscreen.value
}

const refreshStream = () => {
  refreshingStream.value = true
  streamLoaded.value = false
  
  // Force reload the stream
  setTimeout(() => {
    refreshingStream.value = false
  }, 1000)
}

// Watch for active camera changes
watch(() => cameraStore.activeCamera, (newCamera) => {
  streamLoaded.value = false
  snapshotUrl.value = ''
  snapshotTime.value = ''
  
  if (newCamera) {
    // Initialize stream for new camera
    setTimeout(() => {
      streamLoaded.value = false
    }, 100)
  }
}, { immediate: true })

const takeSnapshot = async () => {
  if (!activeCamera.value) return
  
  try {
    const response = await fetch(`/api/snapshot/${activeCamera.value.name}`)
    const blob = await response.blob()
    const url = URL.createObjectURL(blob)
    
    snapshotUrl.value = url
    snapshotTime.value = new Date().toLocaleString('th-TH')
  } catch (error) {
    console.error('Error taking snapshot:', error)
  }
}

// Expose takeSnapshot for CameraControls
defineExpose({ takeSnapshot })
</script>

<style scoped>
.camera-stream {
  grid-area: stream;
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(10px);
  border-radius: 15px;
  padding: 1.5rem;
  border: 1px solid rgba(255, 255, 255, 0.2);
  display: flex;
  flex-direction: column;
}

.camera-stream h3 {
  margin-bottom: 1rem;
  color: #fff;
  font-size: 1.2rem;
}

.no-stream {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
}

.placeholder,
.snapshot-placeholder {
  text-align: center;
  color: rgba(255, 255, 255, 0.7);
  padding: 3rem;
}

.camera-icon {
  font-size: 3rem;
  display: block;
  margin-bottom: 1rem;
  color: rgba(255, 255, 255, 0.5);
  font-weight: 600;
  letter-spacing: 2px;
}

.stream-container {
  flex: 1;
  display: flex;
  flex-direction: column;
}

.stream-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
  padding-bottom: 0.5rem;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.stream-header h4 {
  color: #fff;
  font-size: 1.1rem;
  margin: 0;
}

.stream-info {
  display: flex;
  align-items: center;
  gap: 1rem;
  font-size: 0.85rem;
}

.status-badge {
  padding: 0.25rem 0.75rem;
  border-radius: 12px;
  font-weight: 500;
  font-size: 0.8rem;
}

.status-badge.online {
  background: rgba(76, 175, 80, 0.2);
  color: #4CAF50;
  border: 1px solid rgba(76, 175, 80, 0.3);
}

.status-badge.offline {
  background: rgba(244, 67, 54, 0.2);
  color: #f44336;
  border: 1px solid rgba(244, 67, 54, 0.3);
}

.fps-info {
  color: rgba(255, 255, 255, 0.8);
}

.mjpeg-stream,
.snapshot-container {
  flex: 1;
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(0, 0, 0, 0.2);
  border-radius: 10px;
  overflow: hidden;
}

.stream-image,
.snapshot-image {
  max-width: 100%;
  max-height: 100%;
  object-fit: contain;
  cursor: pointer;
  border-radius: 8px;
}

.stream-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.7);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: white;
}

.loading-spinner {
  width: 40px;
  height: 40px;
  border: 4px solid rgba(255, 255, 255, 0.3);
  border-top: 4px solid #fff;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin-bottom: 1rem;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.snapshot-info {
  position: absolute;
  bottom: 10px;
  right: 10px;
  background: rgba(0, 0, 0, 0.7);
  color: white;
  padding: 0.5rem;
  border-radius: 5px;
  font-size: 0.8rem;
}

.stream-actions {
  display: flex;
  gap: 0.5rem;
  margin-top: 1rem;
  justify-content: center;
}

.btn-action {
  padding: 0.5rem 1rem;
  background: rgba(255, 255, 255, 0.1);
  border: 1px solid rgba(255, 255, 255, 0.3);
  border-radius: 8px;
  color: white;
  cursor: pointer;
  font-size: 0.9rem;
  transition: all 0.3s ease;
}

.btn-action:hover:not(:disabled) {
  background: rgba(255, 255, 255, 0.2);
  border-color: rgba(255, 255, 255, 0.5);
}

.btn-action:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.fullscreen-modal {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.9);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.fullscreen-image {
  max-width: 90%;
  max-height: 90%;
  object-fit: contain;
}

.close-btn {
  position: absolute;
  top: 20px;
  right: 30px;
  background: rgba(255, 255, 255, 0.2);
  border: none;
  color: white;
  font-size: 2rem;
  cursor: pointer;
  padding: 10px 15px;
  border-radius: 50%;
  transition: all 0.3s ease;
}

.close-btn:hover {
  background: rgba(255, 255, 255, 0.3);
}
</style>
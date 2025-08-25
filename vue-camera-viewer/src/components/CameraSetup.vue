<template>
  <div class="camera-setup">
    <h3>เชื่อมต่อกล้อง RTSP</h3>
    
    <form @submit.prevent="addCamera" class="setup-form">
      <div class="form-group">
        <label for="cameraName">ชื่อกล้อง:</label>
        <input
          id="cameraName"
          v-model="form.name"
          type="text"
          placeholder="เช่น Camera1, Lobby..."
          required
        />
      </div>
      
      <div class="form-group">
        <label for="rtspUrl">RTSP URL:</label>
        <input
          id="rtspUrl"
          v-model="form.rtspUrl"
          type="text"
          placeholder="rtsp://username:password@ip:port/path"
          required
        />
      </div>
      
      <div class="form-group">
        <label for="streamType">ประเภทสตรีม:</label>
        <select id="streamType" v-model="form.streamType">
          <option value="mjpeg">MJPEG (Real-time)</option>
          <option value="snapshot">Snapshot Only</option>
        </select>
      </div>
      
      <button type="submit" :disabled="loading" class="btn-primary">
        {{ loading ? 'กำลังเชื่อมต่อ...' : 'เชื่อมต่อกล้อง' }}
      </button>
    </form>
    
    <!-- Status Messages -->
    <div v-if="message" :class="['status', messageType]">
      {{ message }}
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useCameraStore } from '../stores/camera'

const cameraStore = useCameraStore()

const form = reactive({
  name: 'Camera1',
  rtspUrl: 'rtsp://admin:88888888@192.168.1.115:10554/tcp/av0_0',
  streamType: 'mjpeg'
})

const loading = ref(false)
const message = ref('')
const messageType = ref('info')

const addCamera = async () => {
  loading.value = true
  message.value = 'กำลังเชื่อมต่อกล้อง...'
  messageType.value = 'info'
  
  try {
    await cameraStore.addCamera(form.name, form.rtspUrl, form.streamType)
    message.value = 'เชื่อมต่อกล้องสำเร็จ!'
    messageType.value = 'success'
    
    // Reset form (except URL for convenience)
    form.name = ''
  } catch (error) {
    message.value = `ไม่สามารถเชื่อมต่อได้: ${error.message}`
    messageType.value = 'error'
  } finally {
    loading.value = false
    
    // Clear message after 5 seconds
    setTimeout(() => {
      message.value = ''
    }, 5000)
  }
}
</script>

<style scoped>
.camera-setup {
  grid-area: setup;
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(10px);
  border-radius: 15px;
  padding: 1.5rem;
  border: 1px solid rgba(255, 255, 255, 0.2);
}

.camera-setup h3 {
  margin-bottom: 1rem;
  color: #fff;
  font-size: 1.2rem;
}

.setup-form {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.form-group label {
  font-weight: 600;
  color: #fff;
  font-size: 0.9rem;
}

.form-group input,
.form-group select {
  padding: 0.75rem;
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.1);
  color: #fff;
  font-size: 1rem;
  transition: all 0.3s ease;
}

.form-group input::placeholder {
  color: rgba(255, 255, 255, 0.6);
}

.form-group input:focus,
.form-group select:focus {
  outline: none;
  border-color: #4CAF50;
  background: rgba(255, 255, 255, 0.2);
}

.btn-primary {
  padding: 0.75rem 1.5rem;
  background: linear-gradient(45deg, #4CAF50, #45a049);
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  text-transform: none;
}

.btn-primary:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(76, 175, 80, 0.4);
}

.btn-primary:disabled {
  opacity: 0.7;
  cursor: not-allowed;
  transform: none;
}

.status {
  margin-top: 1rem;
  padding: 0.75rem;
  border-radius: 8px;
  font-weight: 500;
  animation: slideIn 0.3s ease;
}

.status.success {
  background: rgba(76, 175, 80, 0.2);
  border: 1px solid rgba(76, 175, 80, 0.5);
  color: #4CAF50;
}

.status.error {
  background: rgba(244, 67, 54, 0.2);
  border: 1px solid rgba(244, 67, 54, 0.5);
  color: #f44336;
}

.status.info {
  background: rgba(33, 150, 243, 0.2);
  border: 1px solid rgba(33, 150, 243, 0.5);
  color: #2196F3;
}

@keyframes slideIn {
  from {
    opacity: 0;
    transform: translateY(-10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}
</style>

<template>
  <div class="camera-list">
    <h3>กล้องที่เชื่อมต่อ</h3>
    
    <div v-if="cameraStore.cameras.length === 0" class="no-cameras">
      <p>ยังไม่มีกล้องที่เชื่อมต่อ</p>
      <small>กรุณาเพิ่มกล้องด้านซ้าย</small>
    </div>
    
    <div v-else class="camera-items">
      <div
        v-for="camera in cameraStore.cameras"
        :key="camera.name"
        :class="['camera-item', { active: camera.name === cameraStore.activeCamera }]"
        @click="selectCamera(camera.name)"
      >
        <div class="camera-info">
          <div class="camera-name">{{ camera.name }}</div>
          <div class="camera-status">
            <span :class="['status-dot', camera.connected ? 'online' : 'offline']"></span>
            {{ camera.connected ? 'เชื่อมต่อแล้ว' : 'ไม่ได้เชื่อมต่อ' }}
          </div>
          <div v-if="camera.connected && camera.info" class="camera-stats">
            <small>FPS: {{ camera.info.fps?.toFixed(1) || 0 }}</small>
            <small>เฟรม: {{ camera.info.frame_count || 0 }}</small>
          </div>
        </div>
        
        <div class="camera-actions">
          <button
            @click.stop="refreshCamera(camera.name)"
            class="btn-refresh"
            :disabled="refreshing === camera.name"
          >
            {{ refreshing === camera.name ? 'โหลด...' : 'รีเฟรช' }}
          </button>
          
          <button
            @click.stop="removeCamera(camera.name)"
            class="btn-remove"
          >
            ลบ
          </button>
        </div>
      </div>
    </div>
    
    <div class="list-actions">
      <button @click="refreshAll" :disabled="refreshingAll" class="btn-secondary">
        {{ refreshingAll ? 'กำลังอัพเดท...' : 'อัพเดททั้งหมด' }}
      </button>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useCameraStore } from '../stores/camera'

const cameraStore = useCameraStore()

const refreshing = ref('')
const refreshingAll = ref(false)
let intervalId = null

const selectCamera = (cameraName) => {
  cameraStore.setActiveCamera(cameraName)
}

const refreshCamera = async (cameraName) => {
  refreshing.value = cameraName
  try {
    await cameraStore.refreshCameraInfo(cameraName)
  } finally {
    refreshing.value = ''
  }
}

const removeCamera = async (cameraName) => {
  if (confirm(`ต้องการลบกล้อง "${cameraName}" หรือไม่?`)) {
    await cameraStore.removeCamera(cameraName)
  }
}

const refreshAll = async () => {
  refreshingAll.value = true
  try {
    await cameraStore.refreshAllCameraInfo()
  } finally {
    refreshingAll.value = false
  }
}

// Auto refresh every 5 seconds
onMounted(() => {
  intervalId = setInterval(() => {
    if (!refreshingAll.value) {
      cameraStore.refreshAllCameraInfo()
    }
  }, 5000)
})

onUnmounted(() => {
  if (intervalId) {
    clearInterval(intervalId)
  }
})
</script>

<style scoped>
.camera-list {
  grid-area: list;
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(10px);
  border-radius: 15px;
  padding: 1.5rem;
  border: 1px solid rgba(255, 255, 255, 0.2);
  display: flex;
  flex-direction: column;
  max-height: 400px;
}

.camera-list h3 {
  margin-bottom: 1rem;
  color: #fff;
  font-size: 1.2rem;
}

.no-cameras {
  text-align: center;
  padding: 2rem;
  color: rgba(255, 255, 255, 0.7);
}

.camera-items {
  flex: 1;
  overflow-y: auto;
  margin-bottom: 1rem;
}

.camera-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1rem;
  margin-bottom: 0.5rem;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 10px;
  border: 2px solid transparent;
  cursor: pointer;
  transition: all 0.3s ease;
}

.camera-item:hover {
  background: rgba(255, 255, 255, 0.1);
  border-color: rgba(255, 255, 255, 0.3);
}

.camera-item.active {
  background: rgba(76, 175, 80, 0.2);
  border-color: #4CAF50;
}

.camera-info {
  flex: 1;
}

.camera-name {
  font-weight: 600;
  color: #fff;
  font-size: 1rem;
  margin-bottom: 0.25rem;
}

.camera-status {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-size: 0.85rem;
  color: rgba(255, 255, 255, 0.8);
  margin-bottom: 0.25rem;
}

.status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
}

.status-dot.online {
  background: #4CAF50;
  box-shadow: 0 0 6px #4CAF50;
}

.status-dot.offline {
  background: #f44336;
}

.camera-stats {
  display: flex;
  gap: 1rem;
  color: rgba(255, 255, 255, 0.6);
  font-size: 0.75rem;
}

.camera-actions {
  display: flex;
  gap: 0.5rem;
}

.btn-refresh,
.btn-remove {
  padding: 0.5rem;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 0.9rem;
  transition: all 0.3s ease;
}

.btn-refresh {
  background: rgba(33, 150, 243, 0.2);
  color: #2196F3;
}

.btn-refresh:hover:not(:disabled) {
  background: rgba(33, 150, 243, 0.4);
}

.btn-remove {
  background: rgba(244, 67, 54, 0.2);
  color: #f44336;
}

.btn-remove:hover {
  background: rgba(244, 67, 54, 0.4);
}

.list-actions {
  border-top: 1px solid rgba(255, 255, 255, 0.1);
  padding-top: 1rem;
}

.btn-secondary {
  width: 100%;
  padding: 0.75rem;
  background: rgba(255, 255, 255, 0.1);
  color: #fff;
  border: 1px solid rgba(255, 255, 255, 0.3);
  border-radius: 8px;
  font-size: 0.9rem;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn-secondary:hover:not(:disabled) {
  background: rgba(255, 255, 255, 0.2);
}

.btn-secondary:disabled {
  opacity: 0.7;
  cursor: not-allowed;
}

/* Scrollbar styling */
.camera-items::-webkit-scrollbar {
  width: 4px;
}

.camera-items::-webkit-scrollbar-track {
  background: rgba(255, 255, 255, 0.1);
  border-radius: 2px;
}

.camera-items::-webkit-scrollbar-thumb {
  background: rgba(255, 255, 255, 0.3);
  border-radius: 2px;
}
</style>

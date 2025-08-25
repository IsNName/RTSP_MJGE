<template>
  <div class="app">
    <header class="header">
      <h1>Vue RTSP Camera Viewer</h1>
      <p>เชื่อมต่อและดูสตรีมจากกล้อง RTSP</p>
    </header>

    <main class="main-content">
      <div class="container">
        <!-- Camera Setup Form -->
        <CameraSetup />
        
        <!-- Camera List -->
        <CameraList />
        
        <!-- Active Camera Stream -->
        <CameraStream />
        
        <!-- Camera Controls -->
        <CameraControls />
      </div>
    </main>
  </div>
</template>

<script setup>
import CameraSetup from './components/CameraSetup.vue'
import CameraList from './components/CameraList.vue'
import CameraStream from './components/CameraStream.vue'
import CameraControls from './components/CameraControls.vue'
</script>

<style scoped>
.app {
  min-height: 100vh;
  color: white;
}

.header {
  text-align: center;
  padding: 3rem 2rem;
  background: rgba(0, 0, 0, 0.15);
  backdrop-filter: blur(15px);
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.header h1 {
  font-size: 2.8rem;
  margin-bottom: 0.75rem;
  text-shadow: 2px 2px 8px rgba(0, 0, 0, 0.4);
  font-weight: 700;
  background: linear-gradient(135deg, #ffffff 0%, #e0e7ff 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.header p {
  font-size: 1.2rem;
  opacity: 0.9;
  font-weight: 400;
  color: rgba(255, 255, 255, 0.85);
}

.main-content {
  padding: 2rem;
}

.container {
  max-width: 1200px;
  margin: 0 auto;
  display: grid;
  grid-template-columns: 1fr 2fr;
  grid-template-rows: auto auto 1fr;
  gap: 2rem;
  grid-template-areas: 
    "setup stream"
    "list stream"
    "controls stream";
}

@media (max-width: 768px) {
  .container {
    grid-template-columns: 1fr;
    grid-template-areas: 
      "setup"
      "list"
      "stream"
      "controls";
  }
}
</style>

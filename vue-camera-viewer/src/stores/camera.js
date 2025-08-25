import { defineStore } from 'pinia'
import axios from 'axios'

// Configure axios base URL
axios.defaults.baseURL = 'http://localhost:5000'

export const useCameraStore = defineStore('camera', {
  state: () => ({
    cameras: [],
    activeCamera: null,
    loading: false,
    error: null
  }),

  getters: {
    activeCameraData: (state) => {
      return state.cameras.find(camera => camera.name === state.activeCamera)
    },

    connectedCameras: (state) => {
      return state.cameras.filter(camera => camera.connected)
    },

    totalCameras: (state) => {
      return state.cameras.length
    }
  },

  actions: {
    async addCamera(name, rtspUrl, streamType = 'mjpeg') {
      this.loading = true
      this.error = null

      try {
        const response = await axios.post('/add_camera', {
          name: name,
          rtsp_url: rtspUrl
        })

        if (response.data.success) {
          // Add camera to store
          const newCamera = {
            name: name,
            rtspUrl: rtspUrl,
            streamType: streamType,
            connected: true,
            info: null,
            addedAt: new Date().toISOString()
          }

          this.cameras.push(newCamera)

          // Set as active camera if it's the first one
          if (this.cameras.length === 1) {
            this.setActiveCamera(name)
          }

          // Get camera info
          await this.refreshCameraInfo(name)

          return newCamera
        } else {
          throw new Error(response.data.message || 'ไม่สามารถเชื่อมต่อกล้องได้')
        }
      } catch (error) {
        this.error = error.message || 'เกิดข้อผิดพลาดในการเชื่อมต่อ'
        throw error
      } finally {
        this.loading = false
      }
    },

    async removeCamera(name) {
      this.loading = true

      try {
        await axios.post('/remove_camera', { name: name })

        // Remove from store
        const index = this.cameras.findIndex(camera => camera.name === name)
        if (index > -1) {
          this.cameras.splice(index, 1)
        }

        // Update active camera if needed
        if (this.activeCamera === name) {
          if (this.cameras.length > 0) {
            this.setActiveCamera(this.cameras[0].name)
          } else {
            this.activeCamera = null
          }
        }
      } catch (error) {
        console.error('Error removing camera:', error)
        // Remove from store anyway (local cleanup)
        const index = this.cameras.findIndex(camera => camera.name === name)
        if (index > -1) {
          this.cameras.splice(index, 1)
        }
      } finally {
        this.loading = false
      }
    },

    setActiveCamera(name) {
      if (this.cameras.find(camera => camera.name === name)) {
        this.activeCamera = name
      }
    },

    async refreshCameraInfo(name) {
      try {
        const response = await axios.get(`/camera_info/${name}`)
        const camera = this.cameras.find(c => c.name === name)
        
        if (camera) {
          camera.info = response.data
          camera.connected = response.data.connected || false
        }

        return response.data
      } catch (error) {
        console.error(`Error refreshing camera info for ${name}:`, error)
        // Mark as disconnected on error
        const camera = this.cameras.find(c => c.name === name)
        if (camera) {
          camera.connected = false
        }
      }
    },

    async refreshAllCameraInfo() {
      const promises = this.cameras.map(camera => 
        this.refreshCameraInfo(camera.name)
      )

      try {
        await Promise.allSettled(promises)
      } catch (error) {
        console.error('Error refreshing all camera info:', error)
      }
    },

    async takeSnapshot(cameraName) {
      try {
        const response = await axios.get(`/snapshot/${cameraName}`, {
          responseType: 'blob'
        })

        // Create download link
        const url = URL.createObjectURL(response.data)
        const a = document.createElement('a')
        a.href = url
        a.download = `${cameraName}_${new Date().toISOString().replace(/[:.]/g, '-')}.jpg`
        document.body.appendChild(a)
        a.click()
        document.body.removeChild(a)
        URL.revokeObjectURL(url)

        return response.data
      } catch (error) {
        console.error(`Error taking snapshot from ${cameraName}:`, error)
        throw error
      }
    },

    // Utility actions
    clearError() {
      this.error = null
    },

    updateCameraStreamType(name, streamType) {
      const camera = this.cameras.find(c => c.name === name)
      if (camera) {
        camera.streamType = streamType
      }
    },

    getCameraByName(name) {
      return this.cameras.find(camera => camera.name === name)
    },

    // Persistence actions (for future use)
    saveCameraSettings() {
      const settings = {
        cameras: this.cameras.map(camera => ({
          name: camera.name,
          rtspUrl: camera.rtspUrl,
          streamType: camera.streamType
        })),
        activeCamera: this.activeCamera
      }

      localStorage.setItem('cameraSettings', JSON.stringify(settings))
    },

    loadCameraSettings() {
      try {
        const settings = localStorage.getItem('cameraSettings')
        if (settings) {
          const parsed = JSON.parse(settings)
          // Don't auto-connect cameras on load, just remember settings
          console.log('Saved camera settings found:', parsed)
        }
      } catch (error) {
        console.error('Error loading camera settings:', error)
      }
    }
  }
})

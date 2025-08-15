<template>
  <div class="threejs-container">
    <div ref="container" class="threejs-canvas"></div>
    <div class="threejs-overlay">
      <div class="loading" v-if="loading">
        <a-spin size="large" />
        <div class="loading-text">加载3D场景中...</div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import * as THREE from 'three'
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls'

const container = ref(null)
const loading = ref(true)

let scene, camera, renderer, controls, clock
let animationId = null

const initThreeJS = () => {
  // 创建场景
  scene = new THREE.Scene()
  scene.background = new THREE.Color(0x0c1426)
  
  // 创建相机
  camera = new THREE.PerspectiveCamera(
    75,
    container.value.clientWidth / container.value.clientHeight,
    0.1,
    1000
  )
  camera.position.set(5, 5, 5)
  
  // 创建渲染器
  renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true })
  renderer.setSize(container.value.clientWidth, container.value.clientHeight)
  renderer.shadowMap.enabled = true
  renderer.shadowMap.type = THREE.PCFSoftShadowMap
  container.value.appendChild(renderer.domElement)
  
  // 添加轨道控制器
  controls = new OrbitControls(camera, renderer.domElement)
  controls.enableDamping = true
  controls.dampingFactor = 0.05
  controls.screenSpacePanning = false
  controls.minDistance = 2
  controls.maxDistance = 20
  controls.maxPolarAngle = Math.PI / 2
  
  // 添加光源
  const ambientLight = new THREE.AmbientLight(0x404040, 0.6)
  scene.add(ambientLight)
  
  const directionalLight = new THREE.DirectionalLight(0xffffff, 0.8)
  directionalLight.position.set(10, 10, 5)
  directionalLight.castShadow = true
  directionalLight.shadow.mapSize.width = 2048
  directionalLight.shadow.mapSize.height = 2048
  scene.add(directionalLight)
  
  // 添加点光源
  const pointLight = new THREE.PointLight(0x1890ff, 1, 100)
  pointLight.position.set(0, 10, 0)
  scene.add(pointLight)
  
  // 创建中间的box
  createCenterBox()
  
  // 创建地面
  createGround()
  
  // 时钟
  clock = new THREE.Clock()
  
  // 开始动画
  animate()
  
  // 窗口大小调整
  window.addEventListener('resize', onWindowResize)
  
  loading.value = false
}

const createCenterBox = () => {
  // 创建一个简单的box
  const boxGeometry = new THREE.BoxGeometry(2, 2, 2)
  const boxMaterial = new THREE.MeshPhongMaterial({ 
    color: 0x4facfe,
    transparent: true,
    opacity: 0.8
  })
  const box = new THREE.Mesh(boxGeometry, boxMaterial)
  box.position.set(0, 1, 0)
  box.castShadow = true
  box.receiveShadow = true
  scene.add(box)
  
  // 添加边框
  const edges = new THREE.EdgesGeometry(boxGeometry)
  const lineMaterial = new THREE.LineBasicMaterial({ color: 0x00f2fe })
  const wireframe = new THREE.LineSegments(edges, lineMaterial)
  wireframe.position.set(0, 1, 0)
  scene.add(wireframe)
}

const createGround = () => {
  const groundGeometry = new THREE.PlaneGeometry(20, 20)
  const groundMaterial = new THREE.MeshPhongMaterial({ 
    color: 0x2c3e50,
    transparent: true,
    opacity: 0.5
  })
  const ground = new THREE.Mesh(groundGeometry, groundMaterial)
  ground.rotation.x = -Math.PI / 2
  ground.receiveShadow = true
  scene.add(ground)
  
  // 添加网格
  const gridHelper = new THREE.GridHelper(20, 20, 0x444444, 0x222222)
  gridHelper.position.y = 0.01
  scene.add(gridHelper)
}

const animate = () => {
  animationId = requestAnimationFrame(animate)
  
  // 更新控制器
  controls.update()
  
  // 渲染场景
  renderer.render(scene, camera)
}

const onWindowResize = () => {
  if (container.value && camera && renderer) {
    camera.aspect = container.value.clientWidth / container.value.clientHeight
    camera.updateProjectionMatrix()
    renderer.setSize(container.value.clientWidth, container.value.clientHeight)
  }
}

onMounted(() => {
  initThreeJS()
})

onUnmounted(() => {
  if (animationId) {
    cancelAnimationFrame(animationId)
  }
  if (renderer) {
    renderer.dispose()
  }
  if (controls) {
    controls.dispose()
  }
  window.removeEventListener('resize', onWindowResize)
})
</script>

<style scoped>
.threejs-container {
  position: relative;
  width: 100%;
  height: 100%;
  border-radius: 8px;
  overflow: hidden;
}

.threejs-canvas {
  width: 100%;
  height: 100%;
}

.threejs-overlay {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  pointer-events: none;
}

.loading {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 16px;
  background: rgba(0, 0, 0, 0.7);
  padding: 24px;
  border-radius: 8px;
  backdrop-filter: blur(10px);
}

.loading-text {
  color: #ffffff;
  font-size: 14px;
}
</style>

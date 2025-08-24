import * as THREE from 'three'
import { FBXLoader } from 'three/examples/jsm/loaders/FBXLoader'
import { DRACOLoader } from 'three/examples/jsm/loaders/DRACOLoader'

/**
 * 3D模型缓存管理器
 * 负责模型的加载、缓存、优化和内存管理
 */
class ModelCacheManager {
  constructor() {
    this.cache = new Map() // 模型缓存
    this.loadingPromises = new Map() // 正在加载的Promise缓存
    this.loaders = this.initLoaders()
    this.maxCacheSize = 100 * 1024 * 1024 // 最大缓存大小 100MB
    this.currentCacheSize = 0
  }

  /**
   * 初始化加载器
   */
  initLoaders() {
    // FBX加载器
    const fbxLoader = new FBXLoader()
    
    // DRACO压缩加载器（用于优化）
    const dracoLoader = new DRACOLoader()
    dracoLoader.setDecoderPath('/draco/')
    
    return {
      fbx: fbxLoader,
      draco: dracoLoader
    }
  }

  /**
   * 计算模型大小（估算）
   */
  estimateModelSize(model) {
    let size = 0
    model.traverse((child) => {
      if (child.isMesh) {
        const geometry = child.geometry
        const material = child.material
        
        // 几何体大小估算
        if (geometry.attributes.position) {
          size += geometry.attributes.position.array.length * 4 // float32
        }
        if (geometry.attributes.normal) {
          size += geometry.attributes.normal.array.length * 4
        }
        if (geometry.attributes.uv) {
          size += geometry.attributes.uv.array.length * 4
        }
        if (geometry.index) {
          size += geometry.index.array.length * 4
        }
        
        // 材质贴图大小估算
        if (material && material.map && material.map.image) {
          const img = material.map.image
          size += img.width * img.height * 4 // RGBA
        }
      }
    })
    return size
  }

  /**
   * 优化模型
   */
  optimizeModel(model) {
    const optimizedModel = model.clone()
    
    optimizedModel.traverse((child) => {
      if (child.isMesh) {
        // 启用阴影
        child.castShadow = true
        child.receiveShadow = true
        
        // 优化材质
        if (child.material) {
          // 如果是数组材质，处理每个材质
          const materials = Array.isArray(child.material) ? child.material : [child.material]
          
          materials.forEach(material => {
            // 启用视锥体剔除
            material.side = THREE.FrontSide
            
            // 如果有透明度，优化渲染顺序
            if (material.transparent || material.opacity < 1) {
              material.transparent = true
              material.alphaTest = 0.001
            }
            
            // 优化贴图设置
            if (material.map) {
              material.map.generateMipmaps = true
              material.map.minFilter = THREE.LinearMipmapLinearFilter
              material.map.magFilter = THREE.LinearFilter
            }
          })
        }
        
        // 合并几何体（如果可能）
        if (child.geometry) {
          child.geometry.computeBoundingBox()
          child.geometry.computeBoundingSphere()
        }
      }
    })
    
    return optimizedModel
  }

  /**
   * 创建LOD（多层次细节）版本
   */
  createLODModel(model) {
    const lod = new THREE.LOD()
    
    // 原始高精度模型
    const highDetail = model.clone()
    lod.addLevel(highDetail, 0)
    
    // 中等精度模型（减少面数）
    const mediumDetail = model.clone()
    mediumDetail.traverse((child) => {
      if (child.isMesh && child.geometry) {
        // 这里可以添加几何体简化逻辑
        child.geometry.computeVertexNormals()
      }
    })
    lod.addLevel(mediumDetail, 50)
    
    // 低精度模型（进一步减少面数）
    const lowDetail = model.clone()
    lowDetail.traverse((child) => {
      if (child.isMesh && child.geometry) {
        // 更激进的简化
        child.geometry.computeVertexNormals()
      }
    })
    lod.addLevel(lowDetail, 200)
    
    return lod
  }

  /**
   * 缓存清理
   */
  cleanupCache() {
    if (this.currentCacheSize <= this.maxCacheSize) {
      return
    }

    // 按最后使用时间排序，删除最旧的模型
    const entries = Array.from(this.cache.entries())
    entries.sort((a, b) => a[1].lastUsed - b[1].lastUsed)
    
    while (this.currentCacheSize > this.maxCacheSize * 0.8 && entries.length > 0) {
      const [key, data] = entries.shift()
      this.currentCacheSize -= data.size
      
      // 释放模型资源
      this.disposeModel(data.model)
      this.cache.delete(key)
      
      console.log(`[ModelCache] 清理缓存: ${key}`)
    }
  }

  /**
   * 释放模型资源
   */
  disposeModel(model) {
    model.traverse((child) => {
      if (child.isMesh) {
        if (child.geometry) {
          child.geometry.dispose()
        }
        if (child.material) {
          const materials = Array.isArray(child.material) ? child.material : [child.material]
          materials.forEach(material => {
            material.dispose()
            // 释放贴图
            Object.values(material).forEach(value => {
              if (value && value.isTexture) {
                value.dispose()
              }
            })
          })
        }
      }
    })
  }

  /**
   * 加载模型
   */
  async loadModel(url, options = {}) {
    const {
      enableLOD = true,
      enableOptimization = true,
      enableCaching = true,
      onProgress = null
    } = options

    // 检查缓存
    if (enableCaching && this.cache.has(url)) {
      const cached = this.cache.get(url)
      cached.lastUsed = Date.now()
      console.log(`[ModelCache] 从缓存加载模型: ${url}`)
      return cached.model.clone()
    }

    // 检查是否正在加载
    if (this.loadingPromises.has(url)) {
      console.log(`[ModelCache] 等待模型加载完成: ${url}`)
      return this.loadingPromises.get(url)
    }

    // 创建加载Promise
    const loadingPromise = new Promise((resolve, reject) => {
      console.log(`[ModelCache] 开始加载模型: ${url}`)
      
      this.loaders.fbx.load(
        url,
        (fbx) => {
          try {
            let model = fbx
            
            // 优化模型
            if (enableOptimization) {
              model = this.optimizeModel(model)
            }
            
            // 创建LOD版本
            if (enableLOD) {
              model = this.createLODModel(model)
            }
            
            // 缓存模型
            if (enableCaching) {
              const size = this.estimateModelSize(model)
              this.cache.set(url, {
                model: model.clone(),
                size,
                lastUsed: Date.now(),
                loadTime: Date.now()
              })
              this.currentCacheSize += size
              
              // 清理缓存
              this.cleanupCache()
              
              console.log(`[ModelCache] 模型已缓存: ${url}, 大小: ${(size / 1024 / 1024).toFixed(2)}MB`)
            }
            
            // 清理loading Promise
            this.loadingPromises.delete(url)
            
            resolve(model.clone())
          } catch (error) {
            this.loadingPromises.delete(url)
            reject(error)
          }
        },
        (progress) => {
          if (onProgress) {
            const percentage = (progress.loaded / progress.total) * 100
            onProgress(percentage, progress)
          }
        },
        (error) => {
          console.error(`[ModelCache] 模型加载失败: ${url}`, error)
          this.loadingPromises.delete(url)
          reject(error)
        }
      )
    })

    this.loadingPromises.set(url, loadingPromise)
    return loadingPromise
  }

  /**
   * 预加载模型
   */
  async preloadModel(url, options = {}) {
    try {
      await this.loadModel(url, options)
      console.log(`[ModelCache] 预加载完成: ${url}`)
    } catch (error) {
      console.error(`[ModelCache] 预加载失败: ${url}`, error)
    }
  }

  /**
   * 批量预加载
   */
  async preloadModels(urls, options = {}) {
    const promises = urls.map(url => this.preloadModel(url, options))
    return Promise.allSettled(promises)
  }

  /**
   * 获取缓存信息
   */
  getCacheInfo() {
    return {
      cacheSize: this.currentCacheSize,
      maxCacheSize: this.maxCacheSize,
      cachedModels: this.cache.size,
      cacheUsage: (this.currentCacheSize / this.maxCacheSize) * 100
    }
  }

  /**
   * 清空所有缓存
   */
  clearCache() {
    this.cache.forEach((data) => {
      this.disposeModel(data.model)
    })
    this.cache.clear()
    this.currentCacheSize = 0
    console.log('[ModelCache] 缓存已清空')
  }

  /**
   * 销毁管理器
   */
  dispose() {
    this.clearCache()
    this.loadingPromises.clear()
    if (this.loaders.draco) {
      this.loaders.draco.dispose()
    }
  }
}

// 创建全局单例
const modelCache = new ModelCacheManager()

export default modelCache


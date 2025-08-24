import { createRouter, createWebHistory } from 'vue-router'
import Layout from '@/components/Layout.vue'
import Dashboard from '@/views/Dashboard.vue'

const routes = [
  {
    path: '/',
    component: Layout,
    children: [
      {
        path: '',
        name: 'Dashboard',
        component: Dashboard
      },
      {
        path: '/qa',
        name: 'IntelligentQA',
        component: () => import('@/views/IntelligentQA.vue')
      },
      {
        path: '/monitor',
        name: 'VideoMonitor',
        component: () => import('@/views/VideoMonitor.vue')
      },
      {
        path: '/status',
        name: 'DeviceStatus',
        component: () => import('@/views/DeviceStatus.vue')
      },
      {
        path: '/audio',
        name: 'AudioMonitor',
        component: () => import('@/views/AudioMonitor.vue')
      },
      {
        path: '/baosteel',
        name: 'BaosteelProject',
        component: () => import('@/views/BaosteelProject.vue')
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router

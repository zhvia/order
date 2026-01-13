import axios from 'axios'
import { ElMessage } from 'element-plus'
import router from '@/router'

const service = axios.create({
  baseURL: 'http://127.0.0.1:8000/api',
  timeout: 10000
})

/**
 * 请求拦截：自动带 token
 */
service.interceptors.request.use(config => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

/**
 * 响应拦截：处理 401 + 刷新 token + 重放请求
 */
let isRefreshing = false
let pendingQueue = []

service.interceptors.response.use(
  response => response,
  async error => {
    const { config, response } = error

    if (response && response.status === 401 && !config._retry) {
      config._retry = true

      if (isRefreshing) {
        // 正在刷新，排队
        return new Promise(resolve => {
          pendingQueue.push(token => {
            config.headers.Authorization = `Bearer ${token}`
            resolve(service(config))
          })
        })
      }

      isRefreshing = true

      try {
        const refresh = localStorage.getItem('refresh')
        if (!refresh) throw new Error('no refresh')

        const res = await axios.post(
          'http://127.0.0.1:8000/api/token/refresh/',
          { refresh }
        )

        const newAccess = res.data.access
        localStorage.setItem('token', newAccess)

        pendingQueue.forEach(cb => cb(newAccess))
        pendingQueue = []

        config.headers.Authorization = `Bearer ${newAccess}`
        return service(config)
      } catch (e) {
        localStorage.clear()
        ElMessage.error('登录已过期，请重新登录')
        router.push('/login')
        return Promise.reject(e)
      } finally {
        isRefreshing = false
      }
    }

    return Promise.reject(error)
  }
)

export default service

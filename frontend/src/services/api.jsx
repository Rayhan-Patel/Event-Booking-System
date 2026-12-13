
import axios from 'axios'

const BASE_URL = 'http://127.0.0.1:8000/api/'
const SERVER_URL = 'http://127.0.0.1:8000'

// Convert Django media paths into full URLs
export const getImageUrl = (image) => {
  if (!image) return ''

  return image.startsWith('http')
    ? image
    : `${SERVER_URL}${image}`
}

const API = axios.create({
  baseURL: BASE_URL,
})

// Attach access token to every request
API.interceptors.request.use(
  (config) => {
    const accessToken = localStorage.getItem('access')

    if (accessToken) {
      config.headers.Authorization = `Bearer ${accessToken}`
    }

    return config
  },
  (error) => Promise.reject(error)
)

// Refresh token queue
let isRefreshing = false
let failedQueue = []

const processQueue = (error, tokens = null) => {
  failedQueue.forEach((promise) => {
    if (error) {
      promise.reject(error)
    } else {
      promise.resolve(tokens)
    }
  })

  failedQueue = []
}

// Response interceptor
API.interceptors.response.use(
  (response) => response,

  async (error) => {
    const originalRequest = error.config

    if (
      error.response?.status !== 401 ||
      !originalRequest ||
      originalRequest._retry ||
      originalRequest.url?.includes('auth/login') ||
      originalRequest.url?.includes('auth/register') ||
      originalRequest.url?.includes('auth/refresh')
    ) {
      return Promise.reject(error)
    }

    originalRequest._retry = true

    if (isRefreshing) {
      return new Promise((resolve, reject) => {
        failedQueue.push({ resolve, reject })
      })
        .then((tokens) => {
          originalRequest.headers.Authorization =
            `Bearer ${tokens.access}`

          return API(originalRequest)
        })
        .catch((err) => Promise.reject(err))
    }

    isRefreshing = true

    try {
      const refreshToken = localStorage.getItem('refresh')

      if (!refreshToken) {
        throw new Error('Refresh token not found.')
      }

      const response = await axios.post(
        `${BASE_URL}auth/refresh`,
        { refresh: refreshToken }
      )

      const result = response.data.data ?? response.data

      const newAccessToken = result.access
      const newRefreshToken = result.refresh

      if (!newAccessToken || !newRefreshToken) {
        throw new Error('New access or refresh token not received.')
      }

      localStorage.setItem('access', newAccessToken)
      localStorage.setItem('refresh', newRefreshToken)

      const tokens = {
        access: newAccessToken,
        refresh: newRefreshToken,
      }

      processQueue(null, tokens)

      originalRequest.headers.Authorization =
        `Bearer ${newAccessToken}`

      return API(originalRequest)

    } catch (refreshError) {
      processQueue(refreshError, null)

      localStorage.removeItem('access')
      localStorage.removeItem('refresh')
      localStorage.removeItem('user')

      window.location.href = '/login'

      return Promise.reject(refreshError)

    } finally {
      isRefreshing = false
    }
  }
)

export default API

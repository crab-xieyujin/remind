import { create } from 'zustand'
import { persist } from 'zustand/middleware'

interface User {
  id: string
  username: string
  email: string
  full_name?: string
  is_active: boolean
  is_superuser: boolean
}

interface AuthState {
  user: User | null
  token: string | null
  isAuthenticated: boolean
  isLoading: boolean
  login: (email: string, password: string) => Promise<void>
  logout: () => void
  register: (userData: {
    username: string
    email: string
    password: string
    full_name?: string
  }) => Promise<void>
  refreshToken: () => Promise<void>
  checkAuth: () => Promise<void>
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set, get) => ({
      user: null,
      token: null,
      isAuthenticated: false,
      isLoading: false,

      login: async (email: string, password: string) => {
        set({ isLoading: true })
        try {
          const formData = new FormData()
          formData.append('username', email)
          formData.append('password', password)

          const response = await fetch('/api/v1/auth/token', {
            method: 'POST',
            body: formData,
          })

          if (!response.ok) {
            throw new Error('登录失败')
          }

          const data = await response.json()
          
          // 获取用户信息
          const userResponse = await fetch('/api/v1/auth/me', {
            headers: {
              Authorization: `Bearer ${data.access_token}`,
            },
          })

          if (!userResponse.ok) {
            throw new Error('获取用户信息失败')
          }

          const userData = await userResponse.json()

          set({
            user: userData,
            token: data.access_token,
            isAuthenticated: true,
            isLoading: false,
          })

          // 保存令牌到本地存储
          localStorage.setItem('access_token', data.access_token)
          if (data.refresh_token) {
            localStorage.setItem('refresh_token', data.refresh_token)
          }
        } catch (error) {
          set({ isLoading: false })
          throw error
        }
      },

      logout: () => {
        set({
          user: null,
          token: null,
          isAuthenticated: false,
        })
        
        // 清除本地存储
        localStorage.removeItem('access_token')
        localStorage.removeItem('refresh_token')
      },

      register: async (userData) => {
        set({ isLoading: true })
        try {
          const response = await fetch('/api/v1/auth/register', {
            method: 'POST',
            headers: {
              'Content-Type': 'application/json',
            },
            body: JSON.stringify(userData),
          })

          if (!response.ok) {
            throw new Error('注册失败')
          }

          // 注册成功后自动登录
          await get().login(userData.email, userData.password)
        } catch (error) {
          set({ isLoading: false })
          throw error
        }
      },

      refreshToken: async () => {
        const refreshToken = localStorage.getItem('refresh_token')
        if (!refreshToken) {
          get().logout()
          return
        }

        try {
          const response = await fetch('/api/v1/auth/refresh', {
            method: 'POST',
            headers: {
              'Content-Type': 'application/json',
            },
            body: JSON.stringify({ refresh_token: refreshToken }),
          })

          if (!response.ok) {
            throw new Error('刷新令牌失败')
          }

          const data = await response.json()
          
          set({
            token: data.access_token,
          })

          localStorage.setItem('access_token', data.access_token)
        } catch (error) {
          get().logout()
          throw error
        }
      },

      checkAuth: async () => {
        const token = localStorage.getItem('access_token')
        if (!token) {
          return
        }

        set({ isLoading: true })
        try {
          const response = await fetch('/api/v1/auth/me', {
            headers: {
              Authorization: `Bearer ${token}`,
            },
          })

          if (!response.ok) {
            throw new Error('验证失败')
          }

          const userData = await response.json()
          
          set({
            user: userData,
            token,
            isAuthenticated: true,
            isLoading: false,
          })
        } catch (error) {
          // 尝试刷新令牌
          try {
            await get().refreshToken()
            // 刷新成功后重新检查
            await get().checkAuth()
          } catch (refreshError) {
            get().logout()
          }
        }
      },
    }),
    {
      name: 'auth-storage',
      partialize: (state) => ({
        user: state.user,
        token: state.token,
        isAuthenticated: state.isAuthenticated,
      }),
    }
  )
)
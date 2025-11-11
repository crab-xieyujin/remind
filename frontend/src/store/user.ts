import { create } from 'zustand'
import { persist } from 'zustand/middleware'

interface User {
  id: string
  username: string
  email: string
  full_name?: string
  avatar_url?: string
  is_active: boolean
  created_at: string
  updated_at: string
}

interface UserPreferences {
  theme: 'light' | 'dark' | 'system'
  language: string
  timezone: string
  notifications: {
    email: boolean
    push: boolean
    reminder: boolean
  }
  ui: {
    sidebar_collapsed: boolean
    items_per_page: number
  }
}

interface UserState {
  user: User | null
  preferences: UserPreferences
  isLoading: boolean
  error: string | null
  
  // Actions
  fetchUser: () => Promise<void>
  updateProfile: (profile: Partial<User>) => Promise<void>
  updatePreferences: (preferences: Partial<UserPreferences>) => Promise<void>
  changePassword: (oldPassword: string, newPassword: string) => Promise<void>
  uploadAvatar: (file: File) => Promise<string>
  deleteAccount: (password: string) => Promise<void>
  clearError: () => void
}

const defaultPreferences: UserPreferences = {
  theme: 'system',
  language: 'zh-CN',
  timezone: 'Asia/Shanghai',
  notifications: {
    email: true,
    push: true,
    reminder: true,
  },
  ui: {
    sidebar_collapsed: false,
    items_per_page: 20,
  },
}

export const useUserStore = create<UserState>()(
  persist(
    (set, get) => ({
      user: null,
      preferences: defaultPreferences,
      isLoading: false,
      error: null,

      fetchUser: async () => {
        set({ isLoading: true, error: null })
        try {
          const response = await fetch('/api/v1/users/me')
          
          if (!response.ok) {
            throw new Error('获取用户信息失败')
          }

          const data = await response.json()
          set({ user: data, isLoading: false })
        } catch (error) {
          set({ 
            error: error instanceof Error ? error.message : '未知错误', 
            isLoading: false 
          })
        }
      },

      updateProfile: async (profile) => {
        set({ isLoading: true, error: null })
        try {
          const response = await fetch('/api/v1/users/me', {
            method: 'PUT',
            headers: {
              'Content-Type': 'application/json',
            },
            body: JSON.stringify(profile),
          })
          
          if (!response.ok) {
            throw new Error('更新用户信息失败')
          }

          const data = await response.json()
          set(state => ({ 
            user: { ...state.user, ...data }, 
            isLoading: false 
          }))
          
          return data
        } catch (error) {
          set({ 
            error: error instanceof Error ? error.message : '未知错误', 
            isLoading: false 
          })
          throw error
        }
      },

      updatePreferences: async (preferences) => {
        set({ isLoading: true, error: null })
        try {
          const newPreferences = { ...get().preferences, ...preferences }
          
          const response = await fetch('/api/v1/users/preferences', {
            method: 'PUT',
            headers: {
              'Content-Type': 'application/json',
            },
            body: JSON.stringify(newPreferences),
          })
          
          if (!response.ok) {
            throw new Error('更新用户偏好设置失败')
          }

          set({ 
            preferences: newPreferences, 
            isLoading: false 
          })
        } catch (error) {
          set({ 
            error: error instanceof Error ? error.message : '未知错误', 
            isLoading: false 
          })
          throw error
        }
      },

      changePassword: async (oldPassword, newPassword) => {
        set({ isLoading: true, error: null })
        try {
          const response = await fetch('/api/v1/users/change-password', {
            method: 'POST',
            headers: {
              'Content-Type': 'application/json',
            },
            body: JSON.stringify({
              old_password: oldPassword,
              new_password: newPassword,
            }),
          })
          
          if (!response.ok) {
            throw new Error('修改密码失败')
          }

          set({ isLoading: false })
        } catch (error) {
          set({ 
            error: error instanceof Error ? error.message : '未知错误', 
            isLoading: false 
          })
          throw error
        }
      },

      uploadAvatar: async (file) => {
        set({ isLoading: true, error: null })
        try {
          const formData = new FormData()
          formData.append('file', file)

          const response = await fetch('/api/v1/users/avatar', {
            method: 'POST',
            body: formData,
          })
          
          if (!response.ok) {
            throw new Error('上传头像失败')
          }

          const data = await response.json()
          set(state => ({ 
            user: state.user ? { ...state.user, avatar_url: data.avatar_url } : null, 
            isLoading: false 
          }))
          
          return data.avatar_url
        } catch (error) {
          set({ 
            error: error instanceof Error ? error.message : '未知错误', 
            isLoading: false 
          })
          throw error
        }
      },

      deleteAccount: async (password) => {
        set({ isLoading: true, error: null })
        try {
          const response = await fetch('/api/v1/users/me', {
            method: 'DELETE',
            headers: {
              'Content-Type': 'application/json',
            },
            body: JSON.stringify({ password }),
          })
          
          if (!response.ok) {
            throw new Error('删除账户失败')
          }

          set({ user: null, isLoading: false })
        } catch (error) {
          set({ 
            error: error instanceof Error ? error.message : '未知错误', 
            isLoading: false 
          })
          throw error
        }
      },

      clearError: () => set({ error: null }),
    }),
    {
      name: 'user-storage',
      partialize: (state) => ({ preferences: state.preferences }),
    }
  )
)
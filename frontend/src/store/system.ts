import { create } from 'zustand'

interface SystemStats {
  total_users: number
  total_knowledge_items: number
  total_reminders: number
  total_collectors: number
  knowledge_growth: Array<{ date: string; count: number }>
  reminder_completion_rate: number
  collector_runs_today: number
}

interface SystemInfo {
  version: string
  environment: string
  database_status: string
  storage_usage: {
    total: number
    used: number
    available: number
  }
  uptime: number
}

interface SystemHealth {
  status: 'healthy' | 'warning' | 'error'
  services: Array<{
    name: string
    status: 'healthy' | 'warning' | 'error'
    message?: string
  }>
  last_checked: string
}

interface SystemState {
  stats: SystemStats | null
  info: SystemInfo | null
  health: SystemHealth | null
  isLoading: boolean
  error: string | null
  
  // Actions
  fetchStats: () => Promise<void>
  fetchInfo: () => Promise<void>
  fetchHealth: () => Promise<void>
  clearError: () => void
}

export const useSystemStore = create<SystemState>((set) => ({
  stats: null,
  info: null,
  health: null,
  isLoading: false,
  error: null,

  fetchStats: async () => {
    set({ isLoading: true, error: null })
    try {
      const response = await fetch('/api/v1/system/stats')
      
      if (!response.ok) {
        throw new Error('获取系统统计信息失败')
      }

      const data = await response.json()
      set({ stats: data, isLoading: false })
    } catch (error) {
      set({ 
        error: error instanceof Error ? error.message : '未知错误', 
        isLoading: false 
      })
    }
  },

  fetchInfo: async () => {
    set({ isLoading: true, error: null })
    try {
      const response = await fetch('/api/v1/system/info')
      
      if (!response.ok) {
        throw new Error('获取系统信息失败')
      }

      const data = await response.json()
      set({ info: data, isLoading: false })
    } catch (error) {
      set({ 
        error: error instanceof Error ? error.message : '未知错误', 
        isLoading: false 
      })
    }
  },

  fetchHealth: async () => {
    set({ isLoading: true, error: null })
    try {
      const response = await fetch('/api/v1/system/health')
      
      if (!response.ok) {
        throw new Error('获取系统健康状态失败')
      }

      const data = await response.json()
      set({ health: data, isLoading: false })
    } catch (error) {
      set({ 
        error: error instanceof Error ? error.message : '未知错误', 
        isLoading: false 
      })
    }
  },

  clearError: () => set({ error: null }),
}))
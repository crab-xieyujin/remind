import { create } from 'zustand'

interface Reminder {
  id: string
  title: string
  description?: string
  reminder_time: string
  reminder_type: 'one_time' | 'daily' | 'weekly' | 'monthly'
  recurring_pattern?: string
  priority: number
  status: 'pending' | 'completed' | 'cancelled'
  created_at: string
  updated_at: string
  user_id: string
}

interface ReminderState {
  items: Reminder[]
  currentItem: Reminder | null
  upcomingItems: Reminder[]
  isLoading: boolean
  error: string | null
  
  // Actions
  fetchItems: (params?: { skip?: number; limit?: number }) => Promise<void>
  fetchUpcomingItems: (hours?: number) => Promise<void>
  fetchItem: (id: string) => Promise<void>
  createItem: (item: Omit<Reminder, 'id' | 'created_at' | 'updated_at' | 'user_id'>) => Promise<void>
  updateItem: (id: string, item: Partial<Reminder>) => Promise<void>
  deleteItem: (id: string) => Promise<void>
  completeItem: (id: string) => Promise<void>
  clearCurrentItem: () => void
  clearError: () => void
}

export const useReminderStore = create<ReminderState>((set, get) => ({
  items: [],
  currentItem: null,
  upcomingItems: [],
  isLoading: false,
  error: null,

  fetchItems: async (params = {}) => {
    set({ isLoading: true, error: null })
    try {
      const queryParams = new URLSearchParams()
      if (params.skip) queryParams.append('skip', params.skip.toString())
      if (params.limit) queryParams.append('limit', params.limit.toString())

      const response = await fetch(`/api/v1/reminders/?${queryParams}`)
      
      if (!response.ok) {
        throw new Error('获取提醒列表失败')
      }

      const data = await response.json()
      set({ items: data, isLoading: false })
    } catch (error) {
      set({ 
        error: error instanceof Error ? error.message : '未知错误', 
        isLoading: false 
      })
    }
  },

  fetchUpcomingItems: async (hours = 24) => {
    set({ isLoading: true, error: null })
    try {
      const response = await fetch(`/api/v1/reminders/upcoming?hours=${hours}`)
      
      if (!response.ok) {
        throw new Error('获取即将到来的提醒失败')
      }

      const data = await response.json()
      set({ upcomingItems: data, isLoading: false })
    } catch (error) {
      set({ 
        error: error instanceof Error ? error.message : '未知错误', 
        isLoading: false 
      })
    }
  },

  fetchItem: async (id: string) => {
    set({ isLoading: true, error: null })
    try {
      const response = await fetch(`/api/v1/reminders/${id}`)
      
      if (!response.ok) {
        throw new Error('获取提醒详情失败')
      }

      const data = await response.json()
      set({ currentItem: data, isLoading: false })
    } catch (error) {
      set({ 
        error: error instanceof Error ? error.message : '未知错误', 
        isLoading: false 
      })
    }
  },

  createItem: async (item) => {
    set({ isLoading: true, error: null })
    try {
      const response = await fetch('/api/v1/reminders/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(item),
      })
      
      if (!response.ok) {
        throw new Error('创建提醒失败')
      }

      const data = await response.json()
      set(state => ({ 
        items: [data, ...state.items], 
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

  updateItem: async (id, item) => {
    set({ isLoading: true, error: null })
    try {
      const response = await fetch(`/api/v1/reminders/${id}`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(item),
      })
      
      if (!response.ok) {
        throw new Error('更新提醒失败')
      }

      const data = await response.json()
      set(state => ({
        items: state.items.map(i => i.id === id ? data : i),
        currentItem: state.currentItem?.id === id ? data : state.currentItem,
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

  deleteItem: async (id: string) => {
    set({ isLoading: true, error: null })
    try {
      const response = await fetch(`/api/v1/reminders/${id}`, {
        method: 'DELETE',
      })
      
      if (!response.ok) {
        throw new Error('删除提醒失败')
      }

      set(state => ({
        items: state.items.filter(i => i.id !== id),
        currentItem: state.currentItem?.id === id ? null : state.currentItem,
        isLoading: false
      }))
    } catch (error) {
      set({ 
        error: error instanceof Error ? error.message : '未知错误', 
        isLoading: false 
      })
      throw error
    }
  },

  completeItem: async (id: string) => {
    set({ isLoading: true, error: null })
    try {
      const response = await fetch(`/api/v1/reminders/${id}/complete`, {
        method: 'POST',
      })
      
      if (!response.ok) {
        throw new Error('标记提醒为已完成失败')
      }

      const data = await response.json()
      set(state => ({
        items: state.items.map(i => i.id === id ? data : i),
        currentItem: state.currentItem?.id === id ? data : state.currentItem,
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

  clearCurrentItem: () => set({ currentItem: null }),
  clearError: () => set({ error: null }),
}))
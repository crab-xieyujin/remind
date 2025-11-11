import { create } from 'zustand'

interface Collector {
  id: string
  name: string
  description?: string
  collector_type: string
  config: Record<string, any>
  schedule?: string
  status: 'active' | 'inactive' | 'error'
  created_at: string
  updated_at: string
  user_id: string
}

interface CollectorRun {
  id: string
  collector_id: string
  status: 'pending' | 'running' | 'completed' | 'failed'
  started_at: string
  completed_at?: string
  items_collected: number
  error_message?: string
}

interface CollectorState {
  items: Collector[]
  currentItem: Collector | null
  runs: CollectorRun[]
  collectorTypes: Record<string, any>[]
  isLoading: boolean
  error: string | null
  
  // Actions
  fetchItems: (params?: { skip?: number; limit?: number }) => Promise<void>
  fetchItem: (id: string) => Promise<void>
  fetchRuns: (id: string) => Promise<void>
  fetchCollectorTypes: () => Promise<void>
  fetchCollectorConfig: (type: string) => Promise<Record<string, any>>
  createItem: (item: Omit<Collector, 'id' | 'created_at' | 'updated_at' | 'user_id'>) => Promise<void>
  updateItem: (id: string, item: Partial<Collector>) => Promise<void>
  deleteItem: (id: string) => Promise<void>
  runCollector: (id: string, config?: Record<string, any>) => Promise<void>
  clearCurrentItem: () => void
  clearError: () => void
}

export const useCollectorStore = create<CollectorState>((set, get) => ({
  items: [],
  currentItem: null,
  runs: [],
  collectorTypes: [],
  isLoading: false,
  error: null,

  fetchItems: async (params = {}) => {
    set({ isLoading: true, error: null })
    try {
      const queryParams = new URLSearchParams()
      if (params.skip) queryParams.append('skip', params.skip.toString())
      if (params.limit) queryParams.append('limit', params.limit.toString())

      const response = await fetch(`/api/v1/collectors/?${queryParams}`)
      
      if (!response.ok) {
        throw new Error('获取采集器列表失败')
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

  fetchItem: async (id: string) => {
    set({ isLoading: true, error: null })
    try {
      const response = await fetch(`/api/v1/collectors/${id}`)
      
      if (!response.ok) {
        throw new Error('获取采集器详情失败')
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

  fetchRuns: async (id: string) => {
    set({ isLoading: true, error: null })
    try {
      const response = await fetch(`/api/v1/collectors/${id}/runs`)
      
      if (!response.ok) {
        throw new Error('获取采集器运行记录失败')
      }

      const data = await response.json()
      set({ runs: data, isLoading: false })
    } catch (error) {
      set({ 
        error: error instanceof Error ? error.message : '未知错误', 
        isLoading: false 
      })
    }
  },

  fetchCollectorTypes: async () => {
    set({ isLoading: true, error: null })
    try {
      const response = await fetch('/api/v1/collectors/types')
      
      if (!response.ok) {
        throw new Error('获取采集器类型失败')
      }

      const data = await response.json()
      set({ collectorTypes: data, isLoading: false })
    } catch (error) {
      set({ 
        error: error instanceof Error ? error.message : '未知错误', 
        isLoading: false 
      })
    }
  },

  fetchCollectorConfig: async (type: string) => {
    set({ isLoading: true, error: null })
    try {
      const response = await fetch(`/api/v1/collectors/types/${type}/config`)
      
      if (!response.ok) {
        throw new Error('获取采集器配置模板失败')
      }

      const data = await response.json()
      set({ isLoading: false })
      return data
    } catch (error) {
      set({ 
        error: error instanceof Error ? error.message : '未知错误', 
        isLoading: false 
      })
      throw error
    }
  },

  createItem: async (item) => {
    set({ isLoading: true, error: null })
    try {
      const response = await fetch('/api/v1/collectors/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(item),
      })
      
      if (!response.ok) {
        throw new Error('创建采集器失败')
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
      const response = await fetch(`/api/v1/collectors/${id}`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(item),
      })
      
      if (!response.ok) {
        throw new Error('更新采集器失败')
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
      const response = await fetch(`/api/v1/collectors/${id}`, {
        method: 'DELETE',
      })
      
      if (!response.ok) {
        throw new Error('删除采集器失败')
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

  runCollector: async (id: string, config = {}) => {
    set({ isLoading: true, error: null })
    try {
      const response = await fetch(`/api/v1/collectors/${id}/run`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ run_config: config }),
      })
      
      if (!response.ok) {
        throw new Error('运行采集器失败')
      }

      const data = await response.json()
      set(state => ({
        runs: [data, ...state.runs],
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
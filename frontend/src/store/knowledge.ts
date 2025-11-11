import { create } from 'zustand'

interface KnowledgeItem {
  id: string
  title: string
  content: string
  summary?: string
  tags: string[]
  source?: string
  source_type?: string
  created_at: string
  updated_at: string
  user_id: string
}

interface KnowledgeState {
  items: KnowledgeItem[]
  currentItem: KnowledgeItem | null
  isLoading: boolean
  error: string | null
  
  // Actions
  fetchItems: (params?: { skip?: number; limit?: number; tags?: string[] }) => Promise<void>
  fetchItem: (id: string) => Promise<void>
  createItem: (item: Omit<KnowledgeItem, 'id' | 'created_at' | 'updated_at' | 'user_id'>) => Promise<void>
  updateItem: (id: string, item: Partial<KnowledgeItem>) => Promise<void>
  deleteItem: (id: string) => Promise<void>
  searchItems: (query: string, tags?: string[]) => Promise<KnowledgeItem[]>
  uploadDocument: (file: File) => Promise<KnowledgeItem>
  clearCurrentItem: () => void
  clearError: () => void
}

export const useKnowledgeStore = create<KnowledgeState>((set, get) => ({
  items: [],
  currentItem: null,
  isLoading: false,
  error: null,

  fetchItems: async (params = {}) => {
    set({ isLoading: true, error: null })
    try {
      const queryParams = new URLSearchParams()
      if (params.skip) queryParams.append('skip', params.skip.toString())
      if (params.limit) queryParams.append('limit', params.limit.toString())
      if (params.tags && params.tags.length > 0) {
        params.tags.forEach(tag => queryParams.append('tags', tag))
      }

      const response = await fetch(`/api/v1/knowledge/?${queryParams}`)
      
      if (!response.ok) {
        throw new Error('获取知识列表失败')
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
      const response = await fetch(`/api/v1/knowledge/${id}`)
      
      if (!response.ok) {
        throw new Error('获取知识详情失败')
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
      const response = await fetch('/api/v1/knowledge/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(item),
      })
      
      if (!response.ok) {
        throw new Error('创建知识条目失败')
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
      const response = await fetch(`/api/v1/knowledge/${id}`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(item),
      })
      
      if (!response.ok) {
        throw new Error('更新知识条目失败')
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
      const response = await fetch(`/api/v1/knowledge/${id}`, {
        method: 'DELETE',
      })
      
      if (!response.ok) {
        throw new Error('删除知识条目失败')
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

  searchItems: async (query, tags) => {
    set({ isLoading: true, error: null })
    try {
      const response = await fetch('/api/v1/knowledge/search', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ query, tags }),
      })
      
      if (!response.ok) {
        throw new Error('搜索知识失败')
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

  uploadDocument: async (file) => {
    set({ isLoading: true, error: null })
    try {
      const formData = new FormData()
      formData.append('file', file)

      const response = await fetch('/api/v1/knowledge/upload', {
        method: 'POST',
        body: formData,
      })
      
      if (!response.ok) {
        throw new Error('上传文档失败')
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

  clearCurrentItem: () => set({ currentItem: null }),
  clearError: () => set({ error: null }),
}))
import { create } from 'zustand'

interface SearchQuery {
  query: string
  filters: Record<string, any>
  limit?: number
  offset?: number
}

interface SearchResult {
  id: string
  title: string
  content: string
  type: 'knowledge' | 'reminder' | 'document'
  score: number
  highlights: Array<string>
  metadata: Record<string, any>
}

interface SearchHistory {
  id: string
  query: string
  timestamp: string
  result_count: number
}

interface SearchState {
  query: string
  results: SearchResult[]
  history: SearchHistory[]
  isLoading: boolean
  error: string | null
  hasMore: boolean
  total: number
  
  // Actions
  search: (params: SearchQuery) => Promise<void>
  loadMore: () => Promise<void>
  clearResults: () => void
  fetchHistory: () => Promise<void>
  clearHistory: () => Promise<void>
  setQuery: (query: string) => void
  clearError: () => void
}

export const useSearchStore = create<SearchState>((set, get) => ({
  query: '',
  results: [],
  history: [],
  isLoading: false,
  error: null,
  hasMore: false,
  total: 0,

  search: async (params) => {
    set({ isLoading: true, error: null, query: params.query })
    try {
      const queryParams = new URLSearchParams()
      queryParams.append('q', params.query)
      
      if (params.filters && Object.keys(params.filters).length > 0) {
        queryParams.append('filters', JSON.stringify(params.filters))
      }
      
      if (params.limit) {
        queryParams.append('limit', params.limit.toString())
      }
      
      if (params.offset) {
        queryParams.append('offset', params.offset.toString())
      }

      const response = await fetch(`/api/v1/search/?${queryParams}`)
      
      if (!response.ok) {
        throw new Error('搜索失败')
      }

      const data = await response.json()
      const hasMore = data.results.length < data.total
      
      set({ 
        results: data.results, 
        total: data.total,
        hasMore,
        isLoading: false 
      })
    } catch (error) {
      set({ 
        error: error instanceof Error ? error.message : '未知错误', 
        isLoading: false 
      })
    }
  },

  loadMore: async () => {
    const { query, results, hasMore } = get()
    
    if (!hasMore) return
    
    set({ isLoading: true, error: null })
    try {
      const offset = results.length
      const queryParams = new URLSearchParams()
      queryParams.append('q', query)
      queryParams.append('offset', offset.toString())

      const response = await fetch(`/api/v1/search/?${queryParams}`)
      
      if (!response.ok) {
        throw new Error('加载更多结果失败')
      }

      const data = await response.json()
      const hasMore = offset + data.results.length < data.total
      
      set(state => ({ 
        results: [...state.results, ...data.results], 
        hasMore,
        isLoading: false 
      }))
    } catch (error) {
      set({ 
        error: error instanceof Error ? error.message : '未知错误', 
        isLoading: false 
      })
    }
  },

  clearResults: () => set({ results: [], total: 0, hasMore: false }),

  fetchHistory: async () => {
    set({ isLoading: true, error: null })
    try {
      const response = await fetch('/api/v1/search/history')
      
      if (!response.ok) {
        throw new Error('获取搜索历史失败')
      }

      const data = await response.json()
      set({ history: data, isLoading: false })
    } catch (error) {
      set({ 
        error: error instanceof Error ? error.message : '未知错误', 
        isLoading: false 
      })
    }
  },

  clearHistory: async () => {
    set({ isLoading: true, error: null })
    try {
      const response = await fetch('/api/v1/search/history', {
        method: 'DELETE',
      })
      
      if (!response.ok) {
        throw new Error('清除搜索历史失败')
      }

      set({ history: [], isLoading: false })
    } catch (error) {
      set({ 
        error: error instanceof Error ? error.message : '未知错误', 
        isLoading: false 
      })
    }
  },

  setQuery: (query) => set({ query }),
  clearError: () => set({ error: null }),
}))
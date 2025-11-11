import { create } from 'zustand'
import { persist } from 'zustand/middleware'

interface DashboardWidget {
  id: string
  type: string
  title: string
  position: { x: number; y: number; w: number; h: number }
  config: Record<string, any>
  visible: boolean
}

interface DashboardLayout {
  id: string
  name: string
  widgets: DashboardWidget[]
  columns: number
  row_height: number
  margin: [number, number]
  container_padding: [number, number]
  is_default: boolean
}

interface DashboardState {
  layouts: DashboardLayout[]
  currentLayout: DashboardLayout | null
  isLoading: boolean
  error: string | null
  
  // Actions
  fetchLayouts: () => Promise<void>
  fetchLayout: (id: string) => Promise<void>
  createLayout: (layout: Omit<DashboardLayout, 'id'>) => Promise<void>
  updateLayout: (id: string, layout: Partial<DashboardLayout>) => Promise<void>
  deleteLayout: (id: string) => Promise<void>
  addWidget: (layoutId: string, widget: Omit<DashboardWidget, 'id'>) => Promise<void>
  updateWidget: (layoutId: string, widgetId: string, widget: Partial<DashboardWidget>) => Promise<void>
  removeWidget: (layoutId: string, widgetId: string) => Promise<void>
  setCurrentLayout: (layout: DashboardLayout | null) => void
  clearError: () => void
}

export const useDashboardStore = create<DashboardState>()(
  persist(
    (set, get) => ({
      layouts: [],
      currentLayout: null,
      isLoading: false,
      error: null,

      fetchLayouts: async () => {
        set({ isLoading: true, error: null })
        try {
          const response = await fetch('/api/v1/dashboards/')
          
          if (!response.ok) {
            throw new Error('获取仪表板布局列表失败')
          }

          const data = await response.json()
          set({ layouts: data, isLoading: false })
        } catch (error) {
          set({ 
            error: error instanceof Error ? error.message : '未知错误', 
            isLoading: false 
          })
        }
      },

      fetchLayout: async (id) => {
        set({ isLoading: true, error: null })
        try {
          const response = await fetch(`/api/v1/dashboards/${id}`)
          
          if (!response.ok) {
            throw new Error('获取仪表板布局详情失败')
          }

          const data = await response.json()
          set({ currentLayout: data, isLoading: false })
        } catch (error) {
          set({ 
            error: error instanceof Error ? error.message : '未知错误', 
            isLoading: false 
          })
        }
      },

      createLayout: async (layout) => {
        set({ isLoading: true, error: null })
        try {
          const response = await fetch('/api/v1/dashboards/', {
            method: 'POST',
            headers: {
              'Content-Type': 'application/json',
            },
            body: JSON.stringify(layout),
          })
          
          if (!response.ok) {
            throw new Error('创建仪表板布局失败')
          }

          const data = await response.json()
          set(state => ({ 
            layouts: [...state.layouts, data], 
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

      updateLayout: async (id, layout) => {
        set({ isLoading: true, error: null })
        try {
          const response = await fetch(`/api/v1/dashboards/${id}`, {
            method: 'PUT',
            headers: {
              'Content-Type': 'application/json',
            },
            body: JSON.stringify(layout),
          })
          
          if (!response.ok) {
            throw new Error('更新仪表板布局失败')
          }

          const data = await response.json()
          set(state => ({
            layouts: state.layouts.map(l => l.id === id ? data : l),
            currentLayout: state.currentLayout?.id === id ? data : state.currentLayout,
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

      deleteLayout: async (id) => {
        set({ isLoading: true, error: null })
        try {
          const response = await fetch(`/api/v1/dashboards/${id}`, {
            method: 'DELETE',
          })
          
          if (!response.ok) {
            throw new Error('删除仪表板布局失败')
          }

          set(state => ({
            layouts: state.layouts.filter(l => l.id !== id),
            currentLayout: state.currentLayout?.id === id ? null : state.currentLayout,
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

      addWidget: async (layoutId, widget) => {
        set({ isLoading: true, error: null })
        try {
          const response = await fetch(`/api/v1/dashboards/${layoutId}/widgets`, {
            method: 'POST',
            headers: {
              'Content-Type': 'application/json',
            },
            body: JSON.stringify(widget),
          })
          
          if (!response.ok) {
            throw new Error('添加组件失败')
          }

          const data = await response.json()
          set(state => {
            if (state.currentLayout?.id === layoutId) {
              return {
                currentLayout: {
                  ...state.currentLayout,
                  widgets: [...state.currentLayout.widgets, data]
                },
                isLoading: false
              }
            }
            return { isLoading: false }
          })
          
          return data
        } catch (error) {
          set({ 
            error: error instanceof Error ? error.message : '未知错误', 
            isLoading: false 
          })
          throw error
        }
      },

      updateWidget: async (layoutId, widgetId, widget) => {
        set({ isLoading: true, error: null })
        try {
          const response = await fetch(`/api/v1/dashboards/${layoutId}/widgets/${widgetId}`, {
            method: 'PUT',
            headers: {
              'Content-Type': 'application/json',
            },
            body: JSON.stringify(widget),
          })
          
          if (!response.ok) {
            throw new Error('更新组件失败')
          }

          const data = await response.json()
          set(state => {
            if (state.currentLayout?.id === layoutId) {
              return {
                currentLayout: {
                  ...state.currentLayout,
                  widgets: state.currentLayout.widgets.map(w => 
                    w.id === widgetId ? data : w
                  )
                },
                isLoading: false
              }
            }
            return { isLoading: false }
          })
          
          return data
        } catch (error) {
          set({ 
            error: error instanceof Error ? error.message : '未知错误', 
            isLoading: false 
          })
          throw error
        }
      },

      removeWidget: async (layoutId, widgetId) => {
        set({ isLoading: true, error: null })
        try {
          const response = await fetch(`/api/v1/dashboards/${layoutId}/widgets/${widgetId}`, {
            method: 'DELETE',
          })
          
          if (!response.ok) {
            throw new Error('删除组件失败')
          }

          set(state => {
            if (state.currentLayout?.id === layoutId) {
              return {
                currentLayout: {
                  ...state.currentLayout,
                  widgets: state.currentLayout.widgets.filter(w => w.id !== widgetId)
                },
                isLoading: false
              }
            }
            return { isLoading: false }
          })
        } catch (error) {
          set({ 
            error: error instanceof Error ? error.message : '未知错误', 
            isLoading: false 
          })
          throw error
        }
      },

      setCurrentLayout: (layout) => set({ currentLayout: layout }),
      clearError: () => set({ error: null }),
    }),
    {
      name: 'dashboard-storage',
      partialize: (state) => ({ currentLayout: state.currentLayout }),
    }
  )
)
'use client';

import React, { useEffect } from 'react';
import { useRouter } from 'next/navigation';
import Layout from '@/components/layout/Layout';
import { useAuth } from '@/contexts/AuthContext';
import { 
  Home, 
  Brain, 
  Bell, 
  Database, 
  Settings, 
  FileText,
  Search,
  BarChart3
} from 'lucide-react';

// 菜单项配置
const menuItems = [
  { id: 'dashboard', label: '仪表板', icon: <Home size={18} /> },
  { id: 'knowledge', label: '知识管理', icon: <Brain size={18} /> },
  { id: 'reminders', label: '提醒系统', icon: <Bell size={18} /> },
  { id: 'data-sources', label: '数据源', icon: <Database size={18} /> },
  { id: 'analytics', label: '数据分析', icon: <BarChart3 size={18} /> },
  { id: 'settings', label: '设置', icon: <Settings size={18} /> },
];

// 示例内容组件
const DashboardContent = ({ id }: { id?: string }) => (
  <div className="space-y-6">
    <div className="bg-white p-6 rounded-lg shadow">
      <h3 className="text-lg font-medium mb-4">仪表板概览</h3>
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="bg-blue-50 p-4 rounded-lg">
          <h4 className="text-sm font-medium text-blue-800 mb-1">知识条目</h4>
          <p className="text-2xl font-bold text-blue-600">128</p>
        </div>
        <div className="bg-green-50 p-4 rounded-lg">
          <h4 className="text-sm font-medium text-green-800 mb-1">活跃提醒</h4>
          <p className="text-2xl font-bold text-green-600">24</p>
        </div>
        <div className="bg-purple-50 p-4 rounded-lg">
          <h4 className="text-sm font-medium text-purple-800 mb-1">数据源</h4>
          <p className="text-2xl font-bold text-purple-600">6</p>
        </div>
        <div className="bg-orange-50 p-4 rounded-lg">
          <h4 className="text-sm font-medium text-orange-800 mb-1">处理任务</h4>
          <p className="text-2xl font-bold text-orange-600">3</p>
        </div>
      </div>
    </div>
    
    <div className="bg-white p-6 rounded-lg shadow">
      <h3 className="text-lg font-medium mb-4">最近活动</h3>
      <div className="space-y-3">
        <div className="flex items-center space-x-3 pb-3 border-b">
          <div className="w-2 h-2 bg-blue-500 rounded-full"></div>
          <div className="flex-1">
            <p className="text-sm font-medium">新增知识条目：机器学习基础</p>
            <p className="text-xs text-gray-500">2小时前</p>
          </div>
        </div>
        <div className="flex items-center space-x-3 pb-3 border-b">
          <div className="w-2 h-2 bg-green-500 rounded-full"></div>
          <div className="flex-1">
            <p className="text-sm font-medium">创建提醒：项目评审会议</p>
            <p className="text-xs text-gray-500">5小时前</p>
          </div>
        </div>
        <div className="flex items-center space-x-3">
          <div className="w-2 h-2 bg-purple-500 rounded-full"></div>
          <div className="flex-1">
            <p className="text-sm font-medium">数据源同步：文档库</p>
            <p className="text-xs text-gray-500">昨天</p>
          </div>
        </div>
      </div>
    </div>
  </div>
);

const KnowledgeContent = ({ id }: { id?: string }) => (
  <div className="bg-white p-6 rounded-lg shadow">
    <h3 className="text-lg font-medium mb-4">知识管理</h3>
    <div className="space-y-4">
      <div className="flex items-center justify-between pb-4 border-b">
        <div className="flex items-center space-x-2">
          <button className="px-3 py-1 text-sm bg-blue-600 text-white rounded-md">全部</button>
          <button className="px-3 py-1 text-sm bg-gray-200 text-gray-700 rounded-md hover:bg-gray-300">文档</button>
          <button className="px-3 py-1 text-sm bg-gray-200 text-gray-700 rounded-md hover:bg-gray-300">笔记</button>
          <button className="px-3 py-1 text-sm bg-gray-200 text-gray-700 rounded-md hover:bg-gray-300">代码</button>
        </div>
        <button className="px-4 py-2 text-sm bg-blue-600 text-white rounded-md hover:bg-blue-700">+ 新建</button>
      </div>
      
      <div className="space-y-3">
        <div className="p-4 border rounded-lg hover:bg-gray-50">
          <h4 className="font-medium">React Hooks 使用指南</h4>
          <p className="text-sm text-gray-600 mt-1">详细介绍React Hooks的使用方法和最佳实践...</p>
          <div className="flex items-center justify-between mt-3">
            <div className="flex items-center space-x-4 text-xs text-gray-500">
              <span>文档</span>
              <span>2023-06-15</span>
            </div>
            <div className="flex items-center space-x-2">
              <button className="text-blue-600 text-sm hover:underline">编辑</button>
              <button className="text-red-600 text-sm hover:underline">删除</button>
            </div>
          </div>
        </div>
        
        <div className="p-4 border rounded-lg hover:bg-gray-50">
          <h4 className="font-medium">机器学习算法总结</h4>
          <p className="text-sm text-gray-600 mt-1">常见机器学习算法的原理和应用场景...</p>
          <div className="flex items-center justify-between mt-3">
            <div className="flex items-center space-x-4 text-xs text-gray-500">
              <span>笔记</span>
              <span>2023-06-12</span>
            </div>
            <div className="flex items-center space-x-2">
              <button className="text-blue-600 text-sm hover:underline">编辑</button>
              <button className="text-red-600 text-sm hover:underline">删除</button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
);

const RemindersContent = ({ id }: { id?: string }) => (
  <div className="bg-white p-6 rounded-lg shadow">
    <h3 className="text-lg font-medium mb-4">提醒管理</h3>
    <div className="space-y-4">
      <div className="flex items-center justify-between pb-4 border-b">
        <div className="flex items-center space-x-2">
          <button className="px-3 py-1 text-sm bg-blue-600 text-white rounded-md">全部</button>
          <button className="px-3 py-1 text-sm bg-gray-200 text-gray-700 rounded-md hover:bg-gray-300">待处理</button>
          <button className="px-3 py-1 text-sm bg-gray-200 text-gray-700 rounded-md hover:bg-gray-300">已完成</button>
        </div>
        <button className="px-4 py-2 text-sm bg-blue-600 text-white rounded-md hover:bg-blue-700">+ 新建提醒</button>
      </div>
      
      <div className="space-y-3">
        <div className="p-4 border rounded-lg hover:bg-gray-50">
          <div className="flex items-start justify-between">
            <div className="flex items-start space-x-3">
              <input type="checkbox" className="mt-1" />
              <div>
                <h4 className="font-medium">项目评审会议</h4>
                <p className="text-sm text-gray-600 mt-1">讨论项目进展和下一步计划</p>
                <div className="flex items-center space-x-4 text-xs text-gray-500 mt-2">
                  <span>明天 14:00</span>
                  <span>高优先级</span>
                </div>
              </div>
            </div>
            <div className="flex items-center space-x-2">
              <button className="text-blue-600 text-sm hover:underline">编辑</button>
              <button className="text-red-600 text-sm hover:underline">删除</button>
            </div>
          </div>
        </div>
        
        <div className="p-4 border rounded-lg hover:bg-gray-50">
          <div className="flex items-start justify-between">
            <div className="flex items-start space-x-3">
              <input type="checkbox" className="mt-1" />
              <div>
                <h4 className="font-medium">学习React新特性</h4>
                <p className="text-sm text-gray-600 mt-1">了解React 18的新功能和最佳实践</p>
                <div className="flex items-center space-x-4 text-xs text-gray-500 mt-2">
                  <span>本周五 19:00</span>
                  <span>中优先级</span>
                </div>
              </div>
            </div>
            <div className="flex items-center space-x-2">
              <button className="text-blue-600 text-sm hover:underline">编辑</button>
              <button className="text-red-600 text-sm hover:underline">删除</button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
);

const DataSourcesContent = ({ id }: { id?: string }) => (
  <div className="bg-white p-6 rounded-lg shadow">
    <h3 className="text-lg font-medium mb-4">数据源管理</h3>
    <div className="space-y-4">
      <div className="flex items-center justify-between pb-4 border-b">
        <div className="flex items-center space-x-2">
          <button className="px-3 py-1 text-sm bg-blue-600 text-white rounded-md">全部</button>
          <button className="px-3 py-1 text-sm bg-gray-200 text-gray-700 rounded-md hover:bg-gray-300">文档</button>
          <button className="px-3 py-1 text-sm bg-gray-200 text-gray-700 rounded-md hover:bg-gray-300">网页</button>
          <button className="px-3 py-1 text-sm bg-gray-200 text-gray-700 rounded-md hover:bg-gray-300">API</button>
        </div>
        <button className="px-4 py-2 text-sm bg-blue-600 text-white rounded-md hover:bg-blue-700">+ 添加数据源</button>
      </div>
      
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        <div className="border rounded-lg p-4 hover:shadow-md transition-shadow">
          <div className="flex items-center space-x-3 mb-3">
            <div className="w-10 h-10 bg-blue-100 rounded-full flex items-center justify-center">
              <FileText className="w-5 h-5 text-blue-600" />
            </div>
            <div>
              <h4 className="font-medium">文档库</h4>
              <p className="text-xs text-gray-500">本地文档</p>
            </div>
          </div>
          <div className="text-sm text-gray-600">
            <p>同步状态: <span className="text-green-600">正常</span></p>
            <p>最后同步: 2小时前</p>
            <p>文件数量: 1,245</p>
          </div>
          <div className="flex items-center justify-between mt-3">
            <button className="text-blue-600 text-sm hover:underline">配置</button>
            <button className="text-blue-600 text-sm hover:underline">立即同步</button>
          </div>
        </div>
        
        <div className="border rounded-lg p-4 hover:shadow-md transition-shadow">
          <div className="flex items-center space-x-3 mb-3">
            <div className="w-10 h-10 bg-green-100 rounded-full flex items-center justify-center">
              <Search className="w-5 h-5 text-green-600" />
            </div>
            <div>
              <h4 className="font-medium">网页爬虫</h4>
              <p className="text-xs text-gray-500">网络内容</p>
            </div>
          </div>
          <div className="text-sm text-gray-600">
            <p>同步状态: <span className="text-green-600">正常</span></p>
            <p>最后同步: 昨天</p>
            <p>页面数量: 523</p>
          </div>
          <div className="flex items-center justify-between mt-3">
            <button className="text-blue-600 text-sm hover:underline">配置</button>
            <button className="text-blue-600 text-sm hover:underline">立即同步</button>
          </div>
        </div>
        
        <div className="border rounded-lg p-4 hover:shadow-md transition-shadow">
          <div className="flex items-center space-x-3 mb-3">
            <div className="w-10 h-10 bg-purple-100 rounded-full flex items-center justify-center">
              <Database className="w-5 h-5 text-purple-600" />
            </div>
            <div>
              <h4 className="font-medium">API接口</h4>
              <p className="text-xs text-gray-500">外部数据</p>
            </div>
          </div>
          <div className="text-sm text-gray-600">
            <p>同步状态: <span className="text-yellow-600">异常</span></p>
            <p>最后同步: 3天前</p>
            <p>记录数量: 892</p>
          </div>
          <div className="flex items-center justify-between mt-3">
            <button className="text-blue-600 text-sm hover:underline">配置</button>
            <button className="text-blue-600 text-sm hover:underline">立即同步</button>
          </div>
        </div>
      </div>
    </div>
  </div>
);

const AnalyticsContent = ({ id }: { id?: string }) => (
  <div className="bg-white p-6 rounded-lg shadow">
    <h3 className="text-lg font-medium mb-4">数据分析</h3>
    <div className="space-y-6">
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="border rounded-lg p-4">
          <h4 className="font-medium mb-3">知识条目趋势</h4>
          <div className="h-48 bg-gray-50 rounded flex items-center justify-center text-gray-500">
            [图表区域]
          </div>
        </div>
        <div className="border rounded-lg p-4">
          <h4 className="font-medium mb-3">提醒完成率</h4>
          <div className="h-48 bg-gray-50 rounded flex items-center justify-center text-gray-500">
            [图表区域]
          </div>
        </div>
      </div>
      
      <div className="border rounded-lg p-4">
        <h4 className="font-medium mb-3">数据源统计</h4>
        <div className="space-y-3">
          <div className="flex items-center justify-between">
            <span className="text-sm">文档库</span>
            <div className="flex items-center space-x-2">
              <div className="w-32 bg-gray-200 rounded-full h-2">
                <div className="bg-blue-600 h-2 rounded-full" style={{width: '75%'}}></div>
              </div>
              <span className="text-sm text-gray-600">75%</span>
            </div>
          </div>
          <div className="flex items-center justify-between">
            <span className="text-sm">网页爬虫</span>
            <div className="flex items-center space-x-2">
              <div className="w-32 bg-gray-200 rounded-full h-2">
                <div className="bg-green-600 h-2 rounded-full" style={{width: '60%'}}></div>
              </div>
              <span className="text-sm text-gray-600">60%</span>
            </div>
          </div>
          <div className="flex items-center justify-between">
            <span className="text-sm">API接口</span>
            <div className="flex items-center space-x-2">
              <div className="w-32 bg-gray-200 rounded-full h-2">
                <div className="bg-purple-600 h-2 rounded-full" style={{width: '45%'}}></div>
              </div>
              <span className="text-sm text-gray-600">45%</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
);

const SettingsContent = ({ id }: { id?: string }) => (
  <div className="bg-white p-6 rounded-lg shadow">
    <h3 className="text-lg font-medium mb-4">系统设置</h3>
    <div className="space-y-6">
      <div>
        <h4 className="font-medium mb-3">个人信息</h4>
        <div className="space-y-3">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">用户名</label>
              <input type="text" className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500" defaultValue="用户" />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">邮箱</label>
              <input type="email" className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500" defaultValue="user@example.com" />
            </div>
          </div>
        </div>
      </div>
      
      <div>
        <h4 className="font-medium mb-3">通知设置</h4>
        <div className="space-y-3">
          <div className="flex items-center justify-between">
            <div>
              <p className="font-medium">邮件通知</p>
              <p className="text-sm text-gray-500">接收重要更新和提醒的邮件通知</p>
            </div>
            <label className="relative inline-flex items-center cursor-pointer">
              <input type="checkbox" className="sr-only peer" defaultChecked />
              <div className="w-11 h-6 bg-gray-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-blue-300 rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-blue-600"></div>
            </label>
          </div>
          
          <div className="flex items-center justify-between">
            <div>
              <p className="font-medium">浏览器通知</p>
              <p className="text-sm text-gray-500">在浏览器中接收桌面通知</p>
            </div>
            <label className="relative inline-flex items-center cursor-pointer">
              <input type="checkbox" className="sr-only peer" />
              <div className="w-11 h-6 bg-gray-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-blue-300 rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-blue-600"></div>
            </label>
          </div>
        </div>
      </div>
      
      <div className="pt-4">
        <button className="px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700">保存设置</button>
      </div>
    </div>
  </div>
);

export default function Dashboard() {
  const { isAuthenticated, isLoading, user } = useAuth();
  const router = useRouter();

  // 检查用户是否已登录
  useEffect(() => {
    if (!isLoading && !isAuthenticated) {
      router.push('/auth');
    }
  }, [isAuthenticated, isLoading, router]);

  // 如果正在加载或用户未登录，显示加载状态
  if (isLoading || !isAuthenticated) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">加载中...</p>
        </div>
      </div>
    );
  }

  return (
    <Layout menuItems={menuItems} defaultActiveId="dashboard" user={user}>
      <DashboardContent id="dashboard" />
      <KnowledgeContent id="knowledge" />
      <RemindersContent id="reminders" />
      <DataSourcesContent id="data-sources" />
      <AnalyticsContent id="analytics" />
      <SettingsContent id="settings" />
    </Layout>
  );
}
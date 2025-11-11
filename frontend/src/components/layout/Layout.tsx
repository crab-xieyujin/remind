'use client';

import React, { useState } from 'react';
import { useRouter } from 'next/navigation';
import { cn } from '@/lib/utils';
import { useAuth } from '@/contexts/AuthContext';
import { User, LogOut } from 'lucide-react';

interface MenuItem {
  id: string;
  label: string;
  icon?: React.ReactNode;
}

interface LayoutProps {
  menuItems: MenuItem[];
  children: React.ReactNode;
  defaultActiveId?: string;
  user?: any;
}

export function Layout({ menuItems, children, defaultActiveId, user }: LayoutProps) {
  const [activeId, setActiveId] = useState(defaultActiveId || menuItems[0]?.id || '');
  const { logout } = useAuth();
  const router = useRouter();

  const handleLogout = () => {
    logout();
    router.push('/auth');
  };

  return (
    <div className="flex h-screen bg-gray-50">
      {/* 左侧菜单栏 */}
      <div className="w-60 bg-gray-900 text-white flex flex-col">
        {/* Logo区域 */}
        <div className="h-16 flex items-center px-6 border-b border-gray-800">
          <h1 className="text-xl font-bold">ReMind</h1>
        </div>
        
        {/* 菜单列表 */}
        <nav className="flex-1 py-4">
          <ul className="space-y-1 px-3">
            {menuItems.map((item) => (
              <li key={item.id}>
                <button
                  className={cn(
                    "w-full flex items-center px-3 py-2 text-sm font-medium rounded-md transition-colors",
                    activeId === item.id
                      ? "bg-gray-800 text-white"
                      : "text-gray-300 hover:bg-gray-800 hover:text-white"
                  )}
                  onClick={() => setActiveId(item.id)}
                >
                  {item.icon && (
                    <span className="mr-3 h-5 w-5 flex items-center justify-center">
                      {item.icon}
                    </span>
                  )}
                  {item.label}
                </button>
              </li>
            ))}
          </ul>
        </nav>
        
        {/* 底部区域 */}
        <div className="h-16 flex items-center justify-between px-6 border-t border-gray-800">
          <div className="flex items-center">
            <div className="h-8 w-8 rounded-full bg-gray-700 flex items-center justify-center">
              {user?.username ? (
                <span className="text-xs font-medium">{user.username.charAt(0).toUpperCase()}</span>
              ) : (
                <User className="h-4 w-4" />
              )}
            </div>
            <div className="ml-3">
              <p className="text-sm font-medium">{user?.username || '用户'}</p>
              <p className="text-xs text-gray-400">{user?.email || user?.phone || '未设置'}</p>
            </div>
          </div>
          <button
            onClick={handleLogout}
            className="p-2 rounded-md text-gray-400 hover:text-white hover:bg-gray-800 transition-colors"
            title="登出"
          >
            <LogOut className="h-4 w-4" />
          </button>
        </div>
      </div>
      
      {/* 右侧内容区 */}
      <div className="flex-1 flex flex-col overflow-hidden">
        {/* 顶部栏 */}
        <header className="h-16 bg-white border-b border-gray-200 flex items-center px-6">
          <h2 className="text-lg font-semibold text-gray-800">
            {menuItems.find(item => item.id === activeId)?.label || '仪表板'}
          </h2>
        </header>
        
        {/* 主要内容区 */}
        <main className="flex-1 overflow-auto p-6 bg-gray-50">
          {React.Children.map(children, (child) => {
            if (React.isValidElement(child) && child.props.id === activeId) {
              return child;
            }
            return null;
          })}
        </main>
      </div>
    </div>
  );
}

export default Layout;
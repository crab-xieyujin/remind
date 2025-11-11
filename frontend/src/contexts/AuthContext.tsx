'use client';

import React, { createContext, useContext, useEffect, useState } from 'react';
import { User, authService, AuthResponse } from '@/lib/auth';

interface AuthContextType {
  user: User | null;
  isLoading: boolean;
  isAuthenticated: boolean;
  loginWithPassword: (email: string, password: string) => Promise<void>;
  register: (username: string, email: string, password: string) => Promise<void>;
  sendEmailVerificationCode: (email: string) => Promise<void>;
  verifyEmailAndLogin: (email: string, code: string) => Promise<void>;
  sendPhoneVerificationCode: (phone: string) => Promise<void>;
  verifyPhoneAndLogin: (phone: string, code: string) => Promise<void>;
  getOAuthAuthorizationUrl: (provider: string) => Promise<string>;
  handleOAuthCallback: (provider: string, code: string, state: string) => Promise<void>;
  logout: () => void;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};

interface AuthProviderProps {
  children: React.ReactNode;
}

export const AuthProvider: React.FC<AuthProviderProps> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  // 检查用户是否已登录
  useEffect(() => {
    const checkAuth = async () => {
      try {
        if (authService.isAuthenticated()) {
          const userData = await authService.getCurrentUser();
          setUser(userData);
        }
      } catch (error) {
        console.error('检查认证状态失败:', error);
      } finally {
        setIsLoading(false);
      }
    };

    checkAuth();
  }, []);

  // 密码登录
  const loginWithPassword = async (email: string, password: string): Promise<void> => {
    setIsLoading(true);
    try {
      const response = await authService.loginWithPassword({ email, password });
      setUser(response.user);
    } catch (error) {
      console.error('登录失败:', error);
      throw error;
    } finally {
      setIsLoading(false);
    }
  };

  // 注册
  const register = async (username: string, email: string, password: string): Promise<void> => {
    setIsLoading(true);
    try {
      const response = await authService.register({ username, email, password });
      setUser(response.user);
    } catch (error) {
      console.error('注册失败:', error);
      throw error;
    } finally {
      setIsLoading(false);
    }
  };

  // 发送邮箱验证码
  const sendEmailVerificationCode = async (email: string): Promise<void> => {
    try {
      await authService.sendEmailVerificationCode({ email });
    } catch (error) {
      console.error('发送邮箱验证码失败:', error);
      throw error;
    }
  };

  // 验证邮箱验证码并登录
  const verifyEmailAndLogin = async (email: string, code: string): Promise<void> => {
    setIsLoading(true);
    try {
      const response = await authService.verifyEmailAndLogin({ email, code });
      setUser(response.user);
    } catch (error) {
      console.error('邮箱验证登录失败:', error);
      throw error;
    } finally {
      setIsLoading(false);
    }
  };

  // 发送手机验证码
  const sendPhoneVerificationCode = async (phone: string): Promise<void> => {
    try {
      await authService.sendPhoneVerificationCode({ phone });
    } catch (error) {
      console.error('发送手机验证码失败:', error);
      throw error;
    }
  };

  // 验证手机验证码并登录
  const verifyPhoneAndLogin = async (phone: string, code: string): Promise<void> => {
    setIsLoading(true);
    try {
      const response = await authService.verifyPhoneAndLogin({ phone, code });
      setUser(response.user);
    } catch (error) {
      console.error('手机验证登录失败:', error);
      throw error;
    } finally {
      setIsLoading(false);
    }
  };

  // 获取OAuth授权URL
  const getOAuthAuthorizationUrl = async (provider: string): Promise<string> => {
    try {
      const response = await authService.getOAuthAuthorizationUrl({ provider });
      return response.authorization_url;
    } catch (error) {
      console.error('获取OAuth授权URL失败:', error);
      throw error;
    }
  };

  // 处理OAuth回调
  const handleOAuthCallback = async (provider: string, code: string, state: string): Promise<void> => {
    setIsLoading(true);
    try {
      const response = await authService.handleOAuthCallback({ provider, code, state });
      setUser(response.user);
    } catch (error) {
      console.error('OAuth登录失败:', error);
      throw error;
    } finally {
      setIsLoading(false);
    }
  };

  // 登出
  const logout = (): void => {
    authService.logout();
    setUser(null);
  };

  const value: AuthContextType = {
    user,
    isLoading,
    isAuthenticated: !!user,
    loginWithPassword,
    register,
    sendEmailVerificationCode,
    verifyEmailAndLogin,
    sendPhoneVerificationCode,
    verifyPhoneAndLogin,
    getOAuthAuthorizationUrl,
    handleOAuthCallback,
    logout,
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
};
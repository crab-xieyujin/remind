// 认证服务，用于处理与后端API的通信
import config from '../config'

export interface User {
  id: string;
  username: string;
  email?: string;
  phone?: string;
  auth_method: string;
  is_new_user: boolean;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface LoginRequest {
  email?: string;
  phone?: string;
  password?: string;
}

export interface EmailVerificationRequest {
  email: string;
}

export interface EmailVerificationCodeRequest {
  email: string;
  code: string;
}

export interface PhoneVerificationRequest {
  phone: string;
}

export interface PhoneVerificationCodeRequest {
  phone: string;
  code: string;
}

export interface RegisterRequest {
  username: string;
  email: string;
  password: string;
}

export interface OAuthAuthorizeRequest {
  provider: string;
}

export interface OAuthCallbackRequest {
  provider: string;
  code: string;
  state: string;
}

// API基础URL
const API_BASE_URL = `${config.getApiUrl()}/api/v1`;

// 认证服务类
class AuthService {
  // 保存令牌到本地存储
  private saveToken(token: string): void {
    if (typeof window !== 'undefined') {
      localStorage.setItem('access_token', token);
    }
  }

  // 从本地存储获取令牌
  private getToken(): string | null {
    if (typeof window !== 'undefined') {
      return localStorage.getItem('access_token');
    }
    return null;
  }

  // 清除本地存储的令牌
  private clearToken(): void {
    if (typeof window !== 'undefined') {
      localStorage.removeItem('access_token');
    }
  }

  // 获取授权头
  private getAuthHeaders(): Record<string, string> {
    const token = this.getToken();
    return token ? { Authorization: `Bearer ${token}` } : {};
  }

  // 密码登录
  async loginWithPassword(credentials: LoginRequest): Promise<AuthResponse> {
    const response = await fetch(`${API_BASE_URL}/auth/login`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(credentials),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || '登录失败');
    }

    const data: AuthResponse = await response.json();
    this.saveToken(data.access_token);
    return data;
  }

  // 注册
  async register(userData: RegisterRequest): Promise<AuthResponse> {
    const response = await fetch(`${API_BASE_URL}/auth/register`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(userData),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || '注册失败');
    }

    const data: AuthResponse = await response.json();
    this.saveToken(data.access_token);
    return data;
  }

  // 发送邮箱验证码
  async sendEmailVerificationCode(request: EmailVerificationRequest): Promise<void> {
    const response = await fetch(`${API_BASE_URL}/verification/email/send-verification`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(request),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || '发送验证码失败');
    }
  }

  // 验证邮箱验证码并登录
  async verifyEmailAndLogin(request: EmailVerificationCodeRequest): Promise<AuthResponse> {
    const response = await fetch(`${API_BASE_URL}/verification/email/verify`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(request),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || '验证码验证失败');
    }

    const data: AuthResponse = await response.json();
    this.saveToken(data.access_token);
    return data;
  }

  // 发送手机验证码
  async sendPhoneVerificationCode(request: PhoneVerificationRequest): Promise<void> {
    const response = await fetch(`${API_BASE_URL}/verification/phone/send-verification`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(request),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || '发送验证码失败');
    }
  }

  // 验证手机验证码并登录
  async verifyPhoneAndLogin(request: PhoneVerificationCodeRequest): Promise<AuthResponse> {
    const response = await fetch(`${API_BASE_URL}/verification/phone/verify`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(request),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || '验证码验证失败');
    }

    const data: AuthResponse = await response.json();
    this.saveToken(data.access_token);
    return data;
  }

  // 获取OAuth授权URL
  async getOAuthAuthorizationUrl(request: OAuthAuthorizeRequest): Promise<{ authorization_url: string }> {
    const response = await fetch(`${API_BASE_URL}/oauth2/authorize`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(request),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || '获取授权URL失败');
    }

    return response.json();
  }

  // 处理OAuth回调
  async handleOAuthCallback(request: OAuthCallbackRequest): Promise<AuthResponse> {
    const response = await fetch(`${API_BASE_URL}/oauth2/callback`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(request),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'OAuth登录失败');
    }

    const data: AuthResponse = await response.json();
    this.saveToken(data.access_token);
    return data;
  }

  // 获取当前用户信息
  async getCurrentUser(): Promise<User> {
    const response = await fetch(`${API_BASE_URL}/users/me`, {
      method: 'GET',
      headers: {
        'Content-Type': 'application/json',
        ...this.getAuthHeaders(),
      },
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || '获取用户信息失败');
    }

    return response.json();
  }

  // 登出
  logout(): void {
    this.clearToken();
  }

  // 检查是否已登录
  isAuthenticated(): boolean {
    return !!this.getToken();
  }
}

// 创建并导出认证服务实例
export const authService = new AuthService();
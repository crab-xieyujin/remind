// 前端配置文件
export const config = {
  // API配置
  api: {
    host: process.env.NEXT_PUBLIC_API_HOST || 'localhost',
    port: parseInt(process.env.NEXT_PUBLIC_API_PORT || '8000'),
    protocol: process.env.NEXT_PUBLIC_API_PROTOCOL || 'http',
  },
  
  // 应用配置
  app: {
    host: process.env.NEXT_PUBLIC_APP_HOST || 'localhost',
    port: parseInt(process.env.NEXT_PUBLIC_APP_PORT || '3000'),
    protocol: process.env.NEXT_PUBLIC_APP_PROTOCOL || 'http',
    name: process.env.NEXT_PUBLIC_APP_NAME || 'ReMind',
    version: process.env.NEXT_PUBLIC_APP_VERSION || '0.1.0',
  },
  
  // 功能开关
  features: {
    analytics: process.env.NEXT_PUBLIC_ENABLE_ANALYTICS === 'true',
    errorReporting: process.env.NEXT_PUBLIC_ENABLE_ERROR_REPORTING === 'true',
  },
  
  // 工具函数
  getApiUrl: () => {
    const { protocol, host, port } = config.api;
    return `${protocol}://${host}:${port}`;
  },
  
  getAppUrl: () => {
    const { protocol, host, port } = config.app;
    return `${protocol}://${host}:${port}`;
  },
  
  getAuthCallbackUrl: (provider: string, code: string, state?: string) => {
    const baseUrl = config.getAppUrl();
    let callbackUrl = `${baseUrl}/auth/callback?provider=${provider}&code=${code}`;
    if (state) {
      callbackUrl += `&state=${state}`;
    }
    return callbackUrl;
  },
};

export default config;
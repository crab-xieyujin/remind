// API端点常量
export const API_ENDPOINTS = {
  // 认证
  AUTH: {
    LOGIN: '/api/v1/auth/token',
    REGISTER: '/api/v1/auth/register',
    ME: '/api/v1/auth/me',
  },
  
  // 用户
  USERS: {
    LIST: '/api/v1/users/',
    DETAIL: (id: number) => `/api/v1/users/${id}`,
    UPDATE: (id: number) => `/api/v1/users/${id}`,
  },
  
  // 知识
  KNOWLEDGE: {
    LIST: '/api/v1/knowledge/',
    CREATE: '/api/v1/knowledge/',
    DETAIL: (id: number) => `/api/v1/knowledge/${id}`,
    UPDATE: (id: number) => `/api/v1/knowledge/${id}`,
    DELETE: (id: number) => `/api/v1/knowledge/${id}`,
    SEARCH: '/api/v1/knowledge/search',
    UPLOAD: '/api/v1/knowledge/upload',
  },
  
  // 提醒
  REMINDERS: {
    LIST: '/api/v1/reminders/',
    CREATE: '/api/v1/reminders/',
    DETAIL: (id: number) => `/api/v1/reminders/${id}`,
    UPDATE: (id: number) => `/api/v1/reminders/${id}`,
    DELETE: (id: number) => `/api/v1/reminders/${id}`,
    COMPLETE: (id: number) => `/api/v1/reminders/${id}/complete`,
    UPCOMING: '/api/v1/reminders/upcoming',
  },
  
  // 采集器
  COLLECTORS: {
    LIST: '/api/v1/collectors/',
    CREATE: '/api/v1/collectors/',
    DETAIL: (id: number) => `/api/v1/collectors/${id}`,
    UPDATE: (id: number) => `/api/v1/collectors/${id}`,
    DELETE: (id: number) => `/api/v1/collectors/${id}`,
    RUN: (id: number) => `/api/v1/collectors/${id}/run`,
    TYPES: '/api/v1/collectors/types',
    TYPE_CONFIG: (typeId: string) => `/api/v1/collectors/types/${typeId}/config`,
  },
} as const;

// 本地存储键名
export const STORAGE_KEYS = {
  ACCESS_TOKEN: 'remind_access_token',
  REFRESH_TOKEN: 'remind_refresh_token',
  USER_PREFERENCES: 'remind_user_preferences',
  THEME: 'remind_theme',
} as const;

// 主题常量
export const THEMES = {
  LIGHT: 'light',
  DARK: 'dark',
  SYSTEM: 'system',
} as const;

// 提醒类型
export const REMINDER_TYPES = {
  ONE_TIME: 'one_time',
  RECURRING: 'recurring',
  CONTEXTUAL: 'contextual',
} as const;

// 提醒状态
export const REMINDER_STATUS = {
  PENDING: 'pending',
  COMPLETED: 'completed',
  CANCELLED: 'cancelled',
  SNOOZED: 'snoozed',
} as const;

// 采集器类型
export const COLLECTOR_TYPES = {
  WEB_SCRAPER: 'web_scraper',
  RSS_READER: 'rss_reader',
  EMAIL_READER: 'email_reader',
  DOCUMENT_PROCESSOR: 'document_processor',
  API_COLLECTOR: 'api_collector',
  SOCIAL_MEDIA: 'social_media',
} as const;

// 采集器状态
export const COLLECTOR_STATUS = {
  ACTIVE: 'active',
  INACTIVE: 'inactive',
  ERROR: 'error',
  RUNNING: 'running',
} as const;

// 知识来源类型
export const KNOWLEDGE_SOURCE_TYPES = {
  TEXT: 'text',
  WEB: 'web',
  DOCUMENT: 'document',
  EMAIL: 'email',
  API: 'api',
  SOCIAL_MEDIA: 'social_media',
} as const;

// 通知类型
export const NOTIFICATION_TYPES = {
  INFO: 'info',
  SUCCESS: 'success',
  WARNING: 'warning',
  ERROR: 'error',
} as const;

// 分页默认值
export const PAGINATION = {
  DEFAULT_PAGE: 1,
  DEFAULT_PER_PAGE: 20,
  MAX_PER_PAGE: 100,
} as const;

// 文件上传限制
export const FILE_UPLOAD = {
  MAX_SIZE: 10 * 1024 * 1024, // 10MB
  ALLOWED_TYPES: [
    'text/plain',
    'application/pdf',
    'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
    'application/vnd.ms-excel',
    'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
  ],
} as const;

// 正则表达式
export const REGEX_PATTERNS = {
  EMAIL: /^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/,
  PASSWORD: /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)[a-zA-Z\d@$!%*?&]{8,}$/,
  URL: /^https?:\/\/(www\.)?[-a-zA-Z0-9@:%._\+~#=]{1,256}\.[a-zA-Z0-9()]{1,6}\b([-a-zA-Z0-9()@:%_\+.~#?&//=]*)$/,
  CRON: /^(\*|([0-9]|1[0-9]|2[0-9]|3[0-9]|4[0-9]|5[0-9])|\*\/([0-9]|1[0-9]|2[0-9]|3[0-9]|4[0-9]|5[0-9])) (\*|([0-9]|1[0-9]|2[0-3])|\*\/([0-9]|1[0-9]|2[0-3])) (\*|([1-9]|1[0-9]|2[0-9]|3[0-1])|\*\/([1-9]|1[0-9]|2[0-9]|3[0-1])) (\*|([1-9]|1[0-2])|\*\/([1-9]|1[0-2])) (\*|([0-6])|\*\/([0-6]))$/,
} as const;

// 日期格式
export const DATE_FORMATS = {
  DISPLAY: 'yyyy-MM-dd HH:mm:ss',
  DATE_ONLY: 'yyyy-MM-dd',
  TIME_ONLY: 'HH:mm:ss',
  ISO: 'yyyy-MM-ddTHH:mm:ss.SSSxxx',
} as const;

// 错误消息
export const ERROR_MESSAGES = {
  NETWORK_ERROR: '网络连接错误，请检查您的网络设置',
  UNAUTHORIZED: '您未授权访问此资源，请先登录',
  FORBIDDEN: '您没有权限执行此操作',
  NOT_FOUND: '请求的资源不存在',
  SERVER_ERROR: '服务器错误，请稍后再试',
  VALIDATION_ERROR: '输入数据验证失败',
  FILE_TOO_LARGE: '文件大小超过限制',
  INVALID_FILE_TYPE: '不支持的文件类型',
  INVALID_CREDENTIALS: '用户名或密码错误',
  USER_EXISTS: '用户名或邮箱已存在',
  GENERIC_ERROR: '发生未知错误，请稍后再试',
} as const;

// 成功消息
export const SUCCESS_MESSAGES = {
  LOGIN: '登录成功',
  LOGOUT: '退出成功',
  REGISTER: '注册成功',
  PROFILE_UPDATED: '个人资料更新成功',
  PASSWORD_CHANGED: '密码修改成功',
  KNOWLEDGE_CREATED: '知识条目创建成功',
  KNOWLEDGE_UPDATED: '知识条目更新成功',
  KNOWLEDGE_DELETED: '知识条目删除成功',
  REMINDER_CREATED: '提醒创建成功',
  REMINDER_UPDATED: '提醒更新成功',
  REMINDER_COMPLETED: '提醒已标记为完成',
  REMINDER_DELETED: '提醒删除成功',
  COLLECTOR_CREATED: '采集器创建成功',
  COLLECTOR_UPDATED: '采集器更新成功',
  COLLECTOR_DELETED: '采集器删除成功',
  COLLECTOR_RUN: '采集器运行成功',
  FILE_UPLOADED: '文件上传成功',
} as const;
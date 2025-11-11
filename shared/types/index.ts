// 用户相关类型
export interface User {
  id: number;
  username: string;
  email: string;
  full_name?: string;
  is_active: boolean;
  is_superuser?: boolean;
  created_at: string;
  updated_at?: string;
}

export interface UserCreate {
  username: string;
  email: string;
  password: string;
  full_name?: string;
}

export interface UserUpdate {
  username?: string;
  email?: string;
  full_name?: string;
  is_active?: boolean;
}

// 认证相关类型
export interface Token {
  access_token: string;
  token_type: string;
}

export interface LoginRequest {
  username: string;
  password: string;
}

// 知识相关类型
export interface Knowledge {
  id: number;
  title: string;
  content: string;
  summary?: string;
  tags: string[];
  source?: string;
  source_type?: string;
  embedding_id?: string;
  metadata?: Record<string, any>;
  user_id: number;
  created_at: string;
  updated_at?: string;
}

export interface KnowledgeCreate {
  title: string;
  content: string;
  summary?: string;
  tags?: string[];
  source?: string;
  source_type?: string;
  metadata?: Record<string, any>;
}

export interface KnowledgeUpdate {
  title?: string;
  content?: string;
  summary?: string;
  tags?: string[];
  metadata?: Record<string, any>;
}

export interface KnowledgeSearch {
  query: string;
  limit?: number;
  tags?: string[];
}

// 提醒相关类型
export interface Reminder {
  id: number;
  title: string;
  description?: string;
  reminder_time: string;
  reminder_type: "one_time" | "recurring" | "contextual";
  status: "pending" | "completed" | "cancelled" | "snoozed";
  is_active: boolean;
  recurring_pattern?: string;
  snooze_until?: string;
  priority: number;
  user_id: number;
  created_at: string;
  updated_at?: string;
}

export interface ReminderCreate {
  title: string;
  description?: string;
  reminder_time: string;
  reminder_type?: "one_time" | "recurring" | "contextual";
  recurring_pattern?: string;
  priority?: number;
}

export interface ReminderUpdate {
  title?: string;
  description?: string;
  reminder_time?: string;
  reminder_type?: "one_time" | "recurring" | "contextual";
  status?: "pending" | "completed" | "cancelled" | "snoozed";
  is_active?: boolean;
  recurring_pattern?: string;
  snooze_until?: string;
  priority?: number;
}

// 采集器相关类型
export interface Collector {
  id: number;
  name: string;
  description?: string;
  collector_type: "web_scraper" | "rss_reader" | "email_reader" | "document_processor" | "api_collector" | "social_media";
  status: "active" | "inactive" | "error" | "running";
  config: Record<string, any>;
  schedule?: string;
  last_run?: string;
  next_run?: string;
  is_active: boolean;
  user_id: number;
  created_at: string;
  updated_at?: string;
}

export interface CollectorCreate {
  name: string;
  description?: string;
  collector_type: "web_scraper" | "rss_reader" | "email_reader" | "document_processor" | "api_collector" | "social_media";
  config: Record<string, any>;
  schedule?: string;
}

export interface CollectorUpdate {
  name?: string;
  description?: string;
  status?: "active" | "inactive" | "error" | "running";
  config?: Record<string, any>;
  schedule?: string;
  is_active?: boolean;
}

export interface CollectorRun {
  collector_id: number;
  run_config?: Record<string, any>;
}

export interface CollectorType {
  id: string;
  name: string;
  description: string;
}

// API响应类型
export interface ApiResponse<T> {
  data: T;
  message?: string;
  status: "success" | "error";
  error?: string;
}

// 分页相关类型
export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  per_page: number;
  pages: number;
}

// 通用错误类型
export interface ApiError {
  detail: string;
  status_code?: number;
}

// 文件上传类型
export interface FileUpload {
  file: File;
  metadata?: Record<string, any>;
}

// 通知类型
export interface Notification {
  id: number;
  title: string;
  message: string;
  type: "info" | "success" | "warning" | "error";
  read: boolean;
  created_at: string;
}
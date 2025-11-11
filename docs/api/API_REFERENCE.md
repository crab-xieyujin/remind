# ReMind API文档

## 概述

ReMind API是一个RESTful API，提供知识管理、提醒系统和数据采集功能。API基于FastAPI构建，支持自动生成OpenAPI文档。

## 认证

API使用JWT令牌进行认证。获取令牌后，在请求头中添加：

```
Authorization: Bearer <your_token>
```

## API端点

### 认证 (/api/v1/auth)

#### 用户注册
```http
POST /api/v1/auth/register
Content-Type: application/json

{
  "username": "string",
  "email": "string",
  "password": "string",
  "full_name": "string"
}
```

#### 用户登录
```http
POST /api/v1/auth/token
Content-Type: application/x-www-form-urlencoded

username=string&password=string
```

#### 获取当前用户信息
```http
GET /api/v1/auth/me
Authorization: Bearer <token>
```

### 用户 (/api/v1/users)

#### 获取用户列表
```http
GET /api/v1/users/?skip=0&limit=100
Authorization: Bearer <token>
```

#### 获取特定用户
```http
GET /api/v1/users/{user_id}
Authorization: Bearer <token>
```

#### 更新用户信息
```http
PUT /api/v1/users/{user_id}
Content-Type: application/json
Authorization: Bearer <token>

{
  "username": "string",
  "email": "string",
  "full_name": "string"
}
```

### 知识 (/api/v1/knowledge)

#### 创建知识条目
```http
POST /api/v1/knowledge/
Content-Type: application/json
Authorization: Bearer <token>

{
  "title": "string",
  "content": "string",
  "summary": "string",
  "tags": ["string"],
  "source": "string",
  "source_type": "string"
}
```

#### 获取知识列表
```http
GET /api/v1/knowledge/?skip=0&limit=100
Authorization: Bearer <token>
```

#### 搜索知识
```http
POST /api/v1/knowledge/search
Content-Type: application/json
Authorization: Bearer <token>

{
  "query": "string",
  "limit": 10,
  "tags": ["string"]
}
```

#### 上传文档
```http
POST /api/v1/knowledge/upload
Content-Type: multipart/form-data
Authorization: Bearer <token>

file: <file>
```

#### 获取特定知识条目
```http
GET /api/v1/knowledge/{knowledge_id}
Authorization: Bearer <token>
```

#### 更新知识条目
```http
PUT /api/v1/knowledge/{knowledge_id}
Content-Type: application/json
Authorization: Bearer <token>

{
  "title": "string",
  "content": "string",
  "tags": ["string"]
}
```

#### 删除知识条目
```http
DELETE /api/v1/knowledge/{knowledge_id}
Authorization: Bearer <token>
```

### 提醒 (/api/v1/reminders)

#### 创建提醒
```http
POST /api/v1/reminders/
Content-Type: application/json
Authorization: Bearer <token>

{
  "title": "string",
  "description": "string",
  "reminder_time": "2023-12-01T10:00:00Z",
  "reminder_type": "one_time",
  "recurring_pattern": "string",
  "priority": 1
}
```

#### 获取提醒列表
```http
GET /api/v1/reminders/?skip=0&limit=100
Authorization: Bearer <token>
```

#### 获取即将到来的提醒
```http
GET /api/v1/reminders/upcoming?hours=24
Authorization: Bearer <token>
```

#### 获取特定提醒
```http
GET /api/v1/reminders/{reminder_id}
Authorization: Bearer <token>
```

#### 更新提醒
```http
PUT /api/v1/reminders/{reminder_id}
Content-Type: application/json
Authorization: Bearer <token>

{
  "title": "string",
  "reminder_time": "2023-12-01T10:00:00Z",
  "status": "pending"
}
```

#### 标记提醒为已完成
```http
POST /api/v1/reminders/{reminder_id}/complete
Authorization: Bearer <token>
```

#### 删除提醒
```http
DELETE /api/v1/reminders/{reminder_id}
Authorization: Bearer <token>
```

### 采集器 (/api/v1/collectors)

#### 创建采集器
```http
POST /api/v1/collectors/
Content-Type: application/json
Authorization: Bearer <token>

{
  "name": "string",
  "description": "string",
  "collector_type": "web_scraper",
  "config": {
    "url": "string",
    "selector": "string"
  },
  "schedule": "string"
}
```

#### 获取采集器列表
```http
GET /api/v1/collectors/?skip=0&limit=100
Authorization: Bearer <token>
```

#### 获取支持的采集器类型
```http
GET /api/v1/collectors/types
```

#### 获取采集器类型配置模板
```http
GET /api/v1/collectors/types/{type_id}/config
```

#### 获取特定采集器
```http
GET /api/v1/collectors/{collector_id}
Authorization: Bearer <token>
```

#### 更新采集器
```http
PUT /api/v1/collectors/{collector_id}
Content-Type: application/json
Authorization: Bearer <token>

{
  "name": "string",
  "config": {
    "url": "string",
    "selector": "string"
  }
}
```

#### 运行采集器
```http
POST /api/v1/collectors/{collector_id}/run
Content-Type: application/json
Authorization: Bearer <token>

{
  "run_config": {}
}
```

#### 删除采集器
```http
DELETE /api/v1/collectors/{collector_id}
Authorization: Bearer <token>
```

## 错误处理

API返回标准HTTP状态码和错误信息：

```json
{
  "detail": "错误描述"
}
```

常见状态码：
- 200: 成功
- 201: 创建成功
- 400: 请求错误
- 401: 未授权
- 403: 禁止访问
- 404: 资源不存在
- 422: 数据验证错误
- 500: 服务器错误

## 限流

API实施限流策略，每个用户每分钟最多100个请求。

## 分页

列表API支持分页参数：
- `skip`: 跳过的记录数（默认0）
- `limit`: 返回的记录数（默认100，最大1000）

## 交互式文档

启动API服务后，访问以下地址查看交互式API文档：
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
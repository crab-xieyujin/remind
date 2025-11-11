# ReMind 部署指南

## 生产环境部署

### 使用Docker Compose部署

1. **准备服务器环境**

确保服务器已安装：
- Docker 20.10+
- Docker Compose 2.0+

2. **克隆项目并配置环境**

```bash
git clone <repository-url>
cd ReMind

# 复制并编辑环境变量文件
cp backend/.env.example backend/.env
cp frontend/.env.local.example frontend/.env.local
```

3. **配置生产环境变量**

编辑 `backend/.env` 文件，设置生产环境配置：

```env
# 应用配置
APP_NAME=ReMind
APP_VERSION=1.0.0
DEBUG=false

# 服务器配置
HOST=0.0.0.0
PORT=8000

# 数据库配置
DATABASE_URL=postgresql://username:password@postgres:5432/remind

# 安全配置
SECRET_KEY=your-super-secret-key-here
ACCESS_TOKEN_EXPIRE_MINUTES=30

# OpenAI配置 (可选)
OPENAI_API_KEY=your-openai-api-key

# Redis配置
REDIS_URL=redis://redis:6379/0

# 向量数据库配置 (可选)
VECTOR_DB_URL=your-vector-db-url

# 文件存储配置
UPLOAD_DIR=./uploads
MAX_UPLOAD_SIZE=10485760

# 邮件配置 (可选)
SMTP_HOST=smtp.example.com
SMTP_PORT=587
SMTP_USER=your-email@example.com
SMTP_PASSWORD=your-email-password
```

编辑 `frontend/.env.local` 文件：

```env
# API配置
NEXT_PUBLIC_API_URL=https://your-domain.com/api

# 应用配置
NEXT_PUBLIC_APP_NAME=ReMind
NEXT_PUBLIC_APP_VERSION=1.0.0

# 分析工具ID (可选)
NEXT_PUBLIC_GA_ID=your-google-analytics-id

# 功能开关
NEXT_PUBLIC_ENABLE_ANALYTICS=true
```

4. **创建生产环境Docker Compose文件**

创建 `docker-compose.prod.yml` 文件：

```yaml
version: '3.8'

services:
  postgres:
    image: postgres:15-alpine
    container_name: remind_postgres
    environment:
      POSTGRES_DB: remind
      POSTGRES_USER: username
      POSTGRES_PASSWORD: password
    volumes:
      - postgres_data:/var/lib/postgresql/data
    restart: unless-stopped

  redis:
    image: redis:7-alpine
    container_name: remind_redis
    restart: unless-stopped

  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile
    container_name: remind_backend
    environment:
      - DATABASE_URL=postgresql://username:password@postgres:5432/remind
      - REDIS_URL=redis://redis:6379/0
    volumes:
      - ./uploads:/app/uploads
    ports:
      - "8000:8000"
    depends_on:
      - postgres
      - redis
    restart: unless-stopped

  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile
    container_name: remind_frontend
    ports:
      - "3000:3000"
    depends_on:
      - backend
    restart: unless-stopped

volumes:
  postgres_data:
```

5. **启动服务**

```bash
# 构建并启动服务
docker-compose -f docker-compose.prod.yml up -d

# 查看服务状态
docker-compose -f docker-compose.prod.yml ps

# 查看日志
docker-compose -f docker-compose.prod.yml logs -f
```

### 使用Nginx反向代理

1. **创建Nginx配置文件**

创建 `nginx.conf` 文件：

```nginx
events {
    worker_connections 1024;
}

http {
    upstream backend {
        server backend:8000;
    }

    upstream frontend {
        server frontend:3000;
    }

    server {
        listen 80;
        server_name your-domain.com;

        # 重定向到HTTPS
        return 301 https://$server_name$request_uri;
    }

    server {
        listen 443 ssl http2;
        server_name your-domain.com;

        # SSL证书配置
        ssl_certificate /etc/letsencrypt/live/your-domain.com/fullchain.pem;
        ssl_certificate_key /etc/letsencrypt/live/your-domain.com/privkey.pem;

        # 前端应用
        location / {
            proxy_pass http://frontend;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }

        # API请求
        location /api/ {
            proxy_pass http://backend;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }

        # 文件上传大小限制
        client_max_body_size 10M;
    }
}
```

2. **更新Docker Compose配置**

在 `docker-compose.prod.yml` 中添加Nginx服务：

```yaml
services:
  # ... 其他服务 ...

  nginx:
    image: nginx:alpine
    container_name: remind_nginx
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - /etc/letsencrypt:/etc/letsencrypt:ro
    depends_on:
      - backend
      - frontend
    restart: unless-stopped
```

3. **获取SSL证书**

使用Let's Encrypt获取免费SSL证书：

```bash
# 安装Certbot
sudo apt-get update
sudo apt-get install certbot

# 获取证书
sudo certbot certonly --standalone -d your-domain.com
```

4. **重启服务**

```bash
docker-compose -f docker-compose.prod.yml down
docker-compose -f docker-compose.prod.yml up -d
```

### 数据库迁移

```bash
# 进入后端容器
docker-compose -f docker-compose.prod.yml exec backend bash

# 运行数据库迁移
alembic upgrade head

# 创建初始管理员用户
python -m app.scripts.create_admin
```

### 监控和日志

1. **查看应用日志**

```bash
# 查看所有服务日志
docker-compose -f docker-compose.prod.yml logs

# 查看特定服务日志
docker-compose -f docker-compose.prod.yml logs backend
```

2. **设置日志轮转**

在 `docker-compose.prod.yml` 中添加日志配置：

```yaml
services:
  backend:
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "3"
  # ... 其他服务 ...
```

3. **健康检查**

在 `docker-compose.prod.yml` 中添加健康检查：

```yaml
services:
  backend:
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
  # ... 其他服务 ...
```

## 云平台部署

### AWS部署

1. **使用AWS ECS**

- 创建ECS集群
- 定义任务定义
- 创建服务
- 配置负载均衡器

2. **使用AWS RDS**

- 创建PostgreSQL实例
- 配置安全组
- 获取连接字符串

3. **使用AWS ElastiCache**

- 创建Redis集群
- 配置安全组

### Google Cloud Platform部署

1. **使用Google Cloud Run**

- 构建容器镜像
- 推送到Container Registry
- 部署到Cloud Run

2. **使用Cloud SQL**

- 创建PostgreSQL实例
- 配置访问权限

### Azure部署

1. **使用Azure Container Instances**

- 创建容器组
- 配置网络和存储

2. **使用Azure Database for PostgreSQL**

- 创建数据库实例
- 配置防火墙规则

## 备份和恢复

### 数据库备份

```bash
# 创建备份
docker-compose -f docker-compose.prod.yml exec postgres pg_dump -U username remind > backup.sql

# 恢复备份
docker-compose -f docker-compose.prod.yml exec -T postgres psql -U username remind < backup.sql
```

### 文件备份

```bash
# 备份上传文件
tar -czf uploads_backup.tar.gz uploads/

# 恢复上传文件
tar -xzf uploads_backup.tar.gz
```

## 性能优化

1. **数据库优化**

- 添加适当的索引
- 定期分析查询性能
- 配置连接池

2. **缓存策略**

- 使用Redis缓存频繁访问的数据
- 实现查询结果缓存
- 配置适当的缓存过期时间

3. **前端优化**

- 启用代码分割
- 实现懒加载
- 优化静态资源

## 安全最佳实践

1. **网络安全**

- 使用HTTPS
- 配置防火墙
- 限制数据库访问

2. **应用安全**

- 定期更新依赖
- 实施输入验证
- 使用安全的密码存储

3. **监控和审计**

- 记录重要操作
- 监控异常活动
- 定期安全扫描
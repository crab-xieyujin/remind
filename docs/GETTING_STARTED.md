# ReMind 项目快速开始指南

## 环境要求

- Node.js 18+
- Python 3.11+
- PostgreSQL 15+
- Redis 7+
- Docker & Docker Compose (可选)

## 本地开发设置

### 1. 克隆项目

```bash
git clone <repository-url>
cd ReMind
```

### 2. 后端设置

```bash
cd backend

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 复制环境变量文件
cp .env.example .env
# 编辑 .env 文件，配置数据库和其他设置

# 数据库迁移
alembic upgrade head

# 启动后端服务
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 3. 前端设置

```bash
cd frontend

# 安装依赖
npm install

# 复制环境变量文件
cp .env.local.example .env.local
# 编辑 .env.local 文件，配置API端点

# 启动前端服务
npm run dev
```

## 使用Docker Compose

```bash
# 启动所有服务
docker-compose up -d

# 查看日志
docker-compose logs -f

# 停止服务
docker-compose down
```

## 访问应用

- 前端应用: http://localhost:3000
- 后端API: http://localhost:8000
- API文档: http://localhost:8000/docs

## 项目结构

```
ReMind/
├── backend/          # 后端API服务
├── frontend/         # 前端Web应用
├── shared/           # 共享类型和常量
├── docs/             # 项目文档
├── scripts/          # 部署和设置脚本
├── docker/           # Docker配置文件
└── plugins/          # 插件系统
```

## 开发指南

### API开发

1. 在 `backend/app/api/v1/endpoints/` 中创建新的API端点
2. 在 `backend/app/schemas/` 中定义数据模型
3. 在 `backend/app/services/` 中实现业务逻辑
4. 在 `backend/app/models/` 中定义数据库模型

### 前端开发

1. 在 `frontend/src/components/` 中创建UI组件
2. 在 `frontend/src/pages/` 中创建页面
3. 在 `frontend/src/hooks/` 中创建自定义钩子
4. 在 `frontend/src/store/` 中管理状态

### 数据库迁移

```bash
# 创建新的迁移
alembic revision --autogenerate -m "描述变更"

# 应用迁移
alembic upgrade head

# 回滚迁移
alembic downgrade -1
```

## 贡献指南

1. Fork项目
2. 创建功能分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'Add some amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 创建Pull Request

## 许可证

本项目采用MIT许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。
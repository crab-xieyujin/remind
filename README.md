# ReMind | 私人认知助理系统

## 项目概述

ReMind是一个面向个人与团队的"认知助理平台"，实现分散信息的采集、整理、知识化、结构化与发展性调用。目标是打造一个可自演化的认知操作系统（Cognitive OS），支持多Agent协同，构建用户的"第二大脑"。

## 系统架构

系统以认知循环模型为核心：采集 → 整理 → 理解 → 生成 → 反哺

- **采集层**：支持网页插件、手动上传、API接入、OCR、语音转写等多模态采集方式
- **知识处理层**：文本抽取、分块、清洗、标签化、Embedding索引
- **知识库层**：统一知识图谱 + 向量数据库，实现语义检索
- **认知引擎层**：模板系统、任务Skills、推理与多Agent协同
- **交互层**：Web端、App端、API接口，提供脑图可视化与动态视图
- **扩展层**：插件接口、Agent SDK、多用户协作模块

## 功能特点

- **知识管理**: 创建、组织和搜索知识库
- **智能提醒**: 设置一次性或周期性提醒
- **数据采集**: 自动从网页、API等来源采集数据
- **AI集成**: 使用OpenAI API进行智能内容处理
- **全文搜索**: 基于向量数据库的高效搜索
- **多平台支持**: Web界面，支持移动设备访问

## 技术栈

### 后端
- **FastAPI**: 现代、快速的Python Web框架
- **SQLAlchemy**: Python SQL工具包和ORM
- **Alembic**: 数据库迁移工具
- **PostgreSQL**: 强大的关系型数据库
- **Redis**: 内存数据结构存储
- **Pydantic**: 数据验证和设置管理

### 前端
- **Next.js**: React全栈框架
- **TypeScript**: 类型安全的JavaScript
- **Tailwind CSS**: 实用优先的CSS框架
- **Zustand**: 轻量级状态管理
- **React Hook Form**: 高性能表单库

### 基础设施
- **Docker**: 容器化部署
- **Docker Compose**: 多容器应用编排
- **Nginx**: 高性能Web服务器和反向代理

## 项目结构

```
ReMind/
├── frontend/                 # 前端应用 (Next.js)
│   ├── src/
│   │   ├── app/             # App Router
│   │   ├── components/      # 组件库
│   │   │   ├── ui/         # 基础UI组件
│   │   │   ├── features/   # 功能组件
│   │   │   └── layout/     # 布局组件
│   │   ├── hooks/          # 自定义Hooks
│   │   ├── lib/            # 工具库
│   │   ├── store/          # 状态管理
│   │   └── types/          # TypeScript类型定义
│   ├── public/             # 静态资源
│   └── tests/              # 测试文件
├── backend/                  # 后端应用 (FastAPI)
│   ├── app/
│   │   ├── api/            # API路由
│   │   ├── core/           # 核心配置
│   │   ├── models/         # 数据模型
│   │   ├── services/       # 业务逻辑
│   │   │   ├── collectors/ # 采集服务
│   │   │   ├── processors/ # 处理服务
│   │   │   ├── knowledge/  # 知识库服务
│   │   │   ├── agents/     # Agent服务
│   │   │   └── generators/ # 生成服务
│   │   ├── schemas/        # Pydantic模式
│   │   └── utils/          # 工具函数
│   ├── tests/              # 测试文件
│   └── alembic/            # 数据库迁移
├── shared/                   # 前后端共享代码
│   ├── types/              # 共享类型定义
│   └── constants/          # 共享常量
├── docs/                     # 项目文档
│   ├── architecture/       # 架构设计
│   ├── api/                # API文档
│   └── deployment/         # 部署文档
├── scripts/                  # 脚本文件
│   ├── setup/              # 初始化脚本
│   ├── deployment/         # 部署脚本
│   └── migration/          # 数据迁移脚本
├── docker/                   # Docker配置
│   ├── frontend/
│   ├── backend/
│   └── databases/
└── plugins/                  # 插件系统
    ├── collectors/         # 采集插件
    ├── processors/         # 处理插件
    └── generators/         # 生成插件
```

## 开发阶段

### Phase 1：MVP验证
- 文件采集 → 模板生成 → 输出纪要脑图
- 基础文件上传、解析和模板系统

### Phase 2：智能知识库
- 主动推荐 / 主题聚类
- 增强向量检索和知识图谱

### Phase 3：协作空间
- 团队版功能
- 多用户协作和权限管理

### Phase 4：认知生态
- 第三方插件生态 / Cogverse网络
- 开放API和SDK

## 快速开始

### 使用Docker Compose（推荐）

1. 克隆项目
```bash
git clone <repository-url>
cd ReMind
```

2. 配置环境变量
```bash
cp backend/.env.example backend/.env
cp frontend/.env.local.example frontend/.env.local
# 编辑环境变量文件
```

3. 启动服务
```bash
docker-compose up -d
```

4. 访问应用
- 前端: http://localhost:3000
- API文档: http://localhost:8000/docs

### 本地开发

详细说明请参考 [快速开始指南](docs/GETTING_STARTED.md)

## 文档

- [快速开始指南](docs/GETTING_STARTED.md)
- [开发规范](docs/DEVELOPMENT_RULES.md)
- [规范检查清单](docs/DEVELOPMENT_CHECKLIST.md)
- [规范执行机制](docs/DEVELOPMENT_ENFORCEMENT.md)
- [规范总结](docs/DEVELOPMENT_SUMMARY.md)
- [端口配置指南](docs/PORT_CONFIGURATION.md)
- [API参考](docs/api/API_REFERENCE.md)
- [部署指南](docs/DEPLOYMENT.md)
- [OAuth2设置](docs/oauth2-setup.md)

## 贡献

我们欢迎各种形式的贡献！请查看 [贡献指南](CONTRIBUTING.md) 了解详情。

## 许可证

本项目采用 [MIT许可证](LICENSE)。

## 支持

如果您遇到问题或有疑问，请：

1. 查看 [文档](docs/)
2. 搜索 [Issues](../../issues)
3. 创建新的 [Issue](../../issues/new)

## 路线图

- [ ] 移动应用开发
- [ ] 更多数据源集成
- [ ] 高级AI功能
- [ ] 团队协作功能
- [ ] 插件市场

## 致谢

感谢所有为这个项目做出贡献的开发者和用户！
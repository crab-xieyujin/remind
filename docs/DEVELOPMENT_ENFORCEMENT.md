# ReMind 项目规范执行机制

## 概述

为确保 ReMind 项目开发规范的执行和监督，本文档定义了具体的执行机制、工具配置和流程。

## 1. 自动化检查工具

### 1.1 前端代码检查

#### ESLint 配置
```json
// .eslintrc.json
{
  "extends": [
    "next/core-web-vitals",
    "@typescript-eslint/recommended"
  ],
  "rules": {
    "@typescript-eslint/no-unused-vars": "error",
    "@typescript-eslint/explicit-function-return-type": "warn",
    "react-hooks/exhaustive-deps": "warn",
    "no-console": "warn"
  }
}
```

#### Prettier 配置
```json
// .prettierrc
{
  "semi": true,
  "trailingComma": "es5",
  "singleQuote": true,
  "printWidth": 80,
  "tabWidth": 2
}
```

#### TypeScript 严格模式
```json
// tsconfig.json
{
  "compilerOptions": {
    "strict": true,
    "noImplicitAny": true,
    "strictNullChecks": true,
    "strictFunctionTypes": true
  }
}
```

### 1.2 后端代码检查

#### Flake8 配置
```ini
# .flake8
[flake8]
max-line-length = 88
extend-ignore = E203, W503
exclude = .git,__pycache__,docs/source/conf.py,old,build,dist
```

#### Black 格式化
```toml
# pyproject.toml
[tool.black]
line-length = 88
target-version = ['py38']
include = '\.pyi?$'
extend-exclude = '''
/(
  # directories
  \.eggs
  | \.git
  | \.hg
  | \.mypy_cache
  | \.tox
  | \.venv
  | build
  | dist
)/
'''
```

#### MyPy 类型检查
```toml
# pyproject.toml
[tool.mypy]
python_version = "3.8"
warn_return_any = true
warn_unused_configs = true
disallow_untyped_defs = true
```

## 2. Git Hooks 配置

### 2.1 Pre-commit Hook 安装

```bash
# 安装 pre-commit
pip install pre-commit

# 创建 .pre-commit-config.yaml
pre-commit sample-config > .pre-commit-config.yaml
```

### 2.2 Pre-commit 配置

```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v4.4.0
    hooks:
      - id: trailing-whitespace
      - id: end-of-file-fixer
      - id: check-yaml
      - id: check-added-large-files

  - repo: https://github.com/psf/black
    rev: 22.10.0
    hooks:
      - id: black
        language_version: python3

  - repo: https://github.com/pycqa/flake8
    rev: 5.0.4
    hooks:
      - id: flake8

  - repo: https://github.com/pre-commit/mirrors-prettier
    rev: v3.0.0-alpha.4
    hooks:
      - id: prettier
        types_or: [javascript, jsx, ts, tsx, json, css, scss, md]

  - repo: https://github.com/pre-commit/mirrors-eslint
    rev: v8.28.0
    hooks:
      - id: eslint
        files: \.(js|ts|tsx)$
        types: [file]
```

## 3. CI/CD 流水线配置

### 3.1 GitHub Actions 工作流

```yaml
# .github/workflows/ci.yml
name: CI

on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ main ]

jobs:
  backend-tests:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.9'
    - name: Install dependencies
      run: |
        cd backend
        pip install -r requirements.txt
    - name: Run linting
      run: |
        cd backend
        flake8 .
        black --check .
        mypy .
    - name: Run tests
      run: |
        cd backend
        pytest

  frontend-tests:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    - name: Set up Node.js
      uses: actions/setup-node@v3
      with:
        node-version: '18'
        cache: 'npm'
        cache-dependency-path: frontend/package-lock.json
    - name: Install dependencies
      run: |
        cd frontend
        npm ci
    - name: Run linting
      run: |
        cd frontend
        npm run lint
    - name: Run type checking
      run: |
        cd frontend
        npm run type-check
    - name: Run tests
      run: |
        cd frontend
        npm run test
    - name: Build
      run: |
        cd frontend
        npm run build
```

## 4. 代码审查流程

### 4.1 Pull Request 模板

```markdown
<!-- .github/pull_request_template.md -->
## 变更描述
简要描述此 PR 的目的和变更内容。

## 变更类型
- [ ] 新功能
- [ ] Bug 修复
- [ ] 文档更新
- [ ] 重构
- [ ] 性能优化
- [ ] 其他

## 规范检查
请确认以下检查项：
- [ ] 代码符合项目开发规范
- [ ] 已通过所有自动化测试
- [ ] 已添加必要的测试
- [ ] 已更新相关文档
- [ ] 前端代码已通过类型检查
- [ ] 后端代码已通过 linting 检查

## 测试
描述如何测试这些变更：
- 

## 截图（如适用）
添加截图来展示变更。

## 相关 Issue
关联的 Issue 编号: #
```

### 4.2 代码审查检查点

1. **功能性检查**
   - 功能是否按预期工作
   - 是否有边界情况未处理
   - 是否有潜在的性能问题

2. **规范符合性检查**
   - 是否遵循项目开发规范
   - 代码风格是否一致
   - 命名是否清晰合理

3. **安全性检查**
   - 是否有安全漏洞
   - 用户输入是否正确验证
   - 敏感信息是否正确处理

4. **可维护性检查**
   - 代码是否易于理解
   - 是否有适当的注释
   - 是否遵循 DRY 原则

## 5. 规范培训与沟通

### 5.1 新成员入职培训

1. **规范文档学习**
   - 阅读 `docs/DEVELOPMENT_RULES.md`
   - 阅读 `docs/DEVELOPMENT_CHECKLIST.md`
   - 阅读 `docs/PORT_CONFIGURATION.md`

2. **开发环境设置**
   - 配置代码格式化工具
   - 安装 pre-commit hooks
   - 配置 IDE 插件

3. **实践指导**
   - 分配有经验的开发者作为导师
   - 完成一个简单的功能开发作为实践
   - 代码审查实践

### 5.2 定期规范评审

1. **月度规范评审会议**
   - 讨论规范执行中的问题
   - 收集团队反馈
   - 更新规范文档

2. **季度规范更新**
   - 根据项目发展调整规范
   - 引入新的最佳实践
   - 更新检查工具配置

## 6. 规范违规处理

### 6.1 违规等级划分

1. **轻微违规**
   - 代码风格不一致
   - 缺少部分注释
   - 命名不够清晰

2. **中等违规**
   - 缺少错误处理
   - 性能问题
   - 部分功能未实现

3. **严重违规**
   - 安全漏洞
   - 数据一致性问题
   - 核心功能错误

### 6.2 处理流程

1. **代码审查阶段发现**
   - 轻微违规：要求在合并前修复
   - 中等违规：要求修复并增加测试
   - 严重违规：拒绝合并，重新设计

2. **已合并代码发现**
   - 轻微违规：创建 issue，安排后续修复
   - 中等违规：创建高优先级 issue，尽快修复
   - 严重违规：立即创建 hotfix 分支修复

## 7. 工具配置脚本

### 7.1 开发环境初始化脚本

```bash
#!/bin/bash
# scripts/setup-dev.sh

echo "设置开发环境..."

# 后端环境
echo "设置后端环境..."
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
pip install pre-commit
cd ..

# 前端环境
echo "设置前端环境..."
cd frontend
npm install
cd ..

# 安装 pre-commit hooks
echo "安装 pre-commit hooks..."
pre-commit install

echo "开发环境设置完成！"
```

### 7.2 规范检查脚本

```bash
#!/bin/bash
# scripts/check-rules.sh

echo "检查项目规范..."

# 后端检查
echo "检查后端代码..."
cd backend
flake8 .
black --check .
mypy .
pytest
cd ..

# 前端检查
echo "检查前端代码..."
cd frontend
npm run lint
npm run type-check
npm run test
npm run build
cd ..

echo "规范检查完成！"
```

## 8. IDE 配置建议

### 8.1 VS Code 配置

```json
// .vscode/settings.json
{
  "python.defaultInterpreterPath": "./backend/venv/bin/python",
  "python.linting.enabled": true,
  "python.linting.flake8Enabled": true,
  "python.formatting.provider": "black",
  "editor.formatOnSave": true,
  "editor.codeActionsOnSave": {
    "source.organizeImports": true
  },
  "typescript.preferences.importModuleSpecifier": "relative",
  "eslint.workingDirectories": ["frontend"],
  "prettier.configPath": "frontend/.prettierrc"
}
```

### 8.2 推荐插件

- Python: Python, Pylance
- TypeScript/JavaScript: TypeScript Importer, ESLint, Prettier
- 通用: GitLens, Bracket Pair Colorizer, Indent Rainbow

---

**注意**: 规范的执行需要全团队的共同努力。定期回顾和更新这些机制，确保它们始终适应项目的发展需求。
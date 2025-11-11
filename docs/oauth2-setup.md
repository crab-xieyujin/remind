# Google OAuth2 配置指南

本指南将帮助您配置Google OAuth2，以便用户可以使用Google账号登录ReMind应用。

## 步骤1：创建Google OAuth2应用

1. 访问 [Google Cloud Console](https://console.cloud.google.com/)
2. 创建新项目或选择现有项目
3. 在左侧菜单中，转到 "API和服务" > "凭据"
4. 点击 "创建凭据" > "OAuth客户端ID"
5. 如果这是您第一次创建OAuth客户端ID，可能需要先配置"同意屏幕"
   - 选择"外部"（除非您是Google Workspace用户）
   - 填写应用名称、用户支持电子邮件地址和开发者联系信息
   - 添加范围（至少需要email和profile）
   - 添加测试用户（在开发阶段）
   - 保存并继续

## 步骤2：配置OAuth客户端ID

1. 在"创建OAuth客户端ID"页面：
   - 应用类型选择"Web应用"
   - 给应用命名（例如"ReMind Web App"）
   - 在"已授权的重定向URI"中添加：
     ```
     http://localhost:8000/api/v1/oauth2/callback/google
     ```
   - 点击"创建"

2. 创建成功后，您将获得：
   - 客户端ID
   - 客户端密钥

## 步骤3：更新环境变量

在 `backend/.env` 文件中，将以下占位符替换为您实际的凭据：

```env
# OAuth2 - Google配置
GOOGLE_OAUTH_CLIENT_ID=your-actual-google-client-id
GOOGLE_OAUTH_CLIENT_SECRET=your-actual-google-client-secret
GOOGLE_OAUTH_REDIRECT_URI=http://localhost:8000/api/v1/oauth2/callback/google
```

## 步骤4：重启后端服务

保存环境变量后，重启后端服务以使更改生效：

```bash
cd backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## 步骤5：测试Google登录

1. 访问登录页面：http://localhost:3000/auth
2. 点击"Google"登录按钮
3. 您将被重定向到Google登录页面
4. 登录并授权后，您将被重定向回应用并自动登录

## 生产环境配置

在生产环境中，您需要：

1. 更新重定向URI为您的生产域名：
   ```
   https://yourdomain.com/api/v1/oauth2/callback/google
   ```

2. 在Google Cloud Console中添加生产环境的重定向URI

3. 确保您的应用域名已在"同意屏幕"中添加

## 故障排除

### 问题1：redirect_uri_mismatch错误
- 确保在Google Cloud Console中配置的重定向URI与.env文件中的完全一致
- 检查是否有额外的斜杠或缺少斜杠

### 问题2：invalid_client错误
- 确保客户端ID和客户端密钥正确复制到.env文件
- 检查是否有额外的空格或特殊字符

### 问题3：access_denied错误
- 确保您的Google账号已添加为测试用户（在开发阶段）
- 检查OAuth同意屏幕是否已正确配置

## GitHub OAuth2配置

如果您也想配置GitHub OAuth2，可以参考以下步骤：

1. 访问 [GitHub开发者设置](https://github.com/settings/developers)
2. 点击"New OAuth App"
3. 填写应用信息：
   - Application name: ReMind
   - Homepage URL: http://localhost:3000
   - Authorization callback URL: http://localhost:8000/api/v1/oauth2/callback/github
4. 创建应用后，获取客户端ID和客户端密钥
5. 更新.env文件中的GitHub OAuth2配置

完成这些步骤后，用户就可以使用Google和GitHub账号登录ReMind应用了。
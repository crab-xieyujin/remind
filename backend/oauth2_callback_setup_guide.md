# OAuth2 回调URI配置指南

## 问题描述

OAuth2认证失败，出现"invalid_grant"错误，通常是由于回调URI不匹配导致的。

## 解决方案

### 1. 确认当前配置

后端已配置为使用以下回调URI：
- Google: `http://localhost:8000/oauth2_callback.html`
- GitHub: `http://localhost:8000/oauth2_callback.html`

### 2. Google Cloud Console 配置

1. 访问 [Google Cloud Console](https://console.cloud.google.com/)
2. 选择您的项目
3. 导航到 "APIs & Services" > "Credentials"
4. 找到您的OAuth 2.0客户端ID
5. 点击编辑按钮
6. 在 "Authorized redirect URIs" 部分添加：
   ```
   http://localhost:8000/oauth2_callback.html
   ```
7. 保存更改

### 3. GitHub Developer Settings 配置

1. 访问 [GitHub Developer Settings](https://github.com/settings/developers)
2. 点击 "OAuth Apps"
3. 找到您的应用或创建新应用
4. 在 "Authorization callback URL" 字段中设置：
   ```
   http://localhost:8000/oauth2_callback.html
   ```
5. 保存更改

### 4. 测试OAuth2流程

1. 确保后端服务器正在运行 (http://localhost:8000)
2. 在浏览器中访问: http://localhost:8000/oauth2_test.html
3. 点击 "Test GitHub OAuth2" 或 "Test Google OAuth2" 按钮
4. 按照提示完成认证流程

### 5. 常见问题

#### 问题1: "redirect_uri_mismatch" 错误
**解决方案**: 确保在Google/GitHub开发者控制台中设置的回调URI与后端配置完全一致，包括协议(http/https)、主机名、端口和路径。

#### 问题2: "invalid_grant" 错误
**解决方案**: 这通常表示授权码已过期或无效。请重新开始OAuth2流程。

#### 问题3: "Malformed auth code" 错误
**解决方案**: 检查回调处理逻辑，确保授权码正确传递给后端。

### 6. 验证配置

完成上述配置后，您可以通过以下方式验证：

1. 检查后端日志，确认没有回调URI相关的错误
2. 在浏览器开发者工具中检查网络请求，确保回调URI正确
3. 完成完整的OAuth2登录流程，确认能够成功获取用户信息

### 7. 生产环境配置

在生产环境中，请确保：

1. 使用HTTPS协议
2. 将回调URI更改为您的实际域名
3. 在Google/GitHub开发者控制台中更新生产环境的回调URI
4. 考虑添加额外的安全措施，如state参数验证

## 总结

OAuth2回调URI不匹配是导致认证失败的常见原因。确保在所有地方（后端配置、Google/GitHub开发者控制台）使用相同的回调URI是解决问题的关键。

当前配置已统一为 `http://localhost:8000/oauth2_callback.html`，请在相应的开发者控制台中更新此URI。
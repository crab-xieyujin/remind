# 解决 Google OAuth2 redirect_uri_mismatch 错误

## 问题描述
您遇到的错误：
```
错误 400：redirect_uri_mismatch 
您无法登录此应用，因为它不符合 Google 的 OAuth 2.0 政策的规定。 
如果您是此应用的开发者，请在 Google Cloud Console 中注册重定向 URI。 
请求详情： redirect_uri=http://localhost:8000/oauth2_callback.html flowName=GeneralOAuthFlow
```

这是一个典型的重定向URI不匹配错误，表示Google Cloud Console中注册的回调URI与我们的应用发送的不一致。

## 解决方案

### 1. 在Google Cloud Console中注册正确的重定向URI

1. 访问 [Google Cloud Console](https://console.cloud.google.com/)
2. 确保选择了正确的项目（您的项目ID应该包含在客户端ID中）
3. 导航到 "API和服务" > "凭据"
4. 找到您的OAuth 2.0客户端ID：`984563411021-uoajpgud0jkob958vqa80sod71grmocg.apps.googleusercontent.com`
5. 点击编辑按钮（铅笔图标）
6. 在 "已授权的重定向URI" 部分，点击 "+ 添加URI"
7. 输入以下URI：
   ```
   http://localhost:8000/oauth2_callback.html
   ```
8. 点击页面底部的"保存"按钮

### 2. 验证配置

完成上述步骤后，等待几分钟让配置生效，然后重新测试OAuth2流程。

### 3. 如果问题仍然存在

如果问题仍然存在，请尝试以下额外的解决方案：

#### 方案A：使用API端点作为回调URI

1. 修改`.env`文件中的Google OAuth2回调URI：
   ```
   GOOGLE_OAUTH_REDIRECT_URI=http://localhost:8000/api/v1/oauth2/callback/google
   ```

2. 在Google Cloud Console中添加这个URI：
   ```
   http://localhost:8000/api/v1/oauth2/callback/google
   ```

3. 重启后端服务器使更改生效

#### 方案B：检查Google OAuth2同意屏幕配置

1. 在Google Cloud Console中，导航到 "API和服务" > "OAuth同意屏幕"
2. 确保应用已发布（不是测试模式）
3. 确保添加了必要的范围（scope）

### 4. 测试步骤

1. 确保后端服务器正在运行：
   ```
   http://localhost:8000
   ```

2. 访问测试页面：
   ```
   http://localhost:8000/oauth2_test.html
   ```

3. 点击"Test Google OAuth2"按钮

4. 如果仍有问题，检查浏览器开发者工具的网络标签，查看实际发送的回调URI

### 5. 常见问题

#### 问题1：URI必须完全匹配
- 确保没有多余的斜杠
- 确保协议（http/https）一致
- 确保主机名和端口完全一致

#### 问题2：多个环境变量
- 确保没有其他环境变量覆盖了`.env`文件中的设置
- 检查是否有系统环境变量设置了不同的回调URI

#### 问题3：缓存问题
- 清除浏览器缓存和Cookie
- 尝试使用无痕/隐私模式

## 总结

Google OAuth2要求回调URI必须与在Google Cloud Console中注册的URI完全匹配。请确保：

1. 在Google Cloud Console中注册了`http://localhost:8000/oauth2_callback.html`
2. 等待几分钟让配置生效
3. 清除浏览器缓存后重试

如果问题仍然存在，可以考虑使用API端点作为回调URI（方案A），这样可能更稳定。
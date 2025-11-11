# 解决 Google OAuth2 redirect_uri_mismatch 错误 - 最终方案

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
   http://localhost:8000/api/v1/oauth2/callback/google
   ```
8. 点击页面底部的"保存"按钮

### 2. 在GitHub中注册正确的重定向URI

1. 访问 [GitHub开发者设置](https://github.com/settings/developers)
2. 点击 "OAuth Apps" 或 "New OAuth App"
3. 找到您的OAuth应用或创建新的应用
4. 在 "Authorization callback URL" 字段中输入：
   ```
   http://localhost:8000/api/v1/oauth2/callback/github
   ```
5. 点击"Update application"或"Register application"

### 3. 验证配置

完成上述步骤后，等待几分钟让配置生效，然后重新测试OAuth2流程。

### 4. 测试步骤

1. 确保后端服务器正在运行：
   ```
   http://localhost:8000
   ```

2. 访问测试页面：
   ```
   http://localhost:8000/oauth2_test.html
   ```

3. 点击"Test Google OAuth2"或"Test GitHub OAuth2"按钮

4. 如果仍有问题，检查浏览器开发者工具的网络标签，查看实际发送的回调URI

### 5. 验证回调URI配置

您可以运行以下脚本来验证回调URI配置：
```bash
cd D:\item\ReMind\backend
python test_oauth2_callback_uri.py
```

### 6. 常见问题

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

#### 问题4：配置未生效
- 等待几分钟让配置在Google/GitHub服务器上生效
- 重启后端服务器确保使用最新配置

## 技术细节

我们已经修改了OAuth2服务，使其使用API端点作为回调URI：

- Google回调URI：`http://localhost:8000/api/v1/oauth2/callback/google`
- GitHub回调URI：`http://localhost:8000/api/v1/oauth2/callback/github`

这种方式有以下优点：
1. 更稳定的回调处理
2. 不依赖静态HTML页面
3. 更好的错误处理
4. 支持直接重定向到前端应用

## 总结

Google OAuth2要求回调URI必须与在Google Cloud Console中注册的URI完全匹配。请确保：

1. 在Google Cloud Console中注册了`http://localhost:8000/api/v1/oauth2/callback/google`
2. 在GitHub中注册了`http://localhost:8000/api/v1/oauth2/callback/github`
3. 等待几分钟让配置生效
4. 清除浏览器缓存后重试

如果问题仍然存在，请检查：
1. 回调URI是否完全匹配（包括协议、主机名和端口）
2. 是否有其他环境变量覆盖了配置
3. 浏览器缓存是否已清除
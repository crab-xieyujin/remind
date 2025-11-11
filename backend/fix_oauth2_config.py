#!/usr/bin/env python3
"""
修复OAuth2回调URI配置问题
"""
import os
import sys

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.core.config import settings

def fix_oauth2_config():
    """修复OAuth2配置"""
    print("当前OAuth2配置:")
    print(f"Google OAuth2 Client ID: {settings.google_oauth_client_id}")
    print(f"Google OAuth2 Client Secret: {'已设置' if settings.google_oauth_client_secret else '未设置'}")
    print(f"Google OAuth2 Redirect URI: {settings.google_oauth_redirect_uri}")
    print(f"GitHub OAuth2 Client ID: {settings.github_oauth_client_id}")
    print(f"GitHub OAuth2 Client Secret: {'已设置' if settings.github_oauth_client_secret else '未设置'}")
    print(f"GitHub OAuth2 Redirect URI: {settings.github_oauth_redirect_uri}")
    print(f"Frontend Host: {settings.frontend_host}")
    print(f"Frontend Port: {settings.frontend_port}")
    
    # 修复配置
    print("\n修复建议:")
    print("1. 确保Google OAuth2回调URI与实际使用的一致")
    print("2. 确保GitHub OAuth2回调URI与实际使用的一致")
    print("3. 确保前端端口配置正确")
    
    # 创建正确的.env文件内容
    env_content = f"""# Application
APP_NAME=ReMind API
DEBUG=True

# Database
DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/remind

# Security
SECRET_KEY=your-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Frontend Configuration
FRONTEND_HOST=localhost
FRONTEND_PORT=3000

# OAuth2 - Google
GOOGLE_OAUTH_CLIENT_ID={settings.google_oauth_client_id or 'your-google-client-id'}
GOOGLE_OAUTH_CLIENT_SECRET={settings.google_oauth_client_secret or 'your-google-client-secret'}
GOOGLE_OAUTH_REDIRECT_URI=http://localhost:8000/oauth2_callback.html

# OAuth2 - GitHub
GITHUB_OAUTH_CLIENT_ID={settings.github_oauth_client_id or 'your-github-client-id'}
GITHUB_OAUTH_CLIENT_SECRET={settings.github_oauth_client_secret or 'your-github-client-secret'}
GITHUB_OAUTH_REDIRECT_URI=http://localhost:8000/oauth2_callback.html

# OpenAI
OPENAI_API_KEY={settings.openai_api_key or 'your-openai-api-key'}

# Redis
REDIS_URL=redis://localhost:6379/0

# Vector DB
CHROMA_PERSIST_DIRECTORY=./data/chroma

# File Storage
UPLOAD_DIR=./data/uploads
MAX_FILE_SIZE=10485760
"""
    
    print("\n创建修复后的.env文件...")
    with open('.env', 'w') as f:
        f.write(env_content)
    
    print("已创建.env文件，请检查OAuth2配置是否正确")
    print("特别是确保:")
    print("1. GOOGLE_OAUTH_CLIENT_ID 和 GOOGLE_OAUTH_CLIENT_SECRET 已正确设置")
    print("2. GITHUB_OAUTH_CLIENT_ID 和 GITHUB_OAUTH_CLIENT_SECRET 已正确设置")
    print("3. 回调URI设置为 http://localhost:8000/oauth2_callback.html")
    print("4. 在Google和GitHub的开发者控制台中也将回调URI设置为相同值")

if __name__ == "__main__":
    fix_oauth2_config()
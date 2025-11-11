#!/usr/bin/env python3
"""
验证OAuth2回调地址配置
"""
import asyncio
import os
import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from app.services.oauth2 import OAuth2Service
from app.core.config import settings

def main():
    print("=== OAuth2回调地址验证 ===\n")
    
    # 初始化OAuth2服务
    oauth2_service = OAuth2Service()
    
    # 检查Google配置
    print("1. Google OAuth2配置:")
    if "google" in oauth2_service.providers:
        google_provider = oauth2_service.providers["google"]
        print(f"   回调地址: {google_provider.redirect_uri}")
        print(f"   客户端ID: {google_provider.client_id[:10]}...")
        
        # 生成授权URL
        auth_url_data = oauth2_service.get_authorization_url("google")
        print(f"   授权URL包含回调地址: {google_provider.redirect_uri in auth_url_data['authorization_url']}")
    else:
        print("   未配置Google OAuth2")
    
    print()
    
    # 检查GitHub配置
    print("2. GitHub OAuth2配置:")
    if "github" in oauth2_service.providers:
        github_provider = oauth2_service.providers["github"]
        print(f"   回调地址: {github_provider.redirect_uri}")
        print(f"   客户端ID: {github_provider.client_id[:10]}...")
        
        # 生成授权URL
        auth_url_data = oauth2_service.get_authorization_url("github")
        print(f"   授权URL包含回调地址: {github_provider.redirect_uri in auth_url_data['authorization_url']}")
    else:
        print("   未配置GitHub OAuth2")
    
    print("\n=== 环境变量配置 ===")
    print(f"GOOGLE_OAUTH_REDIRECT_URI: {settings.google_oauth_redirect_uri}")
    print(f"GITHUB_OAUTH_REDIRECT_URI: {settings.github_oauth_redirect_uri}")
    
    print("\n=== 需要在OAuth提供商处注册的回调地址 ===")
    print("Google Cloud Console:")
    print("   http://localhost:8000/api/v1/oauth2/callback/google")
    print("\nGitHub OAuth App设置:")
    print("   http://localhost:8000/api/v1/oauth2/callback/github")
    
    print("\n=== 测试端点 ===")
    print("OAuth2提供商列表:")
    print("   http://localhost:8000/api/v1/oauth2/providers")
    print("\nOAuth2测试页面:")
    print("   http://localhost:8000/oauth2_test.html")

if __name__ == "__main__":
    main()
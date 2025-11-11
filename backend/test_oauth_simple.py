#!/usr/bin/env python3
"""
测试OAuth2流程的简化脚本
"""
import asyncio
import sys
from app.services.oauth2 import oauth2_service
from app.core.config import settings
from app.core.database import get_db
from app.models.user import User
from app.models.auth_account import AuthAccount
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import httpx

async def test_oauth2_flow():
    """测试OAuth2流程"""
    print("开始测试OAuth2流程...")
    
    # 1. 测试获取授权URL
    print("\n1. 测试获取授权URL...")
    try:
        google_auth = oauth2_service.get_authorization_url("google")
        print(f"Google授权URL生成成功")
        print(f"State: {google_auth['state']}")
        
        github_auth = oauth2_service.get_authorization_url("github")
        print(f"GitHub授权URL生成成功")
        print(f"State: {github_auth['state']}")
        
    except Exception as e:
        print(f"获取授权URL失败: {e}")
        import traceback
        traceback.print_exc()
        return
    
    # 2. 检查数据库连接
    print("\n2. 检查数据库连接...")
    try:
        async for db in get_db():
            # 检查用户表
            user_result = await db.execute(select(User))
            users = user_result.scalars().all()
            print(f"用户表中有 {len(users)} 条记录")
            
            # 检查认证账户表
            auth_result = await db.execute(select(AuthAccount))
            auth_accounts = auth_result.scalars().all()
            print(f"认证账户表中有 {len(auth_accounts)} 条记录")
            
            # 打印认证账户详情
            for account in auth_accounts:
                print(f"  - Provider: {account.provider}, User ID: {account.user_id}, Provider Account ID: {account.provider_account_id}")
            
            await db.close()
            break
            
    except Exception as e:
        print(f"数据库连接失败: {e}")
        import traceback
        traceback.print_exc()
        return
    
    # 3. 检查OAuth2提供商配置
    print("\n3. 检查OAuth2提供商配置...")
    try:
        providers = oauth2_service.get_available_providers()
        print(f"可用的OAuth2提供商: {[p['name'] for p in providers]}")
        
        # 检查配置
        print(f"Google OAuth2配置:")
        print(f"  Client ID: {settings.google_oauth_client_id[:20] if settings.google_oauth_client_id else 'None'}...")
        print(f"  Client Secret: {settings.google_oauth_client_secret[:20] if settings.google_oauth_client_secret else 'None'}...")
        print(f"  Redirect URI: {settings.google_oauth_redirect_uri}")
        
        print(f"\nGitHub OAuth2配置:")
        print(f"  Client ID: {settings.github_oauth_client_id[:20] if settings.github_oauth_client_id else 'None'}...")
        print(f"  Client Secret: {settings.github_oauth_client_secret[:20] if settings.github_oauth_client_secret else 'None'}...")
        print(f"  Redirect URI: {settings.github_oauth_redirect_uri}")
        
    except Exception as e:
        print(f"检查OAuth2提供商配置失败: {e}")
        import traceback
        traceback.print_exc()
    
    # 4. 测试模拟回调处理
    print("\n4. 测试模拟回调处理...")
    print("注意: 这需要真实的授权码，如果没有，将跳过此步骤")
    
    # 这里我们可以添加一个模拟的授权码测试
    # 但由于需要真实的授权码，我们只是打印提示信息
    print("要进行完整的OAuth2测试，请:")
    print("1. 访问 http://localhost:8000/oauth2_test.html")
    print("2. 点击测试按钮")
    print("3. 在弹出的窗口中完成授权")
    print("4. 查看结果")

if __name__ == "__main__":
    asyncio.run(test_oauth2_flow())
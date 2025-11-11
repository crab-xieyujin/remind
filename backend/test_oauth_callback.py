#!/usr/bin/env python3
"""
测试OAuth2回调处理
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
from app.schemas.auth_extended import OAuth2UserInfo
from datetime import datetime
import json
from unittest.mock import patch

async def test_oauth2_callback():
    """测试OAuth2回调处理"""
    print("开始测试OAuth2回调处理...")
    
    # 1. 检查数据库中的用户和认证账户
    print("\n1. 检查数据库中的用户和认证账户...")
    async for db in get_db():
        try:
            # 检查用户表
            user_result = await db.execute(select(User))
            users = user_result.scalars().all()
            print(f"用户表中有 {len(users)} 条记录")
            
            # 检查认证账户表
            auth_result = await db.execute(select(AuthAccount))
            auth_accounts = auth_result.scalars().all()
            print(f"认证账户表中有 {len(auth_accounts)} 条记录")
            
        except Exception as e:
            print(f"检查数据库失败: {e}")
            import traceback
            traceback.print_exc()
        finally:
            await db.close()
        break
    
    # 2. 测试模拟OAuth2回调处理
    print("\n2. 测试模拟OAuth2回调处理...")
    
    # 模拟Google用户信息
    mock_google_user_info = OAuth2UserInfo(
        id="112647021626079714508",  # 使用已存在的Google用户ID
        email="existing.google.user@gmail.com",
        name="Existing Google User",
        avatar_url="https://example.com/avatar.jpg",
        provider="google"
    )
    
    # 模拟GitHub用户信息
    mock_github_user_info = OAuth2UserInfo(
        id="203746097",  # 使用已存在的GitHub用户ID
        email="existing.github.user@gmail.com",
        name="Existing GitHub User",
        avatar_url="https://github.com/avatar.jpg",
        provider="github"
    )
    
    # 测试现有用户认证
    print("\n测试现有Google用户认证...")
    await test_callback(mock_google_user_info)
    
    print("\n测试现有GitHub用户认证...")
    await test_callback(mock_github_user_info)
    
    # 测试新用户认证
    print("\n测试新Google用户认证...")
    new_google_user_info = OAuth2UserInfo(
        id="9999999999",
        email="new.google.user2@gmail.com",
        name="New Google User 2",
        avatar_url="https://example.com/avatar2.jpg",
        provider="google"
    )
    await test_callback(new_google_user_info)

async def test_callback(user_info: OAuth2UserInfo):
    """测试OAuth2回调处理"""
    async for db in get_db():
        try:
            print(f"\n处理用户: {user_info.email} (Provider: {user_info.provider})")
            
            # 模拟OAuth2提供商的令牌交换和用户信息获取
            with patch.object(oauth2_service.providers[user_info.provider], 'exchange_code_for_token') as mock_exchange:
                with patch.object(oauth2_service.providers[user_info.provider], 'get_user_info') as mock_get_user:
                    # 模拟令牌交换返回
                    mock_exchange.return_value = {
                        'access_token': 'mock_access_token',
                        'refresh_token': 'mock_refresh_token',
                        'token_type': 'Bearer'
                    }
                    
                    # 模拟用户信息获取返回
                    mock_get_user.return_value = user_info
                    
                    # 模拟authenticate_user方法
                    auth_response = await oauth2_service.authenticate_user(
                        provider_name=user_info.provider,
                        code='mock_code',
                        state='mock_state',
                        db=db
                    )
                    
                    print(f"认证成功: User ID={auth_response.user_id}, Username={auth_response.username}")
                    print(f"认证方法: {auth_response.auth_method}")
                    print(f"是否新用户: {auth_response.is_new_user}")
            
        except Exception as e:
            print(f"测试回调处理失败: {e}")
            import traceback
            traceback.print_exc()
        finally:
            await db.close()
        break

async def test_oauth2_endpoints():
    """测试OAuth2端点"""
    print("\n3. 测试OAuth2端点...")
    
    # 测试获取授权URL
    print("\n测试获取授权URL...")
    try:
        google_auth_url = oauth2_service.get_authorization_url(
            provider_name="google",
            redirect_to="http://localhost:8000/oauth2_callback.html"
        )
        print(f"Google授权URL: {google_auth_url}")
        
        github_auth_url = oauth2_service.get_authorization_url(
            provider_name="github",
            redirect_to="http://localhost:8000/oauth2_callback.html"
        )
        print(f"GitHub授权URL: {github_auth_url}")
    except Exception as e:
        print(f"获取授权URL失败: {e}")
        import traceback
        traceback.print_exc()

async def main():
    """主函数"""
    await test_oauth2_callback()
    await test_oauth2_endpoints()

if __name__ == "__main__":
    asyncio.run(main())
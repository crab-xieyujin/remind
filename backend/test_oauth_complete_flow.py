#!/usr/bin/env python3
"""
完整的OAuth2流程测试，包括模拟前端交互
"""
import asyncio
import sys
import json
from app.services.oauth2 import oauth2_service
from app.core.config import settings
from app.core.database import get_db
from app.models.user import User
from app.models.auth_account import AuthAccount
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.schemas.auth_extended import OAuth2UserInfo
from datetime import datetime
from unittest.mock import patch, AsyncMock
import httpx
from fastapi import HTTPException

async def test_oauth2_complete_flow():
    """测试完整的OAuth2流程"""
    print("开始测试完整的OAuth2流程...")
    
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
    
    # 2. 测试获取授权URL
    print("\n2. 测试获取授权URL...")
    try:
        google_auth_data = oauth2_service.get_authorization_url(
            provider_name="google",
            redirect_to="http://localhost:8000/oauth2_callback.html"
        )
        print(f"Google授权URL: {google_auth_data['authorization_url']}")
        
        github_auth_data = oauth2_service.get_authorization_url(
            provider_name="github",
            redirect_to="http://localhost:8000/oauth2_callback.html"
        )
        print(f"GitHub授权URL: {github_auth_data['authorization_url']}")
    except Exception as e:
        print(f"获取授权URL失败: {e}")
        import traceback
        traceback.print_exc()
        return
    
    # 3. 模拟OAuth2回调处理
    print("\n3. 模拟OAuth2回调处理...")
    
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
    await test_callback(mock_google_user_info, google_auth_data['state'])
    
    print("\n测试现有GitHub用户认证...")
    await test_callback(mock_github_user_info, github_auth_data['state'])
    
    # 测试新用户认证
    print("\n测试新Google用户认证...")
    new_google_user_info = OAuth2UserInfo(
        id="99999999999",
        email="new.google.user3@gmail.com",
        name="New Google User 3",
        avatar_url="https://example.com/avatar3.jpg",
        provider="google"
    )
    await test_callback(new_google_user_info, google_auth_data['state'])

async def test_callback(user_info: OAuth2UserInfo, state: str):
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
                        state=state,
                        db=db
                    )
                    
                    print(f"认证成功: User ID={auth_response.user_id}, Username={auth_response.username}")
                    print(f"认证方法: {auth_response.auth_method}")
                    print(f"是否新用户: {auth_response.is_new_user}")
                    
                    # 检查JWT令牌
                    if auth_response.access_token:
                        print(f"JWT令牌生成成功: {auth_response.access_token[:20]}...")
                    else:
                        print("警告: JWT令牌为空")
            
        except Exception as e:
            print(f"测试回调处理失败: {e}")
            import traceback
            traceback.print_exc()
        finally:
            await db.close()
        break

async def test_oauth2_api_endpoints():
    """测试OAuth2 API端点"""
    print("\n4. 测试OAuth2 API端点...")
    
    # 模拟API调用
    print("\n模拟API调用 /api/v1/oauth2/authorize...")
    try:
        # 模拟POST请求到 /api/v1/oauth2/authorize
        authorize_data = {
            "provider": "google",
            "redirect_to": "http://localhost:8000/oauth2_callback.html"
        }
        
        # 模拟API响应
        response = oauth2_service.get_authorization_url(
            provider_name=authorize_data["provider"],
            redirect_to=authorize_data["redirect_to"]
        )
        
        print(f"API响应: {json.dumps(response, indent=2)}")
        
        # 模拟前端处理
        print("\n模拟前端处理...")
        print("1. 前端打开授权URL")
        print("2. 用户授权后，OAuth2提供商重定向到回调URL")
        print("3. 前端从回调URL中提取code和state")
        print("4. 前端发送code和state到 /api/v1/oauth2/callback")
        
        # 模拟回调处理
        print("\n模拟API调用 /api/v1/oauth2/callback...")
        callback_data = {
            "provider": "google",
            "code": "mock_authorization_code",
            "state": response["state"]
        }
        
        # 这里我们无法直接测试API端点，因为我们没有运行的服务器
        # 但我们可以测试服务层的逻辑
        print(f"回调数据: {json.dumps(callback_data, indent=2)}")
        
    except Exception as e:
        print(f"测试API端点失败: {e}")
        import traceback
        traceback.print_exc()

async def test_oauth2_flow_with_real_tokens():
    """测试OAuth2流程中的令牌处理"""
    print("\n5. 测试OAuth2流程中的令牌处理...")
    
    # 模拟真实的令牌数据
    mock_token_data = {
        'access_token': 'ya29.a0AfH6SMCexample_access_token',
        'refresh_token': '1//0example_refresh_token',
        'token_type': 'Bearer',
        'expires_in': 3600
    }
    
    # 模拟真实的用户信息
    mock_user_info = OAuth2UserInfo(
        id="112647021626079714508",
        email="test.user@gmail.com",
        name="Test User",
        avatar_url="https://lh3.googleusercontent.com/avatar.jpg",
        provider="google"
    )
    
    print(f"模拟令牌数据: {json.dumps(mock_token_data, indent=2)}")
    print(f"模拟用户信息: {json.dumps(mock_user_info.model_dump(), indent=2)}")
    
    # 测试令牌过期时间计算
    from datetime import datetime, timedelta
    expires_in = mock_token_data.get('expires_in')
    token_expires_at = None
    if expires_in:
        token_expires_at = datetime.utcnow() + timedelta(seconds=expires_in)
        print(f"令牌过期时间: {token_expires_at}")
    
    # 测试数据库存储
    async for db in get_db():
        try:
            # 查找现有的认证账户
            result = await db.execute(
                select(AuthAccount).where(
                    AuthAccount.provider == mock_user_info.provider,
                    AuthAccount.provider_account_id == mock_user_info.id
                )
            )
            auth_account = result.scalar_one_or_none()
            
            if auth_account:
                print(f"找到现有认证账户: ID={auth_account.id}")
                
                # 更新令牌信息
                auth_account.access_token = mock_token_data['access_token']
                auth_account.refresh_token = mock_token_data['refresh_token']
                auth_account.token_expires_at = token_expires_at
                auth_account.updated_at = datetime.utcnow()
                
                print("更新令牌信息成功")
            else:
                print("未找到现有认证账户")
            
            await db.commit()
            print("提交事务成功")
            
        except Exception as e:
            print(f"测试令牌处理失败: {e}")
            import traceback
            traceback.print_exc()
            await db.rollback()
        finally:
            await db.close()
        break

async def main():
    """主函数"""
    await test_oauth2_complete_flow()
    await test_oauth2_api_endpoints()
    await test_oauth2_flow_with_real_tokens()
    
    print("\nOAuth2流程测试完成!")
    print("\n要测试完整的OAuth2流程，请:")
    print("1. 启动后端服务器: uvicorn app.main:app --reload")
    print("2. 打开浏览器访问: http://localhost:8000/oauth2_test.html")
    print("3. 点击测试按钮，按照提示完成OAuth2认证")

if __name__ == "__main__":
    asyncio.run(main())
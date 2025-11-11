#!/usr/bin/env python3
"""
最终OAuth2流程验证脚本
"""
import asyncio
import sys
import httpx
import json
from app.services.oauth2 import oauth2_service
from app.core.config import settings
from app.core.database import get_db
from app.models.user import User
from app.models.auth_account import AuthAccount
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

async def test_oauth2_endpoints():
    """测试OAuth2 API端点"""
    print("开始测试OAuth2 API端点...")
    
    # 测试获取OAuth2提供商列表
    print("\n1. 测试获取OAuth2提供商列表...")
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get("http://localhost:8000/api/v1/oauth2/providers")
            if response.status_code == 200:
                providers = response.json()
                print(f"可用的OAuth2提供商: {providers}")
            else:
                print(f"获取OAuth2提供商列表失败: {response.status_code}")
                print(f"响应内容: {response.text}")
    except Exception as e:
        print(f"请求失败: {e}")
    
    # 测试获取授权URL
    print("\n2. 测试获取授权URL...")
    try:
        async with httpx.AsyncClient() as client:
            # 测试Google授权URL
            response = await client.post(
                "http://localhost:8000/api/v1/oauth2/authorize",
                json={
                    "provider": "google",
                    "redirect_to": "http://localhost:8000/oauth2_callback.html"
                }
            )
            if response.status_code == 200:
                auth_data = response.json()
                print(f"Google授权URL获取成功")
                print(f"状态: {auth_data.get('state', 'N/A')}")
            else:
                print(f"获取Google授权URL失败: {response.status_code}")
                print(f"响应内容: {response.text}")
            
            # 测试GitHub授权URL
            response = await client.post(
                "http://localhost:8000/api/v1/oauth2/authorize",
                json={
                    "provider": "github",
                    "redirect_to": "http://localhost:8000/oauth2_callback.html"
                }
            )
            if response.status_code == 200:
                auth_data = response.json()
                print(f"GitHub授权URL获取成功")
                print(f"状态: {auth_data.get('state', 'N/A')}")
            else:
                print(f"获取GitHub授权URL失败: {response.status_code}")
                print(f"响应内容: {response.text}")
    except Exception as e:
        print(f"请求失败: {e}")

async def test_database_state():
    """测试数据库状态"""
    print("\n3. 测试数据库状态...")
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
            
            # 打印认证账户详情
            for account in auth_accounts:
                print(f"  - Provider: {account.provider}, User ID: {account.user_id}, Provider Account ID: {account.provider_account_id}")
                
                # 获取关联的用户
                user_result = await db.execute(
                    select(User).where(User.id == account.user_id)
                )
                user = user_result.scalar_one()
                print(f"    关联用户: {user.username} ({user.email})")
                
        except Exception as e:
            print(f"检查数据库失败: {e}")
            import traceback
            traceback.print_exc()
        finally:
            await db.close()
        break

async def test_oauth2_service():
    """测试OAuth2服务"""
    print("\n4. 测试OAuth2服务...")
    
    # 检查OAuth2提供商
    print(f"可用的OAuth2提供商: {list(oauth2_service.providers.keys())}")
    
    # 测试获取授权URL
    try:
        google_auth_data = oauth2_service.get_authorization_url(
            provider_name="google",
            redirect_to="http://localhost:8000/oauth2_callback.html"
        )
        print(f"Google授权URL生成成功")
        
        github_auth_data = oauth2_service.get_authorization_url(
            provider_name="github",
            redirect_to="http://localhost:8000/oauth2_callback.html"
        )
        print(f"GitHub授权URL生成成功")
    except Exception as e:
        print(f"生成授权URL失败: {e}")
        import traceback
        traceback.print_exc()

async def main():
    """主函数"""
    print("OAuth2流程验证开始...")
    
    # 测试OAuth2服务
    await test_oauth2_service()
    
    # 测试数据库状态
    await test_database_state()
    
    # 测试OAuth2 API端点
    await test_oauth2_endpoints()
    
    print("\nOAuth2流程验证完成!")
    print("\n要进行实际的OAuth2登录测试，请:")
    print("1. 在浏览器中打开: http://localhost:8000/oauth2_test.html")
    print("2. 点击测试按钮，按照提示完成OAuth2认证")
    print("3. 查看认证结果")

if __name__ == "__main__":
    asyncio.run(main())
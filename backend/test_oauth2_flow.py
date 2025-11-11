#!/usr/bin/env python3
"""
测试OAuth2流程的脚本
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

async def test_oauth2_flow():
    """测试OAuth2流程"""
    print("开始测试OAuth2流程...")
    
    # 1. 测试获取授权URL
    print("\n1. 测试获取授权URL...")
    try:
        google_auth = oauth2_service.get_authorization_url("google")
        print(f"Google授权URL: {google_auth['authorization_url']}")
        print(f"State: {google_auth['state']}")
    except Exception as e:
        print(f"获取Google授权URL失败: {e}")
        return
    
    try:
        github_auth = oauth2_service.get_authorization_url("github")
        print(f"GitHub授权URL: {github_auth['authorization_url']}")
        print(f"State: {github_auth['state']}")
    except Exception as e:
        print(f"获取GitHub授权URL失败: {e}")
        return
    
    # 2. 测试数据库连接
    print("\n2. 测试数据库连接...")
    async for db in get_db():
        try:
            # 检查用户表
            result = await db.execute(select(User))
            users = result.scalars().all()
            print(f"用户数量: {len(users)}")
            
            # 检查认证账户表
            result = await db.execute(select(AuthAccount))
            auth_accounts = result.scalars().all()
            print(f"认证账户数量: {len(auth_accounts)}")
            
            # 打印认证账户详情
            for auth in auth_accounts:
                print(f"认证账户: 用户ID={auth.user_id}, 提供商={auth.provider}, 提供商账户ID={auth.provider_account_id}")
                
        except Exception as e:
            print(f"数据库操作失败: {e}")
            return
        finally:
            await db.close()
        break
    
    # 3. 测试OAuth2提供商初始化
    print("\n3. 测试OAuth2提供商初始化...")
    providers = oauth2_service.get_available_providers()
    print(f"可用的OAuth2提供商: {providers}")
    
    print("\nOAuth2流程测试完成!")

if __name__ == "__main__":
    asyncio.run(test_oauth2_flow())
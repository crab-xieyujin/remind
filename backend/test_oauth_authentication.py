#!/usr/bin/env python3
"""
测试OAuth2认证流程中的问题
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

async def test_oauth2_authentication_flow():
    """测试OAuth2认证流程"""
    print("开始测试OAuth2认证流程...")
    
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
    
    # 2. 测试模拟OAuth2认证流程
    print("\n2. 测试模拟OAuth2认证流程...")
    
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
    await test_authentication(mock_google_user_info)
    
    print("\n测试现有GitHub用户认证...")
    await test_authentication(mock_github_user_info)
    
    # 测试新用户认证
    print("\n测试新Google用户认证...")
    new_google_user_info = OAuth2UserInfo(
        id="999999999",
        email="new.google.user@gmail.com",
        name="New Google User",
        avatar_url="https://example.com/avatar.jpg",
        provider="google"
    )
    await test_authentication(new_google_user_info)

async def test_authentication(user_info: OAuth2UserInfo):
    """测试OAuth2认证"""
    async for db in get_db():
        try:
            print(f"\n处理用户: {user_info.email} (Provider: {user_info.provider})")
            
            # 1. 查找现有的认证账户
            auth_result = await db.execute(
                select(AuthAccount).where(
                    AuthAccount.provider == user_info.provider,
                    AuthAccount.provider_account_id == user_info.id
                )
            )
            auth_account = auth_result.scalar_one_or_none()
            
            is_new_user = False
            
            if auth_account:
                print(f"找到现有认证账户: ID={auth_account.id}")
                
                # 更新令牌信息
                auth_account.access_token = "new_mock_access_token"
                auth_account.refresh_token = "new_mock_refresh_token"
                auth_account.updated_at = datetime.utcnow()
                
                # 获取用户
                user_result = await db.execute(
                    select(User).where(User.id == auth_account.user_id)
                )
                user = user_result.scalar_one()
                
                print(f"找到现有用户: ID={user.id}, Username={user.username}")
                
            else:
                print(f"未找到认证账户，将创建新用户和认证账户")
                
                # 检查是否有用户已经使用此邮箱注册
                user_result = await db.execute(
                    select(User).where(User.email == user_info.email)
                )
                user = user_result.scalar_one_or_none()
                
                if not user:
                    # 创建新用户
                    user = User(
                        username=user_info.email.split("@")[0],  # 使用邮箱前缀作为用户名
                        email=user_info.email,
                        full_name=user_info.name,
                        hashed_password="",  # OAuth用户没有密码
                        is_active=True
                    )
                    db.add(user)
                    await db.flush()  # 获取用户ID
                    is_new_user = True
                    print(f"创建新用户: ID={user.id}, Username={user.username}")
                else:
                    print(f"找到现有用户: ID={user.id}, Username={user.username}")
                
                # 创建认证账户
                auth_account = AuthAccount(
                    user_id=user.id,
                    provider=user_info.provider,
                    provider_account_id=user_info.id,
                    provider_data=user_info.model_dump_json(),
                    access_token="mock_access_token",
                    refresh_token="mock_refresh_token",
                    is_active=True
                )
                db.add(auth_account)
                print(f"创建新认证账户: Provider={auth_account.provider}, User ID={auth_account.user_id}")
            
            await db.commit()
            print("提交事务成功")
            
            # 模拟JWT令牌创建
            from app.services.auth import create_access_token
            jwt_token = create_access_token(data={"sub": user.username})
            print(f"创建JWT令牌成功: {jwt_token[:20]}...")
            
            # 模拟返回UserAuthResponse
            from app.schemas.auth_extended import UserAuthResponse
            auth_response = UserAuthResponse(
                access_token=jwt_token,
                token_type="bearer",
                user_id=user.id,
                username=user.username,
                email=user.email,
                auth_method=user_info.provider,
                is_new_user=is_new_user
            )
            
            print(f"认证成功: User ID={auth_response.user_id}, Is New User={auth_response.is_new_user}")
            
        except Exception as e:
            print(f"测试认证失败: {e}")
            import traceback
            traceback.print_exc()
            await db.rollback()
        finally:
            await db.close()
        break

async def main():
    """主函数"""
    await test_oauth2_authentication_flow()

if __name__ == "__main__":
    asyncio.run(main())
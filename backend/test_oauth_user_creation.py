#!/usr/bin/env python3
"""
测试OAuth2完整流程的脚本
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

async def test_oauth2_user_creation():
    """测试OAuth2用户创建流程"""
    print("开始测试OAuth2用户创建流程...")
    
    # 模拟用户信息
    mock_google_user_info = OAuth2UserInfo(
        id="123456789",
        email="test@example.com",
        name="Test User",
        avatar_url="https://example.com/avatar.jpg",
        provider="google"
    )
    
    mock_github_user_info = OAuth2UserInfo(
        id="987654321",
        email="github@example.com",
        name="GitHub User",
        avatar_url="https://github.com/avatar.jpg",
        provider="github"
    )
    
    # 测试Google用户创建
    print("\n1. 测试Google用户创建...")
    await test_user_creation(mock_google_user_info)
    
    # 测试GitHub用户创建
    print("\n2. 测试GitHub用户创建...")
    await test_user_creation(mock_github_user_info)

async def test_user_creation(user_info: OAuth2UserInfo):
    """测试用户创建"""
    async for db in get_db():
        try:
            # 检查用户是否已存在
            user_result = await db.execute(
                select(User).where(User.email == user_info.email)
            )
            existing_user = user_result.scalar_one_or_none()
            
            if existing_user:
                print(f"用户 {user_info.email} 已存在，ID: {existing_user.id}")
            else:
                print(f"用户 {user_info.email} 不存在，将创建新用户")
                
                # 创建新用户
                new_user = User(
                    username=user_info.email.split("@")[0],  # 使用邮箱前缀作为用户名
                    email=user_info.email,
                    full_name=user_info.name,
                    hashed_password="",  # OAuth用户没有密码
                    is_active=True
                )
                db.add(new_user)
                await db.flush()  # 获取用户ID
                print(f"创建新用户成功，ID: {new_user.id}")
                
                # 检查认证账户是否已存在
                auth_result = await db.execute(
                    select(AuthAccount).where(
                        AuthAccount.provider == user_info.provider,
                        AuthAccount.provider_account_id == user_info.id
                    )
                )
                existing_auth = auth_result.scalar_one_or_none()
                
                if existing_auth:
                    print(f"认证账户已存在，Provider: {existing_auth.provider}, User ID: {existing_auth.user_id}")
                else:
                    print(f"认证账户不存在，将创建新认证账户")
                    
                    # 创建认证账户
                    new_auth = AuthAccount(
                        user_id=new_user.id,
                        provider=user_info.provider,
                        provider_account_id=user_info.id,
                        provider_data=user_info.model_dump_json(),
                        access_token="mock_access_token",
                        refresh_token="mock_refresh_token",
                        is_active=True
                    )
                    db.add(new_auth)
                    print(f"创建新认证账户成功，Provider: {new_auth.provider}, User ID: {new_auth.user_id}")
                
                await db.commit()
                print("提交事务成功")
                
        except Exception as e:
            print(f"测试用户创建失败: {e}")
            import traceback
            traceback.print_exc()
            await db.rollback()
        finally:
            await db.close()
        break

async def test_oauth2_existing_user():
    """测试OAuth2现有用户登录"""
    print("\n开始测试OAuth2现有用户登录...")
    
    # 获取数据库中的第一个用户
    async for db in get_db():
        try:
            # 获取第一个认证账户
            auth_result = await db.execute(select(AuthAccount).limit(1))
            auth_account = auth_result.scalar_one_or_none()
            
            if not auth_account:
                print("没有找到认证账户")
                return
                
            print(f"找到认证账户: Provider: {auth_account.provider}, User ID: {auth_account.user_id}")
            
            # 获取关联的用户
            user_result = await db.execute(
                select(User).where(User.id == auth_account.user_id)
            )
            user = user_result.scalar_one()
            
            print(f"关联用户: ID: {user.id}, Username: {user.username}, Email: {user.email}")
            
            # 模拟OAuth2登录流程
            print("\n模拟OAuth2登录流程...")
            
            # 1. 查找认证账户
            auth_result = await db.execute(
                select(AuthAccount).where(
                    AuthAccount.provider == auth_account.provider,
                    AuthAccount.provider_account_id == auth_account.provider_account_id
                )
            )
            found_auth = auth_result.scalar_one()
            
            print(f"找到认证账户: ID: {found_auth.id}")
            
            # 2. 获取用户
            user_result = await db.execute(
                select(User).where(User.id == found_auth.user_id)
            )
            found_user = user_result.scalar_one()
            
            print(f"找到用户: ID: {found_user.id}, Username: {found_user.username}")
            
            # 3. 更新令牌信息（模拟）
            found_auth.access_token = "new_mock_access_token"
            found_auth.updated_at = datetime.utcnow()
            await db.commit()
            
            print("更新令牌信息成功")
            
        except Exception as e:
            print(f"测试OAuth2现有用户登录失败: {e}")
            import traceback
            traceback.print_exc()
        finally:
            await db.close()
        break

async def main():
    """主函数"""
    print("OAuth2用户创建和登录测试")
    print("1. 测试用户创建")
    print("2. 测试现有用户登录")
    print("3. 退出")
    
    choice = input("\n请选择测试项目(1/2/3): ").strip()
    
    if choice == "1":
        await test_oauth2_user_creation()
    elif choice == "2":
        await test_oauth2_existing_user()
    else:
        print("退出测试")

if __name__ == "__main__":
    from datetime import datetime
    asyncio.run(main())
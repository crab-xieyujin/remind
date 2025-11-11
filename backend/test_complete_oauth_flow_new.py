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

async def test_oauth2_complete_flow():
    """测试OAuth2完整流程"""
    print("开始测试OAuth2完整流程...")
    
    # 1. 获取授权URL
    print("\n1. 获取授权URL...")
    try:
        google_auth = oauth2_service.get_authorization_url("google")
        print(f"请访问以下URL进行Google授权:")
        print(google_auth['authorization_url'])
        print(f"State: {google_auth['state']}")
        
        # 等待用户输入授权码
        code = input("\n请输入授权码(或按Enter跳过): ").strip()
        if not code:
            print("跳过测试")
            return
            
        # 2. 处理回调
        print("\n2. 处理OAuth2回调...")
        async for db in get_db():
            try:
                auth_response = await oauth2_service.authenticate_user(
                    provider_name="google",
                    code=code,
                    state=google_auth['state'],
                    db=db
                )
                
                print(f"认证成功!")
                print(f"用户ID: {auth_response.user_id}")
                print(f"用户名: {auth_response.username}")
                print(f"邮箱: {auth_response.email}")
                print(f"认证方法: {auth_response.auth_method}")
                print(f"是否新用户: {auth_response.is_new_user}")
                print(f"访问令牌: {auth_response.access_token[:20]}...")
                
            except Exception as e:
                print(f"OAuth2认证失败: {e}")
                import traceback
                traceback.print_exc()
            finally:
                await db.close()
            break
                
    except Exception as e:
        print(f"获取授权URL失败: {e}")
        import traceback
        traceback.print_exc()

async def test_github_oauth2():
    """测试GitHub OAuth2"""
    print("\n开始测试GitHub OAuth2...")
    
    # 1. 获取授权URL
    print("\n1. 获取GitHub授权URL...")
    try:
        github_auth = oauth2_service.get_authorization_url("github")
        print(f"请访问以下URL进行GitHub授权:")
        print(github_auth['authorization_url'])
        print(f"State: {github_auth['state']}")
        
        # 等待用户输入授权码
        code = input("\n请输入授权码(或按Enter跳过): ").strip()
        if not code:
            print("跳过测试")
            return
            
        # 2. 处理回调
        print("\n2. 处理GitHub OAuth2回调...")
        async for db in get_db():
            try:
                auth_response = await oauth2_service.authenticate_user(
                    provider_name="github",
                    code=code,
                    state=github_auth['state'],
                    db=db
                )
                
                print(f"GitHub认证成功!")
                print(f"用户ID: {auth_response.user_id}")
                print(f"用户名: {auth_response.username}")
                print(f"邮箱: {auth_response.email}")
                print(f"认证方法: {auth_response.auth_method}")
                print(f"是否新用户: {auth_response.is_new_user}")
                print(f"访问令牌: {auth_response.access_token[:20]}...")
                
            except Exception as e:
                print(f"GitHub OAuth2认证失败: {e}")
                import traceback
                traceback.print_exc()
            finally:
                await db.close()
            break
                
    except Exception as e:
        print(f"获取GitHub授权URL失败: {e}")
        import traceback
        traceback.print_exc()

async def main():
    """主函数"""
    print("OAuth2完整流程测试")
    print("1. Google OAuth2")
    print("2. GitHub OAuth2")
    print("3. 退出")
    
    choice = input("\n请选择测试项目(1/2/3): ").strip()
    
    if choice == "1":
        await test_oauth2_complete_flow()
    elif choice == "2":
        await test_github_oauth2()
    else:
        print("退出测试")

if __name__ == "__main__":
    asyncio.run(main())
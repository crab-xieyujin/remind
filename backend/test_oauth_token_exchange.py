#!/usr/bin/env python3
"""
测试OAuth2令牌交换过程的脚本
"""
import asyncio
import sys
from app.services.oauth2 import oauth2_service, GoogleOAuth2Provider, GitHubOAuth2Provider
from app.core.config import settings
from app.core.database import get_db
from app.models.user import User
from app.models.auth_account import AuthAccount
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import httpx

async def test_google_token_exchange():
    """测试Google令牌交换过程"""
    print("开始测试Google令牌交换过程...")
    
    # 创建Google OAuth2提供商实例
    google_provider = GoogleOAuth2Provider(
        client_id=settings.google_oauth_client_id,
        client_secret=settings.google_oauth_client_secret,
        redirect_uri=settings.google_oauth_redirect_uri
    )
    
    # 1. 获取授权URL
    print("\n1. 获取Google授权URL...")
    try:
        auth_url = google_provider.get_authorization_url()
        print(f"请访问以下URL进行Google授权:")
        print(auth_url)
        
        # 等待用户输入授权码
        code = input("\n请输入授权码(或按Enter跳过): ").strip()
        if not code:
            print("跳过测试")
            return
            
        # 2. 测试令牌交换
        print("\n2. 测试令牌交换...")
        try:
            token_data = await google_provider.exchange_code_for_token(code)
            print("令牌交换成功!")
            print(f"访问令牌: {token_data.get('access_token', '')[:20]}...")
            print(f"刷新令牌: {token_data.get('refresh_token', '')[:20] if token_data.get('refresh_token') else 'None'}...")
            print(f"令牌类型: {token_data.get('token_type')}")
            print(f"过期时间(秒): {token_data.get('expires_in')}")
            
            # 3. 测试获取用户信息
            print("\n3. 测试获取用户信息...")
            try:
                user_info = await google_provider.get_user_info(token_data.get('access_token'))
                print("获取用户信息成功!")
                print(f"用户ID: {user_info.id}")
                print(f"邮箱: {user_info.email}")
                print(f"姓名: {user_info.name}")
                print(f"头像URL: {user_info.avatar_url}")
                
                # 4. 测试数据库操作
                print("\n4. 测试数据库操作...")
                async for db in get_db():
                    try:
                        # 查找现有认证账户
                        result = await db.execute(
                            select(AuthAccount).where(
                                AuthAccount.provider == "google",
                                AuthAccount.provider_account_id == user_info.id
                            )
                        )
                        auth_account = result.scalar_one_or_none()
                        
                        if auth_account:
                            print(f"找到现有认证账户: ID={auth_account.id}")
                            # 更新令牌信息
                            auth_account.access_token = token_data.get('access_token')
                            auth_account.refresh_token = token_data.get('refresh_token')
                            await db.commit()
                            print("更新令牌信息成功")
                        else:
                            print("未找到现有认证账户，将创建新用户和认证账户")
                            # 这里应该创建新用户，但为了测试，我们只打印信息
                            print(f"将创建用户: {user_info.email}")
                            print(f"将创建认证账户: provider=google, provider_account_id={user_info.id}")
                        
                    except Exception as e:
                        print(f"数据库操作失败: {e}")
                        import traceback
                        traceback.print_exc()
                    finally:
                        await db.close()
                    break
                
            except Exception as e:
                print(f"获取用户信息失败: {e}")
                import traceback
                traceback.print_exc()
                
        except Exception as e:
            print(f"令牌交换失败: {e}")
            import traceback
            traceback.print_exc()
            
    except Exception as e:
        print(f"获取授权URL失败: {e}")
        import traceback
        traceback.print_exc()

async def test_github_token_exchange():
    """测试GitHub令牌交换过程"""
    print("\n开始测试GitHub令牌交换过程...")
    
    # 创建GitHub OAuth2提供商实例
    github_provider = GitHubOAuth2Provider(
        client_id=settings.github_oauth_client_id,
        client_secret=settings.github_oauth_client_secret,
        redirect_uri=settings.github_oauth_redirect_uri
    )
    
    # 1. 获取授权URL
    print("\n1. 获取GitHub授权URL...")
    try:
        auth_url = github_provider.get_authorization_url()
        print(f"请访问以下URL进行GitHub授权:")
        print(auth_url)
        
        # 等待用户输入授权码
        code = input("\n请输入授权码(或按Enter跳过): ").strip()
        if not code:
            print("跳过测试")
            return
            
        # 2. 测试令牌交换
        print("\n2. 测试令牌交换...")
        try:
            token_data = await github_provider.exchange_code_for_token(code)
            print("令牌交换成功!")
            print(f"访问令牌: {token_data.get('access_token', '')[:20]}...")
            print(f"令牌类型: {token_data.get('token_type')}")
            print(f"作用域: {token_data.get('scope')}")
            
            # 3. 测试获取用户信息
            print("\n3. 测试获取用户信息...")
            try:
                user_info = await github_provider.get_user_info(token_data.get('access_token'))
                print("获取用户信息成功!")
                print(f"用户ID: {user_info.id}")
                print(f"邮箱: {user_info.email}")
                print(f"姓名: {user_info.name}")
                print(f"头像URL: {user_info.avatar_url}")
                
                # 4. 测试数据库操作
                print("\n4. 测试数据库操作...")
                async for db in get_db():
                    try:
                        # 查找现有认证账户
                        result = await db.execute(
                            select(AuthAccount).where(
                                AuthAccount.provider == "github",
                                AuthAccount.provider_account_id == user_info.id
                            )
                        )
                        auth_account = result.scalar_one_or_none()
                        
                        if auth_account:
                            print(f"找到现有认证账户: ID={auth_account.id}")
                            # 更新令牌信息
                            auth_account.access_token = token_data.get('access_token')
                            await db.commit()
                            print("更新令牌信息成功")
                        else:
                            print("未找到现有认证账户，将创建新用户和认证账户")
                            # 这里应该创建新用户，但为了测试，我们只打印信息
                            print(f"将创建用户: {user_info.email}")
                            print(f"将创建认证账户: provider=github, provider_account_id={user_info.id}")
                        
                    except Exception as e:
                        print(f"数据库操作失败: {e}")
                        import traceback
                        traceback.print_exc()
                    finally:
                        await db.close()
                    break
                
            except Exception as e:
                print(f"获取用户信息失败: {e}")
                import traceback
                traceback.print_exc()
                
        except Exception as e:
            print(f"令牌交换失败: {e}")
            import traceback
            traceback.print_exc()
            
    except Exception as e:
        print(f"获取授权URL失败: {e}")
        import traceback
        traceback.print_exc()

async def main():
    """主函数"""
    print("OAuth2令牌交换测试")
    print("1. Google OAuth2")
    print("2. GitHub OAuth2")
    print("3. 退出")
    
    choice = input("\n请选择测试项目(1/2/3): ").strip()
    
    if choice == "1":
        await test_google_token_exchange()
    elif choice == "2":
        await test_github_token_exchange()
    else:
        print("退出测试")

if __name__ == "__main__":
    asyncio.run(main())
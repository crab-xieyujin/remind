#!/usr/bin/env python3
"""
OAuth2流程调试脚本
用于诊断OAuth2流程中的问题
"""

import asyncio
import httpx
import json
import sys
import webbrowser
from urllib.parse import urlparse, parse_qs

# API基础URL
API_BASE_URL = "http://localhost:8000/api/v1"

async def test_oauth_flow():
    """测试OAuth2流程"""
    print("=== OAuth2流程调试 ===\n")
    
    # 1. 获取授权URL
    print("1. 获取Google OAuth2授权URL...")
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                f"{API_BASE_URL}/oauth2/authorize",
                json={"provider": "google"}
            )
            
            if response.status_code != 200:
                print(f"获取授权URL失败: {response.status_code}")
                print(f"错误详情: {response.text}")
                return False
                
            data = response.json()
            auth_url = data.get("authorization_url")
            state = data.get("state")
            
            print(f"授权URL: {auth_url}")
            print(f"状态参数: {state}")
            
            # 解析授权URL中的参数
            parsed_url = urlparse(auth_url)
            params = parse_qs(parsed_url.query)
            redirect_uri = params.get("redirect_uri", [None])[0]
            
            print(f"重定向URI: {redirect_uri}")
            
        except Exception as e:
            print(f"获取授权URL时发生异常: {e}")
            return False
    
    # 2. 询问用户是否在浏览器中打开授权URL
    print("\n2. 请在浏览器中打开上述授权URL，完成授权流程")
    print("   授权完成后，浏览器将重定向到回调页面")
    print("   请从浏览器地址栏中复制完整的回调URL")
    
    try:
        webbrowser.open(auth_url)
    except:
        print("无法自动打开浏览器，请手动复制URL到浏览器")
    
    # 3. 获取回调URL
    callback_url = input("\n请输入回调URL: ").strip()
    
    if not callback_url:
        print("未提供回调URL，测试终止")
        return False
    
    # 4. 解析回调URL
    print("\n3. 解析回调URL...")
    try:
        parsed_callback = urlparse(callback_url)
        callback_params = parse_qs(parsed_callback.query)
        
        provider = callback_params.get("provider", [None])[0]
        code = callback_params.get("code", [None])[0]
        state = callback_params.get("state", [None])[0]
        error = callback_params.get("error", [None])[0]
        
        print(f"提供商: {provider}")
        print(f"授权码: {code}")
        print(f"状态参数: {state}")
        print(f"错误信息: {error}")
        
        if error:
            print(f"授权过程中发生错误: {error}")
            return False
            
        if not provider or not code:
            print("回调URL中缺少必要参数")
            return False
            
    except Exception as e:
        print(f"解析回调URL时发生异常: {e}")
        return False
    
    # 5. 测试后端回调端点
    print("\n4. 测试后端OAuth2回调端点...")
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                f"{API_BASE_URL}/oauth2/callback",
                json={"provider": provider, "code": code}
            )
            
            print(f"响应状态码: {response.status_code}")
            print(f"响应头: {dict(response.headers)}")
            
            try:
                response_data = response.json()
                print(f"响应数据: {json.dumps(response_data, indent=2)}")
            except:
                print(f"响应文本: {response.text}")
            
            if response.status_code == 200:
                print("✅ 后端回调处理成功")
                return True
            else:
                print("❌ 后端回调处理失败")
                return False
                
        except Exception as e:
            print(f"调用后端回调端点时发生异常: {e}")
            return False

async def test_google_token_exchange():
    """直接测试Google令牌交换"""
    print("\n=== 直接测试Google令牌交换 ===\n")
    
    # 从.env文件中读取配置
    try:
        import os
        from dotenv import load_dotenv
        load_dotenv("D:\\item\\ReMind\\backend\\.env")
        
        client_id = os.getenv("GOOGLE_OAUTH_CLIENT_ID")
        client_secret = os.getenv("GOOGLE_OAUTH_CLIENT_SECRET")
        redirect_uri = os.getenv("GOOGLE_OAUTH_REDIRECT_URI")
        
        print(f"客户端ID: {client_id}")
        print(f"客户端密钥: {client_secret[:10]}..." if client_secret else "None")
        print(f"重定向URI: {redirect_uri}")
        
        if not all([client_id, client_secret, redirect_uri]):
            print("缺少必要的OAuth2配置")
            return False
            
    except Exception as e:
        print(f"读取配置文件时发生异常: {e}")
        return False
    
    # 获取授权码
    auth_url = f"https://accounts.google.com/o/oauth2/v2/auth?client_id={client_id}&redirect_uri={redirect_uri}&response_type=code&scope=https://www.googleapis.com/auth/userinfo.email https://www.googleapis.com/auth/userinfo.profile&access_type=offline&prompt=consent"
    
    print(f"\n授权URL: {auth_url}")
    print("请在浏览器中打开上述URL，完成授权流程")
    
    try:
        webbrowser.open(auth_url)
    except:
        print("无法自动打开浏览器，请手动复制URL到浏览器")
    
    # 获取回调URL
    callback_url = input("\n请输入回调URL: ").strip()
    
    if not callback_url:
        print("未提供回调URL，测试终止")
        return False
    
    # 解析回调URL获取授权码
    try:
        parsed_callback = urlparse(callback_url)
        callback_params = parse_qs(parsed_callback.query)
        code = callback_params.get("code", [None])[0]
        error = callback_params.get("error", [None])[0]
        
        print(f"授权码: {code}")
        print(f"错误信息: {error}")
        
        if error:
            print(f"授权过程中发生错误: {error}")
            return False
            
        if not code:
            print("回调URL中缺少授权码")
            return False
            
    except Exception as e:
        print(f"解析回调URL时发生异常: {e}")
        return False
    
    # 直接调用Google令牌交换端点
    print("\n直接调用Google令牌交换端点...")
    token_url = "https://oauth2.googleapis.com/token"
    
    data = {
        "client_id": client_id,
        "client_secret": client_secret,
        "code": code,
        "grant_type": "authorization_code",
        "redirect_uri": redirect_uri
    }
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(token_url, data=data)
            
            print(f"响应状态码: {response.status_code}")
            print(f"响应头: {dict(response.headers)}")
            
            try:
                response_data = response.json()
                print(f"响应数据: {json.dumps(response_data, indent=2)}")
            except:
                print(f"响应文本: {response.text}")
            
            if response.status_code == 200:
                access_token = response_data.get("access_token")
                print("✅ 令牌交换成功")
                
                # 测试获取用户信息
                if access_token:
                    print("\n测试获取用户信息...")
                    user_info_url = "https://www.googleapis.com/oauth2/v2/userinfo"
                    headers = {"Authorization": f"Bearer {access_token}"}
                    
                    user_response = await client.get(user_info_url, headers=headers)
                    print(f"用户信息响应状态码: {user_response.status_code}")
                    
                    if user_response.status_code == 200:
                        user_data = user_response.json()
                        print(f"用户信息: {json.dumps(user_data, indent=2)}")
                        print("✅ 用户信息获取成功")
                    else:
                        print("❌ 用户信息获取失败")
                        print(f"响应: {user_response.text}")
                
                return True
            else:
                print("❌ 令牌交换失败")
                return False
                
        except Exception as e:
            print(f"调用令牌交换端点时发生异常: {e}")
            return False

async def main():
    """主函数"""
    print("OAuth2流程调试工具")
    print("请确保后端服务器正在运行在 http://localhost:8000")
    print("请确保前端服务器正在运行在 http://localhost:3000\n")
    
    choice = input("选择测试模式:\n1. 完整OAuth2流程测试\n2. 直接测试Google令牌交换\n请输入选择 (1 或 2): ").strip()
    
    if choice == "1":
        success = await test_oauth_flow()
    elif choice == "2":
        success = await test_google_token_exchange()
    else:
        print("无效选择")
        return
    
    if success:
        print("\n✅ 测试完成")
    else:
        print("\n❌ 测试失败")

if __name__ == "__main__":
    asyncio.run(main())
#!/usr/bin/env python3
"""
简单的OAuth2测试脚本
"""

import asyncio
import httpx
import json
import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv("D:\\item\\ReMind\\backend\\.env")

# API基础URL
API_BASE_URL = "http://localhost:8000/api/v1"

async def test_get_auth_url():
    """测试获取授权URL"""
    print("=== 测试获取授权URL ===")
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                f"{API_BASE_URL}/oauth2/authorize",
                json={"provider": "google"}
            )
            
            print(f"状态码: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                auth_url = data.get("authorization_url")
                state = data.get("state")
                
                print(f"授权URL: {auth_url}")
                print(f"状态参数: {state}")
                
                # 解析授权URL中的参数
                from urllib.parse import urlparse, parse_qs
                parsed_url = urlparse(auth_url)
                params = parse_qs(parsed_url.query)
                redirect_uri = params.get("redirect_uri", [None])[0]
                
                print(f"重定向URI: {redirect_uri}")
                
                return auth_url, state, redirect_uri
            else:
                print(f"获取授权URL失败: {response.text}")
                return None, None, None
                
        except Exception as e:
            print(f"获取授权URL时发生异常: {e}")
            return None, None, None

async def test_callback_with_code(code):
    """测试使用授权码的回调"""
    print("\n=== 测试OAuth2回调 ===")
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                f"{API_BASE_URL}/oauth2/callback",
                json={"provider": "google", "code": code}
            )
            
            print(f"状态码: {response.status_code}")
            
            try:
                response_data = response.json()
                print(f"响应数据: {json.dumps(response_data, indent=2)}")
            except:
                print(f"响应文本: {response.text}")
            
            if response.status_code == 200:
                print("✅ 回调处理成功")
                return True
            else:
                print("❌ 回调处理失败")
                return False
                
        except Exception as e:
            print(f"调用回调端点时发生异常: {e}")
            return False

async def test_direct_google_token_exchange(code):
    """直接测试Google令牌交换"""
    print("\n=== 直接测试Google令牌交换 ===")
    
    client_id = os.getenv("GOOGLE_OAUTH_CLIENT_ID")
    client_secret = os.getenv("GOOGLE_OAUTH_CLIENT_SECRET")
    redirect_uri = os.getenv("GOOGLE_OAUTH_REDIRECT_URI")
    
    print(f"客户端ID: {client_id}")
    print(f"客户端密钥: {client_secret[:10]}..." if client_secret else "None")
    print(f"重定向URI: {redirect_uri}")
    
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
            
            print(f"状态码: {response.status_code}")
            
            try:
                response_data = response.json()
                print(f"响应数据: {json.dumps(response_data, indent=2)}")
            except:
                print(f"响应文本: {response.text}")
            
            if response.status_code == 200:
                print("✅ 令牌交换成功")
                return True
            else:
                print("❌ 令牌交换失败")
                return False
                
        except Exception as e:
            print(f"调用令牌交换端点时发生异常: {e}")
            return False

async def main():
    """主函数"""
    # 测试获取授权URL
    auth_url, state, redirect_uri = await test_get_auth_url()
    
    if not auth_url:
        print("无法获取授权URL，测试终止")
        return
    
    # 提示用户手动完成授权流程
    print("\n请手动完成以下步骤:")
    print(f"1. 在浏览器中打开: {auth_url}")
    print("2. 完成Google授权")
    print("3. 从浏览器地址栏复制回调URL")
    print("4. 将回调URL中的授权码(code参数)复制到下面的变量中")
    
    # 这里需要手动填入回调URL中的授权码
    # 示例: http://localhost:8000/api/v1/oauth2/callback/google?code=4/0AX4XfWh...&scope=...
    code = input("\n请输入回调URL中的授权码: ").strip()
    
    if not code:
        print("未提供授权码，测试终止")
        return
    
    # 测试回调
    callback_success = await test_callback_with_code(code)
    
    # 测试直接令牌交换
    token_success = await test_direct_google_token_exchange(code)
    
    if callback_success:
        print("\n✅ 后端回调处理成功")
    else:
        print("\n❌ 后端回调处理失败")
    
    if token_success:
        print("✅ 直接令牌交换成功")
    else:
        print("❌ 直接令牌交换失败")

if __name__ == "__main__":
    asyncio.run(main())
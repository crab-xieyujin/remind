#!/usr/bin/env python3
"""
测试完整OAuth2流程的脚本
"""

import asyncio
import httpx
import sys
import os
import webbrowser
from urllib.parse import parse_qs, urlparse

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

async def test_complete_oauth_flow():
    """测试完整的OAuth2流程"""
    async with httpx.AsyncClient() as client:
        # 1. 获取Google OAuth2授权URL
        print("1. 获取Google OAuth2授权URL...")
        auth_response = await client.post(
            "http://localhost:8000/api/v1/oauth2/authorize",
            json={"provider": "google"}
        )
        
        if auth_response.status_code != 200:
            print(f"获取授权URL失败: {auth_response.status_code}")
            print(auth_response.text)
            return
        
        auth_data = auth_response.json()
        auth_url = auth_data["authorization_url"]
        print(f"授权URL: {auth_url}")
        
        # 询问用户是否要在浏览器中打开授权URL
        user_input = input("\n是否要在浏览器中打开授权URL进行测试？(y/n): ")
        if user_input.lower() == 'y':
            webbrowser.open(auth_url)
            print("请在浏览器中完成授权，然后按Enter继续...")
            input()
        
        # 2. 模拟Google OAuth2回调
        print("\n2. 模拟Google OAuth2回调...")
        
        # 使用测试参数模拟回调
        callback_url = "http://localhost:8000/api/v1/oauth2/callback?provider=google&code=test_code&state=test_state"
        
        # 发送GET请求到回调端点
        callback_response = await client.get(callback_url, follow_redirects=False)
        
        print(f"回调响应状态码: {callback_response.status_code}")
        
        if callback_response.status_code in [302, 307]:
            location = callback_response.headers.get("location")
            print(f"重定向到: {location}")
            
            # 解析重定向URL中的参数
            parsed_url = urlparse(location)
            query_params = parse_qs(parsed_url.query)
            
            provider = query_params.get('provider', [None])[0]
            code = query_params.get('code', [None])[0]
            state = query_params.get('state', [None])[0]
            
            print(f"重定向参数: provider={provider}, code={code}, state={state}")
            
            # 3. 测试前端回调处理
            print("\n3. 测试前端回调处理...")
            
            # 模拟前端发送POST请求到后端回调端点
            callback_post_response = await client.post(
                "http://localhost:8000/api/v1/oauth2/callback",
                json={"provider": provider, "code": code, "state": state}
            )
            
            print(f"POST回调响应状态码: {callback_post_response.status_code}")
            
            if callback_post_response.status_code == 200:
                callback_data = callback_post_response.json()
                print(f"回调响应数据: {callback_data}")
                
                if "access_token" in callback_data:
                    print("✓ OAuth2登录成功")
                else:
                    print("✗ OAuth2登录失败：未返回access_token")
            else:
                print(f"✗ POST回调处理失败: {callback_post_response.text}")
        else:
            print(f"✗ 回调处理失败: {callback_response.text}")

if __name__ == "__main__":
    asyncio.run(test_complete_oauth_flow())
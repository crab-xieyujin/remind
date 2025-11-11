#!/usr/bin/env python3
"""
测试修改后的OAuth2回调流程的脚本
"""

import asyncio
import httpx
import sys
import os
import urllib.parse

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

async def test_oauth_flow():
    """测试修改后的OAuth2流程"""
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
        state = auth_data["state"]
        print(f"授权URL: {auth_url}")
        print(f"状态: {state}")
        
        # 2. 模拟Google OAuth2回调到GET端点
        print("\n2. 模拟Google OAuth2回调到GET端点...")
        
        # 使用测试参数模拟回调
        callback_url = f"http://localhost:8000/api/v1/oauth2/callback?provider=google&code=test_code&state={state}"
        
        # 发送GET请求到回调端点
        callback_response = await client.get(callback_url, follow_redirects=False)
        
        print(f"回调响应状态码: {callback_response.status_code}")
        
        if callback_response.status_code in [302, 307]:
            location = callback_response.headers.get("location")
            print(f"重定向到: {location}")
            
            # 检查是否重定向到前端成功页面
            if location and "localhost:3000/auth/success" in location:
                print("✓ 成功重定向到前端成功页面")
                
                # 解析URL参数
                parsed_url = urllib.parse.urlparse(location)
                query_params = urllib.parse.parse_qs(parsed_url.query)
                
                if "success" in query_params and query_params["success"][0] == "true":
                    print("✓ 成功参数正确")
                else:
                    print("✗ 成功参数不正确")
                    
                if "access_token" in query_params:
                    print("✓ 包含访问令牌")
                else:
                    print("✗ 缺少访问令牌")
            elif location and "localhost:3000/auth/callback" in location:
                print("✓ 重定向到前端回调页面（可能存在错误）")
                
                # 解析URL参数
                parsed_url = urllib.parse.urlparse(location)
                query_params = urllib.parse.parse_qs(parsed_url.query)
                
                if "error" in query_params:
                    print(f"✗ 错误信息: {query_params['error'][0]}")
            else:
                print("✗ 未重定向到预期的前端页面")
        else:
            print(f"✗ 回调处理失败: {callback_response.text}")
        
        # 3. 测试POST回调端点
        print("\n3. 测试POST回调端点...")
        callback_data = {
            "provider": "google",
            "code": "test_code",
            "state": state
        }
        
        post_response = await client.post(
            "http://localhost:8000/api/v1/oauth2/callback",
            json=callback_data
        )
        
        print(f"POST回调响应状态码: {post_response.status_code}")
        
        if post_response.status_code == 200:
            print("✓ POST回调端点响应正常")
            print(f"响应: {post_response.json()}")
        else:
            print(f"✗ POST回调端点响应异常: {post_response.text}")

if __name__ == "__main__":
    asyncio.run(test_oauth_flow())
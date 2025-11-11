#!/usr/bin/env python3
"""
简单的API端点测试
"""
import asyncio
import httpx
import json

async def test_api_endpoints():
    """测试API端点"""
    print("开始测试API端点...")
    
    # 测试根路径
    print("\n1. 测试根路径...")
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get("http://localhost:8000/")
            print(f"根路径状态码: {response.status_code}")
            if response.status_code == 200:
                print(f"根路径响应: {response.text[:100]}...")
    except Exception as e:
        print(f"请求根路径失败: {e}")
    
    # 测试获取OAuth2提供商列表
    print("\n2. 测试获取OAuth2提供商列表...")
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get("http://localhost:8000/api/v1/oauth2/providers")
            print(f"OAuth2提供商列表状态码: {response.status_code}")
            if response.status_code == 200:
                providers = response.json()
                print(f"可用的OAuth2提供商: {providers}")
            else:
                print(f"响应内容: {response.text}")
    except Exception as e:
        print(f"请求OAuth2提供商列表失败: {e}")
    
    # 测试获取授权URL
    print("\n3. 测试获取授权URL...")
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
            print(f"Google授权URL状态码: {response.status_code}")
            if response.status_code == 200:
                auth_data = response.json()
                print(f"Google授权URL获取成功")
                print(f"状态: {auth_data.get('state', 'N/A')}")
            else:
                print(f"响应内容: {response.text}")
            
            # 测试GitHub授权URL
            response = await client.post(
                "http://localhost:8000/api/v1/oauth2/authorize",
                json={
                    "provider": "github",
                    "redirect_to": "http://localhost:8000/oauth2_callback.html"
                }
            )
            print(f"GitHub授权URL状态码: {response.status_code}")
            if response.status_code == 200:
                auth_data = response.json()
                print(f"GitHub授权URL获取成功")
                print(f"状态: {auth_data.get('state', 'N/A')}")
            else:
                print(f"响应内容: {response.text}")
    except Exception as e:
        print(f"请求授权URL失败: {e}")

async def main():
    """主函数"""
    await test_api_endpoints()
    
    print("\nAPI端点测试完成!")
    print("\n要进行实际的OAuth2登录测试，请:")
    print("1. 在浏览器中打开: http://localhost:8000/oauth2_test.html")
    print("2. 点击测试按钮，按照提示完成OAuth2认证")
    print("3. 查看认证结果")

if __name__ == "__main__":
    asyncio.run(main())
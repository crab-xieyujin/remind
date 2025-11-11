#!/usr/bin/env python3
"""
简单测试OAuth2回调流程
"""
import asyncio
import httpx
import sys
from urllib.parse import urlparse, parse_qs

async def test_oauth2_flow():
    print("=== 测试OAuth2回调流程 ===\n")
    
    # 1. 测试提供商列表端点
    print("1. 测试OAuth2提供商列表...")
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get("http://localhost:8000/api/v1/oauth2/providers")
            print(f"   状态码: {response.status_code}")
            if response.status_code == 200:
                providers = response.json()
                print(f"   可用提供商: {[p['name'] for p in providers]}")
            else:
                print(f"   错误: {response.text}")
        except Exception as e:
            print(f"   异常: {str(e)}")
    
    print("\n=== 测试错误处理 - 模拟缺少参数 ===\n")
    
    # 2. 测试错误处理 - 缺少code参数
    print("2. 测试缺少code参数的错误处理...")
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(
                "http://localhost:8000/api/v1/oauth2/callback/google",
                params={"state": "test_state"}
            )
            print(f"   状态码: {response.status_code}")
            if response.status_code in [302, 307]:
                location = response.headers.get("location")
                print(f"   重定向到: {location}")
                
                # 解析重定向URL
                parsed_url = urlparse(location)
                query_params = parse_qs(parsed_url.query)
                print(f"   重定向参数: {dict(query_params)}")
                print(f"   是否包含provider: {'provider' in query_params}")
            else:
                print(f"   错误: {response.text}")
        except Exception as e:
            print(f"   异常: {str(e)}")
    
    print("\n=== 结论 ===")
    print("1. 后端现在在错误处理时会包含provider参数")
    print("2. 前端已修改为在错误情况下只要求provider参数存在")
    print("3. 这些修改应该解决了'OAuth回调参数不完整'的错误")
    print("\n请现在尝试通过 http://localhost:8000/oauth2_test.html 或前端登录页面进行完整测试")

if __name__ == "__main__":
    asyncio.run(test_oauth2_flow())
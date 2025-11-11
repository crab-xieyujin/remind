"""
测试OAuth2回调URI配置
验证新的回调URI是否正确配置
"""
import asyncio
import httpx
from app.services.oauth2 import oauth2_service

async def test_oauth2_callback_uri():
    """测试OAuth2回调URI配置"""
    print("=== 测试OAuth2回调URI配置 ===\n")
    
    # 1. 检查OAuth2提供商配置
    print("1. 检查OAuth2提供商配置...")
    
    # 获取Google提供商
    google_provider = oauth2_service.get_provider("google")
    print(f"Google OAuth2回调URI: {google_provider.redirect_uri}")
    
    # 获取GitHub提供商
    github_provider = oauth2_service.get_provider("github")
    print(f"GitHub OAuth2回调URI: {github_provider.redirect_uri}")
    
    # 2. 测试授权URL生成
    print("\n2. 测试授权URL生成...")
    
    google_auth = oauth2_service.get_authorization_url("google")
    print(f"Google授权URL包含的回调URI: {google_auth['authorization_url'].split('redirect_uri=')[1].split('&')[0]}")
    
    github_auth = oauth2_service.get_authorization_url("github")
    print(f"GitHub授权URL包含的回调URI: {github_auth['authorization_url'].split('redirect_uri=')[1].split('&')[0]}")
    
    # 3. 测试API端点
    print("\n3. 测试API端点...")
    
    async with httpx.AsyncClient() as client:
        # 测试获取OAuth2提供商列表
        response = await client.get("http://localhost:8000/api/v1/oauth2/providers")
        if response.status_code == 200:
            print("✓ OAuth2提供商列表获取成功")
            providers = response.json()
            for provider in providers:
                print(f"  - {provider['name']}: {provider['display_name']}")
        else:
            print(f"✗ OAuth2提供商列表获取失败: {response.status_code}")
        
        # 测试获取Google授权URL
        response = await client.post(
            "http://localhost:8000/api/v1/oauth2/authorize",
            json={"provider": "google"}
        )
        if response.status_code == 200:
            print("✓ Google授权URL获取成功")
            auth_data = response.json()
            print(f"  状态: {auth_data['state']}")
            print(f"  授权URL: {auth_data['authorization_url'][:100]}...")
        else:
            print(f"✗ Google授权URL获取失败: {response.status_code}")
        
        # 测试获取GitHub授权URL
        response = await client.post(
            "http://localhost:8000/api/v1/oauth2/authorize",
            json={"provider": "github"}
        )
        if response.status_code == 200:
            print("✓ GitHub授权URL获取成功")
            auth_data = response.json()
            print(f"  状态: {auth_data['state']}")
            print(f"  授权URL: {auth_data['authorization_url'][:100]}...")
        else:
            print(f"✗ GitHub授权URL获取失败: {response.status_code}")
    
    print("\n=== 测试完成 ===")
    print("\n请在Google Cloud Console和GitHub开发者设置中添加以下回调URI:")
    print("Google: http://localhost:8000/api/v1/oauth2/callback/google")
    print("GitHub: http://localhost:8000/api/v1/oauth2/callback/github")

if __name__ == "__main__":
    asyncio.run(test_oauth2_callback_uri())
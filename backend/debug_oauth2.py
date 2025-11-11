import os
import sys
import asyncio
import httpx
from urllib.parse import urlparse, parse_qs

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.core.config import settings
from app.services.oauth2 import OAuth2Service

async def test_oauth_flow():
    """测试OAuth2流程"""
    print("=== Google OAuth2 测试 ===")
    print(f"Client ID: {settings.google_oauth_client_id}")
    print(f"Client Secret: {settings.google_oauth_client_secret}")
    print(f"Redirect URI: {settings.google_oauth_redirect_uri}")
    print()
    
    # 创建OAuth2服务
    oauth2_service = OAuth2Service()
    
    # 获取Google授权URL
    auth_data = oauth2_service.get_authorization_url("google")
    print(f"授权URL: {auth_data['authorization_url']}")
    print(f"状态参数: {auth_data['state']}")
    print()
    
    # 模拟回调处理
    print("请访问上述URL并授权，然后将回调URL粘贴到这里:")
    callback_url = input("回调URL: ")
    
    # 解析回调URL
    parsed_url = urlparse(callback_url)
    query_params = parse_qs(parsed_url.query)
    
    code = query_params.get('code', [None])[0]
    state = query_params.get('state', [None])[0]
    error = query_params.get('error', [None])[0]
    
    if error:
        print(f"授权失败: {error}")
        return
    
    if not code:
        print("未找到授权码")
        return
    
    print(f"授权码: {code}")
    print(f"状态参数: {state}")
    print()
    
    # 测试令牌交换
    try:
        provider = oauth2_service.get_provider("google")
        print("正在交换授权码换取令牌...")
        token_data = await provider.exchange_code_for_token(code)
        print("令牌交换成功!")
        print(f"访问令牌: {token_data.get('access_token', 'N/A')}")
        print(f"刷新令牌: {token_data.get('refresh_token', 'N/A')}")
        print(f"过期时间: {token_data.get('expires_in', 'N/A')}秒")
        print()
        
        # 测试获取用户信息
        print("正在获取用户信息...")
        user_info = await provider.get_user_info(token_data.get('access_token'))
        print("用户信息获取成功!")
        print(f"ID: {user_info.id}")
        print(f"邮箱: {user_info.email}")
        print(f"姓名: {user_info.name}")
        print(f"头像: {user_info.avatar_url}")
        
    except Exception as e:
        print(f"错误: {e}")

if __name__ == "__main__":
    asyncio.run(test_oauth_flow())
import secrets
import httpx
from typing import Optional, Dict, Any, List
from datetime import datetime, timedelta
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from jose import jwt

from app.core.config import settings
from app.core.database import get_db
from app.models.user import User
from app.models.auth_account import AuthAccount
from app.schemas.auth_extended import OAuth2UserInfo, UserAuthResponse
from app.services.auth import create_access_token


class OAuth2Provider:
    """OAuth2提供商基类"""
    
    def __init__(self, client_id: str, client_secret: str, redirect_uri: str):
        self.client_id = client_id
        self.client_secret = client_secret
        self.redirect_uri = redirect_uri
    
    def get_authorization_url(self, state: str = None) -> str:
        """获取授权URL"""
        raise NotImplementedError
    
    async def exchange_code_for_token(self, code: str) -> Dict[str, Any]:
        """用授权码换取访问令牌"""
        raise NotImplementedError
    
    async def get_user_info(self, access_token: str) -> OAuth2UserInfo:
        """获取用户信息"""
        raise NotImplementedError


class GoogleOAuth2Provider(OAuth2Provider):
    """谷歌OAuth2提供商"""
    
    AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
    TOKEN_URL = "https://oauth2.googleapis.com/token"
    USER_INFO_URL = "https://www.googleapis.com/oauth2/v2/userinfo"
    
    def __init__(self, client_id: str, client_secret: str, redirect_uri: str):
        super().__init__(client_id, client_secret, redirect_uri)
        self.scopes = [
            "openid",
            "https://www.googleapis.com/auth/userinfo.email",
            "https://www.googleapis.com/auth/userinfo.profile"
        ]
    
    def get_authorization_url(self, state: str = None) -> str:
        """获取谷歌授权URL"""
        params = {
            "client_id": self.client_id,
            "redirect_uri": self.redirect_uri,
            "response_type": "code",
            "scope": " ".join(self.scopes),
            "access_type": "offline",
            "prompt": "consent"
        }
        
        if state:
            params["state"] = state
        
        query_string = "&".join([f"{key}={value}" for key, value in params.items()])
        return f"{self.AUTH_URL}?{query_string}"
    
    async def exchange_code_for_token(self, code: str) -> Dict[str, Any]:
        """用授权码换取访问令牌"""
        data = {
            "client_id": self.client_id,
            "client_secret": self.client_secret,
            "code": code,
            "grant_type": "authorization_code",
            "redirect_uri": self.redirect_uri
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(self.TOKEN_URL, data=data)
            if response.status_code != 200:
                error_detail = f"Failed to exchange authorization code for token. Status: {response.status_code}"
                try:
                    error_json = response.json()
                    error_detail += f", Error: {error_json}"
                except:
                    error_detail += f", Response: {response.text}"
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=error_detail
                )
            return response.json()
    
    async def get_user_info(self, access_token: str) -> OAuth2UserInfo:
        """获取谷歌用户信息"""
        headers = {"Authorization": f"Bearer {access_token}"}
        
        async with httpx.AsyncClient() as client:
            response = await client.get(self.USER_INFO_URL, headers=headers)
            if response.status_code != 200:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Failed to get user info from Google"
                )
            
            user_data = response.json()
            return OAuth2UserInfo(
                id=user_data["id"],
                email=user_data["email"],
                name=user_data.get("name"),
                avatar_url=user_data.get("picture"),
                provider="google"
            )


class GitHubOAuth2Provider(OAuth2Provider):
    """GitHub OAuth2提供商"""
    
    AUTH_URL = "https://github.com/login/oauth/authorize"
    TOKEN_URL = "https://github.com/login/oauth/access_token"
    USER_INFO_URL = "https://api.github.com/user"
    USER_EMAIL_URL = "https://api.github.com/user/emails"
    
    def __init__(self, client_id: str, client_secret: str, redirect_uri: str):
        super().__init__(client_id, client_secret, redirect_uri)
        self.scopes = ["user:email"]
    
    def get_authorization_url(self, state: str = None) -> str:
        """获取GitHub授权URL"""
        params = {
            "client_id": self.client_id,
            "redirect_uri": self.redirect_uri,
            "scope": " ".join(self.scopes)
        }
        
        if state:
            params["state"] = state
        
        query_string = "&".join([f"{key}={value}" for key, value in params.items()])
        return f"{self.AUTH_URL}?{query_string}"
    
    async def exchange_code_for_token(self, code: str) -> Dict[str, Any]:
        """用授权码换取访问令牌"""
        data = {
            "client_id": self.client_id,
            "client_secret": self.client_secret,
            "code": code,
            "redirect_uri": self.redirect_uri
        }
        
        headers = {"Accept": "application/json"}
        
        async with httpx.AsyncClient() as client:
            response = await client.post(self.TOKEN_URL, data=data, headers=headers)
            if response.status_code != 200:
                error_detail = "Failed to exchange authorization code for token"
                try:
                    error_data = response.json()
                    if "error" in error_data:
                        error_detail = f"OAuth error: {error_data['error']}"
                        if "error_description" in error_data:
                            error_detail += f" - {error_data['error_description']}"
                except:
                    pass
                print(f"GitHub OAuth token exchange failed: {response.status_code} - {response.text}")
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=error_detail
                )
            return response.json()
    
    async def get_user_info(self, access_token: str) -> OAuth2UserInfo:
        """获取GitHub用户信息"""
        headers = {"Authorization": f"Bearer {access_token}"}
        
        async with httpx.AsyncClient() as client:
            # 获取用户基本信息
            user_response = await client.get(self.USER_INFO_URL, headers=headers)
            if user_response.status_code != 200:
                print(f"GitHub user info request failed: {user_response.status_code} - {user_response.text}")
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Failed to get user info from GitHub"
                )
            
            user_data = user_response.json()
            
            # 获取用户邮箱（GitHub邮箱可能需要单独请求）
            email_response = await client.get(self.USER_EMAIL_URL, headers=headers)
            email = ""
            if email_response.status_code == 200:
                emails = email_response.json()
                # 找到主邮箱
                primary_emails = [e for e in emails if e.get("primary", False)]
                if primary_emails:
                    email = primary_emails[0]["email"]
                elif emails:
                    email = emails[0]["email"]
            
            return OAuth2UserInfo(
                id=str(user_data["id"]),
                email=email,
                name=user_data.get("name") or user_data.get("login"),
                avatar_url=user_data.get("avatar_url"),
                provider="github"
            )


class OAuth2Service:
    """OAuth2服务"""
    
    def __init__(self):
        self.providers = {}
        self._init_providers()
    
    def _init_providers(self):
        """初始化OAuth2提供商"""
        # 谷歌OAuth2
        if settings.google_oauth_client_id and settings.google_oauth_client_secret:
            # 使用API端点作为回调URI
            google_redirect_uri = f"http://localhost:8000/api/v1/oauth2/callback/google"
            self.providers["google"] = GoogleOAuth2Provider(
                client_id=settings.google_oauth_client_id,
                client_secret=settings.google_oauth_client_secret,
                redirect_uri=google_redirect_uri
            )
        
        # GitHub OAuth2
        if settings.github_oauth_client_id and settings.github_oauth_client_secret:
            # 使用API端点作为回调URI
            github_redirect_uri = f"http://localhost:8000/api/v1/oauth2/callback/github"
            self.providers["github"] = GitHubOAuth2Provider(
                client_id=settings.github_oauth_client_id,
                client_secret=settings.github_oauth_client_secret,
                redirect_uri=github_redirect_uri
            )
    
    def get_provider(self, provider_name: str) -> OAuth2Provider:
        """获取OAuth2提供商"""
        if provider_name not in self.providers:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"OAuth2 provider '{provider_name}' not supported"
            )
        return self.providers[provider_name]
    
    def get_authorization_url(self, provider_name: str, redirect_to: str = None) -> Dict[str, str]:
        """获取授权URL"""
        provider = self.get_provider(provider_name)
        
        # 生成状态参数，用于防止CSRF攻击
        state = secrets.token_urlsafe(16)
        
        # 如果有重定向URL，将其编码到状态中
        if redirect_to:
            # 在实际应用中，这里应该使用更安全的编码方式
            state = f"{state}:{redirect_to}"
        
        return {
            "authorization_url": provider.get_authorization_url(state),
            "state": state
        }
    
    async def authenticate_user(
        self, 
        provider_name: str, 
        code: str, 
        state: str = None,
        db: AsyncSession = None
    ) -> UserAuthResponse:
        """通过OAuth2认证用户"""
        provider = self.get_provider(provider_name)
        
        # 用授权码换取访问令牌
        token_data = await provider.exchange_code_for_token(code)
        access_token = token_data.get("access_token")
        refresh_token = token_data.get("refresh_token")
        expires_in = token_data.get("expires_in")
        
        # 计算令牌过期时间
        token_expires_at = None
        if expires_in:
            token_expires_at = datetime.utcnow() + timedelta(seconds=expires_in)
        
        # 获取用户信息
        user_info = await provider.get_user_info(access_token)
        
        # 查找现有的认证账户
        result = await db.execute(
            select(AuthAccount).where(
                AuthAccount.provider == provider_name,
                AuthAccount.provider_account_id == user_info.id
            )
        )
        auth_account = result.scalar_one_or_none()
        
        is_new_user = False
        
        if auth_account:
            # 更新令牌信息
            auth_account.access_token = access_token
            auth_account.refresh_token = refresh_token
            auth_account.token_expires_at = token_expires_at
            auth_account.updated_at = datetime.utcnow()
            
            # 获取用户
            user_result = await db.execute(
                select(User).where(User.id == auth_account.user_id)
            )
            user = user_result.scalar_one()
        else:
            # 检查是否有用户已经使用此邮箱注册
            user_result = await db.execute(
                select(User).where(User.email == user_info.email)
            )
            user = user_result.scalar_one_or_none()
            
            if not user:
                # 创建新用户
                user = User(
                    username=user_info.email.split("@")[0],  # 使用邮箱前缀作为用户名
                    email=user_info.email,
                    full_name=user_info.name,
                    hashed_password="",  # OAuth用户没有密码
                    is_active=True
                )
                db.add(user)
                await db.flush()  # 获取用户ID
                is_new_user = True
            
            # 创建认证账户
            auth_account = AuthAccount(
                user_id=user.id,
                provider=provider_name,
                provider_account_id=user_info.id,
                provider_data=user_info.model_dump_json(),
                access_token=access_token,
                refresh_token=refresh_token,
                token_expires_at=token_expires_at,
                is_active=True
            )
            db.add(auth_account)
        
        await db.commit()
        
        # 创建JWT令牌
        jwt_token = create_access_token(data={"sub": user.username})
        
        return UserAuthResponse(
            access_token=jwt_token,
            token_type="bearer",
            user_id=user.id,
            username=user.username,
            email=user.email,
            auth_method=provider_name,
            is_new_user=is_new_user
        )
    
    async def link_account(
        self, 
        provider_name: str, 
        code: str, 
        user_id: int, 
        db: AsyncSession
    ) -> AuthAccount:
        """将OAuth2账户链接到现有用户"""
        provider = self.get_provider(provider_name)
        
        # 用授权码换取访问令牌
        token_data = await provider.exchange_code_for_token(code)
        access_token = token_data.get("access_token")
        refresh_token = token_data.get("refresh_token")
        expires_in = token_data.get("expires_in")
        
        # 计算令牌过期时间
        token_expires_at = None
        if expires_in:
            token_expires_at = datetime.utcnow() + timedelta(seconds=expires_in)
        
        # 获取用户信息
        user_info = await provider.get_user_info(access_token)
        
        # 检查此OAuth账户是否已链接到其他用户
        result = await db.execute(
            select(AuthAccount).where(
                AuthAccount.provider == provider_name,
                AuthAccount.provider_account_id == user_info.id
            )
        )
        existing_auth = result.scalar_one_or_none()
        
        if existing_auth:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="This account is already linked to another user"
            )
        
        # 创建认证账户
        auth_account = AuthAccount(
            user_id=user_id,
            provider=provider_name,
            provider_account_id=user_info.id,
            provider_data=user_info.model_dump_json(),
            access_token=access_token,
            refresh_token=refresh_token,
            token_expires_at=token_expires_at,
            is_active=True
        )
        db.add(auth_account)
        await db.commit()
        await db.refresh(auth_account)
        
        return auth_account
    
    async def unlink_account(
        self, 
        provider_name: str, 
        user_id: int, 
        db: AsyncSession
    ) -> bool:
        """取消链接OAuth2账户"""
        result = await db.execute(
            select(AuthAccount).where(
                AuthAccount.provider == provider_name,
                AuthAccount.user_id == user_id
            )
        )
        auth_account = result.scalar_one_or_none()
        
        if not auth_account:
            return False
        
        await db.delete(auth_account)
        await db.commit()
        return True
    
    def get_available_providers(self) -> List[Dict[str, Any]]:
        """获取可用的OAuth2提供商列表"""
        providers = []
        for name, provider in self.providers.items():
            providers.append({
                "name": name,
                "display_name": name.capitalize(),
                "enabled": True
            })
        return providers


# 创建全局OAuth2服务实例
oauth2_service = OAuth2Service()
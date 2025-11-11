from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Dict, Any, List

from app.core.database import get_db
from app.services.auth import get_current_user
from app.models.user import User
from app.schemas.auth_extended import (
    OAuth2AuthorizationRequest,
    OAuth2CallbackRequest,
    OAuth2UserInfo,
    UserAuthResponse,
    AuthAccountResponse
)
from app.services.oauth2 import oauth2_service

router = APIRouter()


@router.get("/providers", response_model=List[Dict[str, Any]])
async def get_oauth2_providers():
    """获取可用的OAuth2提供商列表"""
    return oauth2_service.get_available_providers()


@router.post("/authorize", response_model=Dict[str, str])
async def authorize_oauth2(
    request: OAuth2AuthorizationRequest
):
    """获取OAuth2授权URL"""
    try:
        return oauth2_service.get_authorization_url(
            provider_name=request.provider,
            redirect_to=request.redirect_to
        )
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate authorization URL: {str(e)}"
        )


@router.post("/callback", response_model=UserAuthResponse)
async def oauth2_callback(
    request: OAuth2CallbackRequest,
    db: AsyncSession = Depends(get_db)
):
    """OAuth2回调处理"""
    try:
        return await oauth2_service.authenticate_user(
            provider_name=request.provider,
            code=request.code,
            state=request.state,
            db=db
        )
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Authentication failed: {str(e)}"
        )


@router.get("/callback")
async def oauth2_callback_get(
    provider: str = Query(...),
    code: str = Query(None),
    state: str = Query(None),
    db: AsyncSession = Depends(get_db)
):
    """OAuth2 GET回调处理 - 直接处理认证并重定向到前端"""
    from fastapi.responses import RedirectResponse
    from app.core.config import settings
    from urllib.parse import urlencode
    
    try:
        # 检查code参数是否存在
        if not code:
            raise ValueError("授权码(code)缺失")
            
        # 直接处理OAuth认证
        auth_response = await oauth2_service.authenticate_user(
            provider_name=provider,
            code=code,
            state=state,
            db=db
        )
        
        # 构建前端URL，包含认证信息
        params = {
            "success": "true",
            "user_id": auth_response.user_id,
            "username": auth_response.username,
            "email": auth_response.email,
            "auth_method": auth_response.auth_method,
            "is_new_user": str(auth_response.is_new_user).lower()
        }
        
        # 将JWT令牌添加到参数中
        params["access_token"] = auth_response.access_token
        
        # 构建前端URL
        frontend_url = f"http://{settings.frontend_host}:{settings.frontend_port}/auth/success?{urlencode(params)}"
        
        return RedirectResponse(url=frontend_url)
        
    except Exception as e:
        # 如果出错，重定向到前端错误页面
        params = {"error": str(e), "provider": provider}
        frontend_url = f"http://{settings.frontend_host}:{settings.frontend_port}/auth/callback?{urlencode(params)}"
        return RedirectResponse(url=frontend_url)


@router.get("/callback/{provider}")
async def oauth2_callback_get_with_provider(
    provider: str,
    code: str = Query(None),
    state: str = Query(None),
    db: AsyncSession = Depends(get_db)
):
    """OAuth2 GET回调处理 - 直接处理认证并重定向到前端页面"""
    from fastapi.responses import RedirectResponse
    from app.core.config import settings
    from urllib.parse import urlencode
    
    try:
        # 检查code参数是否存在
        if not code:
            raise ValueError("授权码(code)缺失")
            
        # 直接处理OAuth认证
        auth_response = await oauth2_service.authenticate_user(
            provider_name=provider,
            code=code,
            state=state,
            db=db
        )
        
        # 构建前端URL，包含认证信息
        params = {
            "success": "true",
            "user_id": auth_response.user_id,
            "username": auth_response.username,
            "email": auth_response.email,
            "auth_method": auth_response.auth_method,
            "is_new_user": str(auth_response.is_new_user).lower()
        }
        
        # 将JWT令牌添加到参数中
        params["access_token"] = auth_response.access_token
        
        # 构建前端URL
        frontend_url = f"http://{settings.frontend_host}:{settings.frontend_port}/auth/success?{urlencode(params)}"
        
        return RedirectResponse(url=frontend_url)
        
    except Exception as e:
        # 如果出错，重定向到前端错误页面
        params = {"error": str(e), "provider": provider}
        frontend_url = f"http://{settings.frontend_host}:{settings.frontend_port}/auth/callback?{urlencode(params)}"
        return RedirectResponse(url=frontend_url)


@router.post("/link", response_model=AuthAccountResponse)
async def link_oauth2_account(
    request: OAuth2CallbackRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """将OAuth2账户链接到当前用户"""
    try:
        auth_account = await oauth2_service.link_account(
            provider_name=request.provider,
            code=request.code,
            user_id=current_user.id,
            db=db
        )
        
        return AuthAccountResponse(
            id=auth_account.id,
            provider=auth_account.provider,
            provider_account_id=auth_account.provider_account_id,
            created_at=auth_account.created_at
        )
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to link account: {str(e)}"
        )


@router.delete("/unlink/{provider}")
async def unlink_oauth2_account(
    provider: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """取消链接OAuth2账户"""
    try:
        success = await oauth2_service.unlink_account(
            provider_name=provider,
            user_id=current_user.id,
            db=db
        )
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"No linked {provider} account found"
            )
        
        return {"message": f"Successfully unlinked {provider} account"}
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to unlink account: {str(e)}"
        )


@router.get("/accounts", response_model=List[AuthAccountResponse])
async def get_linked_accounts(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取当前用户已链接的OAuth2账户"""
    from sqlalchemy import select
    from app.models.auth_account import AuthAccount
    
    result = await db.execute(
        select(AuthAccount).where(AuthAccount.user_id == current_user.id)
    )
    auth_accounts = result.scalars().all()
    
    return [
        AuthAccountResponse(
            id=account.id,
            provider=account.provider,
            provider_account_id=account.provider_account_id,
            created_at=account.created_at
        )
        for account in auth_accounts
    ]
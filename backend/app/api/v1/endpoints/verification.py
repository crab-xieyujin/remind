from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Dict, Any

from app.core.database import get_db
from app.services.auth import get_current_user
from app.models.user import User
from app.schemas.auth_extended import (
    EmailVerificationRequest,
    EmailVerificationResponse,
    PhoneVerificationRequest,
    PhoneVerificationResponse,
    UserAuthResponse
)
from app.services.verification import (
    email_verification_service,
    phone_verification_service
)

router = APIRouter()


@router.post("/email/send-verification", response_model=EmailVerificationResponse)
async def send_email_verification(
    request: EmailVerificationRequest,
    db: AsyncSession = Depends(get_db)
):
    """发送邮箱验证码"""
    try:
        return await email_verification_service.send_verification_email(
            email=request.email,
            db=db
        )
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to send verification email: {str(e)}"
        )


@router.post("/email/verify", response_model=UserAuthResponse)
async def verify_email_code(
    email: str,
    code: str,
    db: AsyncSession = Depends(get_db)
):
    """验证邮箱验证码并登录"""
    try:
        return await email_verification_service.authenticate_user_by_email(
            email=email,
            code=code,
            db=db
        )
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Email verification failed: {str(e)}"
        )


@router.post("/phone/send-verification", response_model=PhoneVerificationResponse)
async def send_phone_verification(
    request: PhoneVerificationRequest,
    db: AsyncSession = Depends(get_db)
):
    """发送手机验证码"""
    try:
        return await phone_verification_service.send_verification_sms(
            phone=request.phone,
            db=db
        )
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to send verification SMS: {str(e)}"
        )


@router.post("/phone/verify", response_model=UserAuthResponse)
async def verify_phone_code(
    phone: str,
    code: str,
    db: AsyncSession = Depends(get_db)
):
    """验证手机验证码并登录"""
    try:
        return await phone_verification_service.authenticate_user_by_phone(
            phone=phone,
            code=code,
            db=db
        )
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Phone verification failed: {str(e)}"
        )
import random
import string
import secrets
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from jose import jwt

from app.core.config import settings
from app.core.database import get_db
from app.models.user import User
from app.models.auth_account import EmailVerification, PhoneVerification
from app.schemas.auth_extended import (
    EmailVerificationRequest,
    EmailVerificationResponse,
    PhoneVerificationRequest,
    PhoneVerificationResponse,
    UserAuthResponse
)
from app.services.auth import create_access_token


class EmailVerificationService:
    """邮箱验证服务"""
    
    def __init__(self):
        self.code_length = 6
        self.code_expiry_minutes = 15
    
    def generate_verification_code(self) -> str:
        """生成验证码"""
        return ''.join(random.choices(string.digits, k=self.code_length))
    
    async def send_verification_email(
        self, 
        email: str, 
        db: AsyncSession
    ) -> EmailVerificationResponse:
        """发送验证邮件"""
        # 检查是否已有未过期的验证码
        result = await db.execute(
            select(EmailVerification).where(
                EmailVerification.email == email,
                EmailVerification.is_verified == False,
                EmailVerification.expires_at > datetime.utcnow()
            )
        )
        existing_verification = result.scalar_one_or_none()
        
        if existing_verification:
            # 如果已有未过期的验证码，返回它
            verification_code = existing_verification.verification_code
            expires_at = existing_verification.expires_at
        else:
            # 生成新的验证码
            verification_code = self.generate_verification_code()
            expires_at = datetime.utcnow() + timedelta(minutes=self.code_expiry_minutes)
            
            # 保存验证码到数据库
            email_verification = EmailVerification(
                email=email,
                verification_code=verification_code,
                expires_at=expires_at
            )
            db.add(email_verification)
            await db.commit()
        
        # 在实际应用中，这里应该发送邮件
        # await self._send_email(email, verification_code)
        
        return EmailVerificationResponse(
            email=email,
            message=f"验证码已发送到 {email}",
            expires_at=expires_at,
            # 在开发环境中返回验证码，生产环境中不应该返回
            verification_code=verification_code if settings.debug else None
        )
    
    async def verify_email_code(
        self, 
        email: str, 
        code: str, 
        db: AsyncSession
    ) -> bool:
        """验证邮箱验证码"""
        result = await db.execute(
            select(EmailVerification).where(
                EmailVerification.email == email,
                EmailVerification.verification_code == code,
                EmailVerification.is_verified == False,
                EmailVerification.expires_at > datetime.utcnow()
            )
        )
        verification = result.scalar_one_or_none()
        
        if not verification:
            return False
        
        # 标记验证码为已使用
        verification.is_verified = True
        await db.commit()
        
        return True
    
    async def authenticate_user_by_email(
        self, 
        email: str, 
        code: str, 
        db: AsyncSession
    ) -> UserAuthResponse:
        """通过邮箱验证码认证用户"""
        # 验证验证码
        is_valid = await self.verify_email_code(email, code, db)
        if not is_valid:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid or expired verification code"
            )
        
        # 查找用户
        result = await db.execute(
            select(User).where(User.email == email)
        )
        user = result.scalar_one_or_none()
        
        is_new_user = False
        
        if not user:
            # 创建新用户
            user = User(
                username=email.split("@")[0],  # 使用邮箱前缀作为用户名
                email=email,
                hashed_password="",  # 邮箱认证用户没有密码
                is_active=True
            )
            db.add(user)
            await db.flush()  # 获取用户ID
            is_new_user = True
        
        await db.commit()
        
        # 创建JWT令牌
        jwt_token = create_access_token(data={"sub": user.username})
        
        return UserAuthResponse(
            access_token=jwt_token,
            token_type="bearer",
            user_id=user.id,
            username=user.username,
            email=user.email,
            auth_method="email",
            is_new_user=is_new_user
        )


class PhoneVerificationService:
    """手机验证服务"""
    
    def __init__(self):
        self.code_length = 6
        self.code_expiry_minutes = 15
    
    def generate_verification_code(self) -> str:
        """生成验证码"""
        return ''.join(random.choices(string.digits, k=self.code_length))
    
    async def send_verification_sms(
        self, 
        phone: str, 
        db: AsyncSession
    ) -> PhoneVerificationResponse:
        """发送验证短信"""
        # 检查是否已有未过期的验证码
        result = await db.execute(
            select(PhoneVerification).where(
                PhoneVerification.phone_number == phone,
                PhoneVerification.is_verified == False,
                PhoneVerification.expires_at > datetime.utcnow()
            )
        )
        existing_verification = result.scalar_one_or_none()
        
        if existing_verification:
            # 如果已有未过期的验证码，返回它
            verification_code = existing_verification.verification_code
            expires_at = existing_verification.expires_at
        else:
            # 生成新的验证码
            verification_code = self.generate_verification_code()
            expires_at = datetime.utcnow() + timedelta(minutes=self.code_expiry_minutes)
            
            # 保存验证码到数据库
            phone_verification = PhoneVerification(
                phone_number=phone,
                verification_code=verification_code,
                expires_at=expires_at
            )
            db.add(phone_verification)
            await db.commit()
        
        # 在实际应用中，这里应该发送短信
        # await self._send_sms(phone, verification_code)
        
        return PhoneVerificationResponse(
            phone=phone,
            message=f"验证码已发送到 {phone}",
            expires_at=expires_at,
            # 在开发环境中返回验证码，生产环境中不应该返回
            verification_code=verification_code if settings.debug else None
        )
    
    async def verify_phone_code(
        self, 
        phone: str, 
        code: str, 
        db: AsyncSession
    ) -> bool:
        """验证手机验证码"""
        result = await db.execute(
            select(PhoneVerification).where(
                PhoneVerification.phone_number == phone,
                PhoneVerification.verification_code == code,
                PhoneVerification.is_verified == False,
                PhoneVerification.expires_at > datetime.utcnow()
            )
        )
        verification = result.scalar_one_or_none()
        
        if not verification:
            return False
        
        # 标记验证码为已使用
        verification.is_verified = True
        await db.commit()
        
        return True
    
    async def authenticate_user_by_phone(
        self, 
        phone: str, 
        code: str, 
        db: AsyncSession
    ) -> UserAuthResponse:
        """通过手机验证码认证用户"""
        # 验证验证码
        is_valid = await self.verify_phone_code(phone, code, db)
        if not is_valid:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid or expired verification code"
            )
        
        # 查找用户（这里假设用户表中有phone字段，如果没有，需要添加）
        result = await db.execute(
            select(User).where(User.phone == phone)
        )
        user = result.scalar_one_or_none()
        
        is_new_user = False
        
        if not user:
            # 创建新用户
            user = User(
                username=f"user_{phone[-4:]}",  # 使用手机号后4位作为用户名
                email=f"user_{phone}@placeholder.local",  # 提供一个默认邮箱
                phone=phone,
                hashed_password="",  # 手机认证用户没有密码
                is_active=True
            )
            db.add(user)
            await db.flush()  # 获取用户ID
            is_new_user = True
        
        await db.commit()
        
        # 创建JWT令牌
        jwt_token = create_access_token(data={"sub": user.username})
        
        return UserAuthResponse(
            access_token=jwt_token,
            token_type="bearer",
            user_id=user.id,
            username=user.username,
            email=user.email,
            phone=user.phone,
            auth_method="phone",
            is_new_user=is_new_user
        )


# 创建全局服务实例
email_verification_service = EmailVerificationService()
phone_verification_service = PhoneVerificationService()
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from app.core.database import Base


class AuthAccount(Base):
    """认证账户模型，用于存储不同认证提供商的账户信息"""
    __tablename__ = "auth_accounts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    provider = Column(String(50), nullable=False)  # 认证提供商：google, github, email, phone
    provider_account_id = Column(String(255), nullable=False)  # 提供商账户ID
    provider_data = Column(Text, nullable=True)  # 提供商返回的原始数据（JSON格式）
    access_token = Column(Text, nullable=True)  # OAuth访问令牌
    refresh_token = Column(Text, nullable=True)  # OAuth刷新令牌
    token_expires_at = Column(DateTime(timezone=True), nullable=True)  # 令牌过期时间
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # 关系
    user = relationship("User", back_populates="auth_accounts")


class EmailVerification(Base):
    """邮箱验证码模型"""
    __tablename__ = "email_verifications"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(100), nullable=False, index=True)
    verification_code = Column(String(10), nullable=False)
    is_verified = Column(Boolean, default=False)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class PhoneVerification(Base):
    """手机验证码模型"""
    __tablename__ = "phone_verifications"

    id = Column(Integer, primary_key=True, index=True)
    phone_number = Column(String(20), nullable=False, index=True)
    verification_code = Column(String(10), nullable=False)
    is_verified = Column(Boolean, default=False)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
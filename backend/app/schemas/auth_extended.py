from typing import Optional, Dict, Any
from pydantic import BaseModel, Field, EmailStr
from datetime import datetime


class AuthAccountBase(BaseModel):
    provider: str = Field(..., description="认证提供商：google, github, email, phone")
    provider_account_id: str = Field(..., description="提供商账户ID")


class AuthAccountCreate(AuthAccountBase):
    user_id: int
    provider_data: Optional[str] = None
    access_token: Optional[str] = None
    refresh_token: Optional[str] = None
    token_expires_at: Optional[datetime] = None


class AuthAccountUpdate(BaseModel):
    access_token: Optional[str] = None
    refresh_token: Optional[str] = None
    token_expires_at: Optional[datetime] = None
    is_active: Optional[bool] = None


class AuthAccountResponse(AuthAccountBase):
    id: int
    user_id: int
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class OAuth2AuthorizationRequest(BaseModel):
    provider: str = Field(..., description="OAuth2提供商：google, github")
    redirect_to: Optional[str] = None


class OAuth2CallbackRequest(BaseModel):
    provider: str = Field(..., description="OAuth2提供商：google, github")
    code: str = Field(..., description="OAuth2授权码")
    state: Optional[str] = None


class OAuth2UserInfo(BaseModel):
    id: str
    email: EmailStr
    name: Optional[str] = None
    avatar_url: Optional[str] = None
    provider: str


class EmailVerificationRequest(BaseModel):
    email: EmailStr = Field(..., description="邮箱地址")


class EmailVerificationResponse(BaseModel):
    email: str
    message: str
    expires_at: datetime
    verification_code: Optional[str] = None


class EmailVerificationCodeRequest(BaseModel):
    email: EmailStr = Field(..., description="邮箱地址")
    code: str = Field(..., min_length=4, max_length=10, description="验证码")


class PhoneVerificationRequest(BaseModel):
    phone: str = Field(..., description="手机号码")


class PhoneVerificationResponse(BaseModel):
    phone: str
    message: str
    expires_at: datetime
    verification_code: Optional[str] = None


class PhoneVerificationCodeRequest(BaseModel):
    phone: str = Field(..., description="手机号码")
    code: str = Field(..., min_length=4, max_length=10, description="验证码")


class UserLinkAccountRequest(BaseModel):
    provider: str = Field(..., description="认证提供商：google, github, email, phone")
    access_token: Optional[str] = None
    refresh_token: Optional[str] = None
    provider_account_id: Optional[str] = None


class UserAuthResponse(BaseModel):
    access_token: str
    token_type: str
    user_id: int
    username: str
    email: Optional[str] = None
    phone: Optional[str] = None
    auth_method: str
    is_new_user: bool = False


class AuthProviderInfo(BaseModel):
    name: str
    display_name: str
    auth_url: str
    scopes: list[str]
    enabled: bool
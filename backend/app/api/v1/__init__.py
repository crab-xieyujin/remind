from fastapi import APIRouter

from app.api.v1.endpoints import auth, users, knowledge, reminders, collectors, oauth2, verification

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["认证"])
api_router.include_router(oauth2.router, prefix="/oauth2", tags=["OAuth2认证"])
api_router.include_router(verification.router, prefix="/verification", tags=["验证码认证"])
api_router.include_router(users.router, prefix="/users", tags=["用户"])
api_router.include_router(knowledge.router, prefix="/knowledge", tags=["知识"])
api_router.include_router(reminders.router, prefix="/reminders", tags=["提醒"])
api_router.include_router(collectors.router, prefix="/collectors", tags=["采集器"])
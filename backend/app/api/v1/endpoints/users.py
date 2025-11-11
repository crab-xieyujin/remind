from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.schemas.auth import UserResponse
from app.services.auth import get_current_user

router = APIRouter()


@router.get("/", response_model=list[UserResponse])
async def read_users(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
    current_user: UserResponse = Depends(get_current_user)
):
    """获取用户列表（需要管理员权限）"""
    # 这里需要实现获取用户列表的逻辑
    # 暂时返回一个示例响应
    return [
        UserResponse(
            id=1,
            username="example1",
            email="example1@example.com",
            full_name="示例用户1",
            is_active=True
        ),
        UserResponse(
            id=2,
            username="example2",
            email="example2@example.com",
            full_name="示例用户2",
            is_active=True
        )
    ]


@router.get("/{user_id}", response_model=UserResponse)
async def read_user(
    user_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: UserResponse = Depends(get_current_user)
):
    """获取特定用户信息"""
    # 这里需要实现获取特定用户信息的逻辑
    # 暂时返回一个示例响应
    if user_id == 1:
        return UserResponse(
            id=1,
            username="example1",
            email="example1@example.com",
            full_name="示例用户1",
            is_active=True
        )
    else:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )


@router.put("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: int,
    user_data: dict,
    db: AsyncSession = Depends(get_db),
    current_user: UserResponse = Depends(get_current_user)
):
    """更新用户信息"""
    # 这里需要实现更新用户信息的逻辑
    # 暂时返回一个示例响应
    if user_id == 1:
        return UserResponse(
            id=1,
            username=user_data.get("username", "example1"),
            email=user_data.get("email", "example1@example.com"),
            full_name=user_data.get("full_name", "示例用户1"),
            is_active=user_data.get("is_active", True)
        )
    else:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
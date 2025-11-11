from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from datetime import datetime

from app.core.database import get_db
from app.schemas.auth import UserResponse
from app.schemas.reminders import ReminderCreate, ReminderResponse, ReminderUpdate
from app.services.auth import get_current_user
from app.services.reminders import create_reminder, get_reminders, get_reminder, update_reminder, delete_reminder, complete_reminder as complete_reminder_service

router = APIRouter()


@router.post("/", response_model=ReminderResponse, status_code=status.HTTP_201_CREATED)
async def create_new_reminder(
    reminder_data: ReminderCreate,
    db: AsyncSession = Depends(get_db),
    current_user: UserResponse = Depends(get_current_user)
):
    """创建新提醒"""
    reminder = await create_reminder(db, reminder_data, current_user.id)
    return reminder


@router.get("/", response_model=List[ReminderResponse])
async def read_reminders(
    skip: int = 0,
    limit: int = 100,
    status_filter: str = None,
    db: AsyncSession = Depends(get_db),
    current_user: UserResponse = Depends(get_current_user)
):
    """获取提醒列表"""
    reminders = await get_reminders(db, current_user.id, skip, limit, status_filter)
    return reminders


@router.get("/upcoming", response_model=List[ReminderResponse])
async def read_upcoming_reminders(
    hours: int = 24,
    db: AsyncSession = Depends(get_db),
    current_user: UserResponse = Depends(get_current_user)
):
    """获取即将到来的提醒"""
    # 这里需要实现获取即将到来的提醒逻辑
    # 暂时返回一个示例响应
    return [
        ReminderResponse(
            id=1,
            title="会议提醒",
            description="下午3点团队会议",
            reminder_time=datetime.now(),
            is_active=True,
            user_id=current_user.id
        ),
        ReminderResponse(
            id=2,
            title="文档截止日期",
            description="项目文档提交截止",
            reminder_time=datetime.now(),
            is_active=True,
            user_id=current_user.id
        )
    ]


@router.get("/{reminder_id}", response_model=ReminderResponse)
async def read_reminder(
    reminder_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: UserResponse = Depends(get_current_user)
):
    """获取特定提醒"""
    reminder = await get_reminder(db, reminder_id, current_user.id)
    if not reminder:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="提醒不存在"
        )
    return reminder


@router.put("/{reminder_id}", response_model=ReminderResponse)
async def update_reminder_item(
    reminder_id: int,
    reminder_data: ReminderUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: UserResponse = Depends(get_current_user)
):
    """更新提醒"""
    reminder = await update_reminder(db, reminder_id, reminder_data, current_user.id)
    if not reminder:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="提醒不存在"
        )
    return reminder


@router.delete("/{reminder_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_reminder_item(
    reminder_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: UserResponse = Depends(get_current_user)
):
    """删除提醒"""
    success = await delete_reminder(db, reminder_id, current_user.id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="提醒不存在"
        )


@router.post("/{reminder_id}/complete", response_model=ReminderResponse)
async def complete_reminder(
    reminder_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: UserResponse = Depends(get_current_user)
):
    """标记提醒为已完成"""
    reminder = await complete_reminder_service(db, reminder_id, current_user.id)
    if not reminder:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="提醒不存在"
        )
    return reminder
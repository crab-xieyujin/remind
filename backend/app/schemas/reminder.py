from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, Field
from app.models.reminder import ReminderType, ReminderStatus


class ReminderBase(BaseModel):
    title: str = Field(..., description="提醒标题")
    description: Optional[str] = Field(None, description="提醒描述")
    reminder_time: datetime = Field(..., description="提醒时间")
    reminder_type: ReminderType = Field(ReminderType.ONE_TIME, description="提醒类型")
    recurring_pattern: Optional[str] = Field(None, description="重复模式")
    priority: int = Field(1, ge=1, le=5, description="优先级(1-5)")


class ReminderCreate(ReminderBase):
    pass


class ReminderUpdate(BaseModel):
    title: Optional[str] = Field(None, description="提醒标题")
    description: Optional[str] = Field(None, description="提醒描述")
    reminder_time: Optional[datetime] = Field(None, description="提醒时间")
    reminder_type: Optional[ReminderType] = Field(None, description="提醒类型")
    status: Optional[ReminderStatus] = Field(None, description="提醒状态")
    recurring_pattern: Optional[str] = Field(None, description="重复模式")
    priority: Optional[int] = Field(None, ge=1, le=5, description="优先级(1-5)")
    snooze_until: Optional[datetime] = Field(None, description="推迟到")


class ReminderResponse(ReminderBase):
    id: int
    user_id: int
    status: ReminderStatus
    is_active: bool
    snooze_until: Optional[datetime] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ReminderLog(BaseModel):
    id: int
    reminder_id: int
    action: str
    message: Optional[str] = None
    response: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True
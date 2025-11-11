from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class ReminderBase(BaseModel):
    title: str = Field(..., description="提醒标题")
    description: Optional[str] = Field(None, description="提醒描述")
    due_date: datetime = Field(..., description="提醒时间")
    priority: str = Field("medium", description="优先级: low, medium, high")
    is_completed: bool = Field(False, description="是否已完成")
    tags: Optional[List[str]] = Field(default_factory=list, description="标签")


class ReminderCreate(ReminderBase):
    knowledge_id: Optional[int] = Field(None, description="关联的知识ID")
    pass


class ReminderUpdate(BaseModel):
    title: Optional[str] = Field(None, description="提醒标题")
    description: Optional[str] = Field(None, description="提醒描述")
    due_date: Optional[datetime] = Field(None, description="提醒时间")
    priority: Optional[str] = Field(None, description="优先级")
    is_completed: Optional[bool] = Field(None, description="是否已完成")
    tags: Optional[List[str]] = Field(None, description="标签")


class ReminderResponse(ReminderBase):
    id: int
    user_id: int
    knowledge_id: Optional[int] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class ReminderPostpone(BaseModel):
    new_due_date: datetime = Field(..., description="新的提醒时间")
    reason: Optional[str] = Field(None, description="推迟原因")


class ReminderLog(BaseModel):
    id: int
    reminder_id: int
    action: str  # created, updated, postponed, completed, cancelled
    action_date: datetime
    details: Optional[str] = None
    
    class Config:
        from_attributes = True
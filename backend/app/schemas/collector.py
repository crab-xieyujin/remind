from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field
from app.models.collector import CollectorType, CollectorStatus


class CollectorBase(BaseModel):
    name: str = Field(..., description="收集器名称")
    description: Optional[str] = Field(None, description="收集器描述")
    collector_type: CollectorType = Field(..., description="收集器类型")
    config: Dict[str, Any] = Field(..., description="收集器配置")
    schedule: Optional[str] = Field(None, description="执行计划")
    is_active: bool = Field(True, description="是否激活")


class CollectorCreate(CollectorBase):
    pass


class CollectorUpdate(BaseModel):
    name: Optional[str] = Field(None, description="收集器名称")
    description: Optional[str] = Field(None, description="收集器描述")
    collector_type: Optional[CollectorType] = Field(None, description="收集器类型")
    config: Optional[Dict[str, Any]] = Field(None, description="收集器配置")
    schedule: Optional[str] = Field(None, description="执行计划")
    is_active: Optional[bool] = Field(None, description="是否激活")


class CollectorResponse(CollectorBase):
    id: int
    user_id: int
    status: CollectorStatus
    last_run_at: Optional[datetime] = None
    next_run_at: Optional[datetime] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class CollectorRun(BaseModel):
    id: int
    collector_id: int
    status: str
    started_at: datetime
    completed_at: Optional[datetime] = None
    items_collected: int = 0
    error_message: Optional[str] = None

    class Config:
        from_attributes = True


class CollectionItem(BaseModel):
    id: int
    collector_run_id: int
    title: str
    content: str
    source_url: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None
    knowledge_id: Optional[int] = None
    created_at: datetime

    class Config:
        from_attributes = True
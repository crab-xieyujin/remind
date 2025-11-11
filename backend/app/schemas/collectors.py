from datetime import datetime
from typing import Dict, List, Optional, Any
from pydantic import BaseModel, Field


class CollectorBase(BaseModel):
    name: str = Field(..., description="收集器名称")
    description: Optional[str] = Field(None, description="收集器描述")
    source_type: str = Field(..., description="源类型: rss, api, web, email")
    source_config: Dict[str, Any] = Field(..., description="源配置")
    is_active: bool = Field(True, description="是否激活")
    collection_interval: int = Field(3600, description="收集间隔(秒)")


class CollectorCreate(CollectorBase):
    pass


class CollectorUpdate(BaseModel):
    name: Optional[str] = Field(None, description="收集器名称")
    description: Optional[str] = Field(None, description="收集器描述")
    source_config: Optional[Dict[str, Any]] = Field(None, description="源配置")
    is_active: Optional[bool] = Field(None, description="是否激活")
    collection_interval: Optional[int] = Field(None, description="收集间隔(秒)")


class CollectorResponse(CollectorBase):
    id: int
    user_id: int
    created_at: datetime
    updated_at: datetime
    last_run: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class CollectionItemBase(BaseModel):
    title: str = Field(..., description="收集项标题")
    content: str = Field(..., description="收集项内容")
    source_url: Optional[str] = Field(None, description="源URL")
    extra_data: Optional[Dict[str, Any]] = Field(default_factory=dict, description="额外数据")


class CollectionItemCreate(CollectionItemBase):
    collector_id: int = Field(..., description="收集器ID")


class CollectionItemResponse(CollectionItemBase):
    id: int
    collector_id: int
    created_at: datetime
    processed: bool = Field(False, description="是否已处理")
    
    class Config:
        from_attributes = True


class CollectorRun(BaseModel):
    success: bool = Field(..., description="运行是否成功")
    items_collected: int = Field(0, description="收集到的项目数")
    errors: Optional[List[str]] = Field(default_factory=list, description="错误信息")
    run_time: Optional[datetime] = Field(None, description="运行时间")


class CollectorConfig(BaseModel):
    type: str = Field(..., description="收集器类型")
    config: Dict[str, Any] = Field(..., description="配置参数")
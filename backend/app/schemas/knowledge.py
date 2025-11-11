from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field


class KnowledgeBase(BaseModel):
    title: str = Field(..., description="知识条目标题")
    content: str = Field(..., description="知识条目内容")
    summary: Optional[str] = Field(None, description="知识条目摘要")
    tags: Optional[List[str]] = Field(default=[], description="标签列表")
    source: Optional[str] = Field(None, description="来源URL或文件名")
    source_type: Optional[str] = Field(None, description="来源类型：text, web, document等")
    is_public: Optional[bool] = Field(False, description="是否公开")


class KnowledgeCreate(KnowledgeBase):
    pass


class KnowledgeUpdate(BaseModel):
    title: Optional[str] = Field(None, description="知识条目标题")
    content: Optional[str] = Field(None, description="知识条目内容")
    summary: Optional[str] = Field(None, description="知识条目摘要")
    tags: Optional[List[str]] = Field(None, description="标签列表")
    source: Optional[str] = Field(None, description="来源URL或文件名")
    source_type: Optional[str] = Field(None, description="来源类型：text, web, document等")
    is_public: Optional[bool] = Field(None, description="是否公开")


class KnowledgeResponse(KnowledgeBase):
    id: int
    user_id: int
    embedding_id: Optional[str] = None
    extra_data: Optional[Dict[str, Any]] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class KnowledgeSearch(BaseModel):
    query: str = Field(..., description="搜索查询")
    limit: Optional[int] = Field(10, description="返回结果数量限制")
    tags: Optional[List[str]] = Field(None, description="按标签过滤")
    source_type: Optional[str] = Field(None, description="按来源类型过滤")


class KnowledgeSearchResult(BaseModel):
    id: int
    title: str
    content: str
    summary: Optional[str]
    tags: List[str]
    source: Optional[str]
    source_type: Optional[str]
    relevance_score: float
    created_at: datetime

    class Config:
        from_attributes = True
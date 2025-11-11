from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, JSON
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from app.core.database import Base


class Knowledge(Base):
    __tablename__ = "knowledge"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)
    summary = Column(Text)
    tags = Column(JSON, default=list)  # 存储标签列表
    source = Column(String(200))  # 来源URL或文件名
    source_type = Column(String(50))  # 来源类型：text, web, document等
    embedding_id = Column(String(100))  # 向量数据库中的ID
    extra_data = Column(JSON, default=dict)  # 额外的元数据
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # 关系
    owner = relationship("User", back_populates="knowledge_items")
    reminder_links = relationship("KnowledgeReminderLink", back_populates="knowledge")


class KnowledgeReminderLink(Base):
    __tablename__ = "knowledge_reminder_links"

    id = Column(Integer, primary_key=True, index=True)
    knowledge_id = Column(Integer, ForeignKey("knowledge.id"), nullable=False)
    reminder_id = Column(Integer, ForeignKey("reminders.id"), nullable=False)
    relevance_score = Column(Integer, default=1)  # 1-5，相关性评分
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # 关系
    knowledge = relationship("Knowledge", back_populates="reminder_links")
    reminder = relationship("Reminder", back_populates="knowledge_links")
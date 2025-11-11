from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, Boolean, JSON, Enum
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum

from app.core.database import Base


class CollectorType(str, enum.Enum):
    WEB_SCRAPER = "web_scraper"  # 网页采集器
    RSS_READER = "rss_reader"  # RSS阅读器
    EMAIL_READER = "email_reader"  # 邮件采集器
    DOCUMENT_PROCESSOR = "document_processor"  # 文档处理器
    API_COLLECTOR = "api_collector"  # API采集器
    SOCIAL_MEDIA = "social_media"  # 社交媒体采集器


class CollectorStatus(str, enum.Enum):
    ACTIVE = "active"  # 活跃
    INACTIVE = "inactive"  # 非活跃
    ERROR = "error"  # 错误
    RUNNING = "running"  # 运行中


class Collector(Base):
    __tablename__ = "collectors"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    description = Column(Text)
    collector_type = Column(Enum(CollectorType), nullable=False)
    status = Column(Enum(CollectorStatus), default=CollectorStatus.INACTIVE)
    config = Column(JSON, default=dict)  # 采集器配置
    schedule = Column(String(100))  # Cron表达式
    last_run = Column(DateTime(timezone=True))
    next_run = Column(DateTime(timezone=True))
    is_active = Column(Boolean, default=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # 关系
    owner = relationship("User", back_populates="collectors")
    runs = relationship("CollectorRun", back_populates="collector")


class CollectorRun(Base):
    __tablename__ = "collector_runs"

    id = Column(Integer, primary_key=True, index=True)
    collector_id = Column(Integer, ForeignKey("collectors.id"), nullable=False)
    status = Column(String(50), nullable=False)  # running, completed, failed
    started_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True))
    items_collected = Column(Integer, default=0)
    items_processed = Column(Integer, default=0)
    error_message = Column(Text)
    run_log = Column(Text)  # 运行日志

    # 关系
    collector = relationship("Collector", back_populates="runs")


class CollectionItem(Base):
    __tablename__ = "collection_items"

    id = Column(Integer, primary_key=True, index=True)
    collector_id = Column(Integer, ForeignKey("collectors.id"), nullable=False)
    run_id = Column(Integer, ForeignKey("collector_runs.id"))
    title = Column(String(200))
    content = Column(Text)
    source_url = Column(String(500))
    source_metadata = Column(JSON, default=dict)  # 来源元数据
    processed = Column(Boolean, default=False)  # 是否已处理为知识条目
    knowledge_id = Column(Integer, ForeignKey("knowledge.id"))  # 关联的知识条目ID
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # 关系
    collector = relationship("Collector")
    run = relationship("CollectorRun")
    knowledge = relationship("Knowledge")
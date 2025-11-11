from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, Boolean, Enum
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum

from app.core.database import Base


class ReminderType(str, enum.Enum):
    ONE_TIME = "one_time"  # 一次性提醒
    RECURRING = "recurring"  # 重复提醒
    CONTEXTUAL = "contextual"  # 上下文相关提醒


class ReminderStatus(str, enum.Enum):
    PENDING = "pending"  # 待处理
    COMPLETED = "completed"  # 已完成
    CANCELLED = "cancelled"  # 已取消
    SNOOZED = "snoozed"  # 已推迟


class Reminder(Base):
    __tablename__ = "reminders"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text)
    reminder_time = Column(DateTime(timezone=True), nullable=False)
    reminder_type = Column(Enum(ReminderType), default=ReminderType.ONE_TIME)
    status = Column(Enum(ReminderStatus), default=ReminderStatus.PENDING)
    is_active = Column(Boolean, default=True)
    recurring_pattern = Column(String(100))  # Cron表达式或自然语言描述
    snooze_until = Column(DateTime(timezone=True))
    priority = Column(Integer, default=1)  # 1-5，优先级
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # 关系
    owner = relationship("User", back_populates="reminders")
    knowledge_links = relationship("KnowledgeReminderLink", back_populates="reminder")


class ReminderLog(Base):
    __tablename__ = "reminder_logs"

    id = Column(Integer, primary_key=True, index=True)
    reminder_id = Column(Integer, ForeignKey("reminders.id"), nullable=False)
    action = Column(String(50), nullable=False)  # sent, completed, snoozed等
    message = Column(Text)  # 提醒消息内容
    response = Column(Text)  # 用户响应或系统响应
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # 关系
    reminder = relationship("Reminder")
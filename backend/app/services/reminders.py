from datetime import datetime
from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import desc, select

from app.models.reminder import Reminder, ReminderLog as ReminderLogModel
from app.schemas.reminders import (
    ReminderCreate, ReminderUpdate, ReminderPostpone, 
    ReminderResponse, ReminderLog as ReminderLogSchema
)


async def get_reminders(
    db: AsyncSession, 
    user_id: int, 
    skip: int = 0, 
    limit: int = 100,
    is_completed: Optional[bool] = None,
    priority: Optional[str] = None
) -> List[Reminder]:
    """获取提醒列表"""
    query = select(Reminder).filter(Reminder.user_id == user_id)
    
    if is_completed is not None:
        query = query.filter(Reminder.is_completed == is_completed)
    
    if priority:
        query = query.filter(Reminder.priority == priority)
    
    query = query.order_by(desc(Reminder.due_date)).offset(skip).limit(limit)
    
    result = await db.execute(query)
    return result.scalars().all()


async def get_reminder(db: AsyncSession, reminder_id: int, user_id: int) -> Optional[Reminder]:
    """获取单个提醒"""
    query = select(Reminder).filter(
        Reminder.id == reminder_id, 
        Reminder.user_id == user_id
    )
    
    result = await db.execute(query)
    return result.scalar_one_or_none()


async def create_reminder(db: AsyncSession, reminder: ReminderCreate, user_id: int) -> Reminder:
    """创建提醒"""
    db_reminder = Reminder(
        title=reminder.title,
        description=reminder.description,
        due_date=reminder.due_date,
        priority=reminder.priority,
        is_completed=reminder.is_completed,
        tags=reminder.tags,
        knowledge_id=reminder.knowledge_id,
        user_id=user_id
    )
    db.add(db_reminder)
    await db.commit()
    await db.refresh(db_reminder)
    
    # 记录创建日志
    await _log_reminder_action(
        db, 
        db_reminder.id, 
        "created", 
        f"创建提醒: {reminder.title}"
    )
    
    return db_reminder


async def update_reminder(
    db: AsyncSession, 
    reminder_id: int, 
    reminder_update: ReminderUpdate, 
    user_id: int
) -> Optional[Reminder]:
    """更新提醒"""
    db_reminder = await get_reminder(db, reminder_id, user_id)
    if not db_reminder:
        return None
    
    update_data = reminder_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_reminder, field, value)
    
    await db.commit()
    await db.refresh(db_reminder)
    
    # 记录更新日志
    await _log_reminder_action(
        db, 
        db_reminder.id, 
        "updated", 
        f"更新提醒: {db_reminder.title}"
    )
    
    return db_reminder


async def delete_reminder(db: AsyncSession, reminder_id: int, user_id: int) -> bool:
    """删除提醒"""
    db_reminder = await get_reminder(db, reminder_id, user_id)
    if not db_reminder:
        return False
    
    title = db_reminder.title
    await db.delete(db_reminder)
    await db.commit()
    
    # 记录删除日志
    await _log_reminder_action(
        db, 
        reminder_id, 
        "cancelled", 
        f"取消提醒: {title}"
    )
    
    return True


async def postpone_reminder(
    db: AsyncSession, 
    reminder_id: int, 
    postpone_data: ReminderPostpone, 
    user_id: int
) -> Optional[Reminder]:
    """推迟提醒"""
    db_reminder = await get_reminder(db, reminder_id, user_id)
    if not db_reminder:
        return None
    
    old_date = db_reminder.due_date
    db_reminder.due_date = postpone_data.new_due_date
    await db.commit()
    await db.refresh(db_reminder)
    
    # 记录推迟日志
    reason = postpone_data.reason or "未提供原因"
    await _log_reminder_action(
        db, 
        db_reminder.id, 
        "postponed", 
        f"提醒从 {old_date} 推迟到 {postpone_data.new_due_date}，原因: {reason}"
    )
    
    return db_reminder


async def complete_reminder(db: AsyncSession, reminder_id: int, user_id: int) -> Optional[Reminder]:
    """完成提醒"""
    db_reminder = await get_reminder(db, reminder_id, user_id)
    if not db_reminder:
        return None
    
    db_reminder.is_completed = True
    await db.commit()
    await db.refresh(db_reminder)
    
    # 记录完成日志
    await _log_reminder_action(
        db, 
        db_reminder.id, 
        "completed", 
        f"完成提醒: {db_reminder.title}"
    )
    
    return db_reminder


async def get_reminder_logs(
    db: AsyncSession, 
    reminder_id: int, 
    user_id: int
) -> List[ReminderLogModel]:
    """获取提醒日志"""
    # 首先验证提醒属于该用户
    db_reminder = await get_reminder(db, reminder_id, user_id)
    if not db_reminder:
        return []
    
    query = select(ReminderLogModel).filter(
        ReminderLogModel.reminder_id == reminder_id
    ).order_by(desc(ReminderLogModel.action_date))
    
    result = await db.execute(query)
    return result.scalars().all()


async def _log_reminder_action(
    db: AsyncSession, 
    reminder_id: int, 
    action: str, 
    details: str
) -> None:
    """记录提醒操作日志"""
    log_entry = ReminderLogModel(
        reminder_id=reminder_id,
        action=action,
        action_date=datetime.utcnow(),
        details=details
    )
    db.add(log_entry)
    await db.commit()
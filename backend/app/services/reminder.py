from typing import List, Optional
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, desc
from app.models.reminder import Reminder, ReminderLog, ReminderStatus
from app.models.user import User
from app.schemas.reminder import ReminderCreate, ReminderUpdate


def get_reminder(db: Session, reminder_id: int, user_id: int) -> Optional[Reminder]:
    """获取单个提醒"""
    return db.query(Reminder).filter(
        and_(Reminder.id == reminder_id, Reminder.user_id == user_id)
    ).first()


def get_reminder_list(
    db: Session, 
    user_id: int, 
    skip: int = 0, 
    limit: int = 100,
    status: Optional[ReminderStatus] = None,
    upcoming: Optional[bool] = None
) -> List[Reminder]:
    """获取提醒列表"""
    query = db.query(Reminder).filter(Reminder.user_id == user_id)
    
    if status:
        query = query.filter(Reminder.status == status)
    
    if upcoming:
        # 获取即将到来的提醒（未来24小时内）
        now = datetime.utcnow()
        tomorrow = now + timedelta(days=1)
        query = query.filter(
            and_(
                Reminder.reminder_time >= now,
                Reminder.reminder_time <= tomorrow,
                Reminder.status == ReminderStatus.PENDING
            )
        )
    
    return query.order_by(Reminder.reminder_time).offset(skip).limit(limit).all()


def create_reminder(db: Session, reminder: ReminderCreate, user_id: int) -> Reminder:
    """创建提醒"""
    db_reminder = Reminder(
        title=reminder.title,
        description=reminder.description,
        reminder_time=reminder.reminder_time,
        reminder_type=reminder.reminder_type,
        recurring_pattern=reminder.recurring_pattern,
        priority=reminder.priority,
        user_id=user_id
    )
    db.add(db_reminder)
    db.commit()
    db.refresh(db_reminder)
    return db_reminder


def update_reminder(
    db: Session, 
    reminder_id: int, 
    reminder: ReminderUpdate, 
    user_id: int
) -> Optional[Reminder]:
    """更新提醒"""
    db_reminder = get_reminder(db, reminder_id, user_id)
    if not db_reminder:
        return None
    
    update_data = reminder.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_reminder, key, value)
    
    db.commit()
    db.refresh(db_reminder)
    return db_reminder


def delete_reminder(db: Session, reminder_id: int, user_id: int) -> bool:
    """删除提醒"""
    db_reminder = get_reminder(db, reminder_id, user_id)
    if not db_reminder:
        return False
    
    db.delete(db_reminder)
    db.commit()
    return True


def snooze_reminder(
    db: Session, 
    reminder_id: int, 
    user_id: int, 
    snooze_until: datetime
) -> Optional[Reminder]:
    """推迟提醒"""
    db_reminder = get_reminder(db, reminder_id, user_id)
    if not db_reminder:
        return None
    
    db_reminder.snooze_until = snooze_until
    db.commit()
    db.refresh(db_reminder)
    return db_reminder


def complete_reminder(db: Session, reminder_id: int, user_id: int) -> Optional[Reminder]:
    """完成提醒"""
    db_reminder = get_reminder(db, reminder_id, user_id)
    if not db_reminder:
        return None
    
    db_reminder.status = ReminderStatus.COMPLETED
    db.commit()
    db.refresh(db_reminder)
    return db_reminder


def cancel_reminder(db: Session, reminder_id: int, user_id: int) -> Optional[Reminder]:
    """取消提醒"""
    db_reminder = get_reminder(db, reminder_id, user_id)
    if not db_reminder:
        return None
    
    db_reminder.status = ReminderStatus.CANCELLED
    db.commit()
    db.refresh(db_reminder)
    return db_reminder


def create_reminder_log(
    db: Session, 
    reminder_id: int, 
    action: str, 
    message: Optional[str] = None,
    response: Optional[str] = None
) -> ReminderLog:
    """创建提醒日志"""
    log = ReminderLog(
        reminder_id=reminder_id,
        action=action,
        message=message,
        response=response
    )
    db.add(log)
    db.commit()
    db.refresh(log)
    return log


def get_reminder_logs(db: Session, reminder_id: int, user_id: int) -> List[ReminderLog]:
    """获取提醒日志"""
    # 首先验证提醒属于该用户
    reminder = get_reminder(db, reminder_id, user_id)
    if not reminder:
        return []
    
    return db.query(ReminderLog).filter(
        ReminderLog.reminder_id == reminder_id
    ).order_by(desc(ReminderLog.created_at)).all()


def get_pending_reminders(db: Session) -> List[Reminder]:
    """获取所有待处理的提醒（用于定时任务）"""
    now = datetime.utcnow()
    return db.query(Reminder).filter(
        and_(
            Reminder.status == ReminderStatus.PENDING,
            Reminder.reminder_time <= now,
            or_(
                Reminder.snooze_until.is_(None),
                Reminder.snooze_until <= now
            )
        )
    ).all()
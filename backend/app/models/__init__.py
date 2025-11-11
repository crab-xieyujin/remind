# 导入所有模型，以便Alembic能够检测到它们
from app.models.user import User
from app.models.knowledge import Knowledge, KnowledgeReminderLink
from app.models.reminder import Reminder, ReminderLog
from app.models.collector import Collector, CollectionItem, CollectorRun
from app.models.auth_account import AuthAccount, EmailVerification, PhoneVerification

__all__ = [
    "User",
    "Knowledge",
    "KnowledgeReminderLink",
    "Reminder",
    "ReminderLog",
    "Collector",
    "CollectionItem",
    "CollectorRun",
    "AuthAccount",
    "EmailVerification",
    "PhoneVerification",
]
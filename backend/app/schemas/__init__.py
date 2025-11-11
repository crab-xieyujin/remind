# 导入所有模式
from .auth import Token, TokenData, UserCreate, UserResponse
from .user import User, UserUpdate
from .knowledge import KnowledgeBase, KnowledgeCreate, KnowledgeUpdate, KnowledgeResponse, KnowledgeSearch, KnowledgeSearchResult
from .reminders import ReminderBase, ReminderCreate, ReminderUpdate, ReminderResponse, ReminderPostpone, ReminderLog
from .collectors import CollectorBase, CollectorCreate, CollectorUpdate, CollectorResponse, CollectionItemBase, CollectionItemCreate, CollectionItemResponse, CollectorRun

# 定义__all__列表
__all__ = [
    # 认证相关
    "Token",
    "TokenData",
    
    # 用户相关
    "User",
    "UserCreate",
    "UserUpdate",
    "UserResponse",
    
    # 知识相关
    "KnowledgeBase",
    "KnowledgeCreate",
    "KnowledgeUpdate",
    "KnowledgeResponse",
    "KnowledgeSearch",
    "KnowledgeSearchResult",
    
    # 提醒相关
    "ReminderBase",
    "ReminderCreate",
    "ReminderUpdate",
    "ReminderResponse",
    "ReminderPostpone",
    "ReminderLog",
    
    # 收集器相关
    "CollectorBase",
    "CollectorCreate",
    "CollectorUpdate",
    "CollectorResponse",
    "CollectionItemBase",
    "CollectionItemCreate",
    "CollectionItemResponse",
    "CollectorRun",
]
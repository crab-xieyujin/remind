"""
数据库初始化脚本
"""
import asyncio
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

from app.core.database import engine, Base, AsyncSessionLocal
from app.models.user import User
from app.models.knowledge import Knowledge, KnowledgeReminderLink
from app.models.reminder import Reminder, ReminderLog
from app.models.collector import Collector, CollectorRun, CollectionItem


async def init_db():
    """初始化数据库"""
    async with engine.begin() as conn:
        # 创建所有表
        await conn.run_sync(Base.metadata.create_all)
    
    # 创建会话
    async with AsyncSessionLocal() as session:
        # 检查是否已有管理员用户
        result = await session.execute(
            text("SELECT * FROM users WHERE username = 'admin'")
        )
        admin_user = result.fetchone()
        
        if not admin_user:
            # 创建默认管理员用户
            from app.services.auth import get_password_hash
            admin = User(
                username="admin",
                email="admin@remind.local",
                hashed_password=get_password_hash("admin123"),
                is_active=True,
                is_superuser=True,
                full_name="系统管理员"
            )
            session.add(admin)
            await session.commit()
            print("创建默认管理员用户: admin/admin123")
        else:
            print("管理员用户已存在")


if __name__ == "__main__":
    asyncio.run(init_db())
    print("数据库初始化完成")
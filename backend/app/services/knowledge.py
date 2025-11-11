from typing import List, Optional, Dict, Any
from fastapi import UploadFile
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import and_, or_, desc, select
from app.models.knowledge import Knowledge, KnowledgeReminderLink
from app.models.user import User
from app.schemas.knowledge import KnowledgeCreate, KnowledgeUpdate, KnowledgeSearch


async def get_knowledge(db: AsyncSession, knowledge_id: int, user_id: int) -> Optional[Knowledge]:
    """获取单个知识条目"""
    result = await db.execute(
        select(Knowledge).where(
            and_(Knowledge.id == knowledge_id, Knowledge.user_id == user_id)
        )
    )
    return result.scalar_one_or_none()


async def get_knowledge_list(
    db: AsyncSession, 
    user_id: int, 
    skip: int = 0, 
    limit: int = 100,
    tags: Optional[List[str]] = None,
    source_type: Optional[str] = None
) -> List[Knowledge]:
    """获取知识条目列表"""
    query = select(Knowledge).where(Knowledge.user_id == user_id)
    
    if tags:
        # 简单的标签过滤，实际应用中可能需要更复杂的查询
        for tag in tags:
            query = query.where(Knowledge.tags.contains([tag]))
    
    if source_type:
        query = query.where(Knowledge.source_type == source_type)
    
    query = query.order_by(desc(Knowledge.created_at)).offset(skip).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()


async def create_knowledge(db: AsyncSession, knowledge: KnowledgeCreate, user_id: int) -> Knowledge:
    """创建知识条目"""
    db_knowledge = Knowledge(
        title=knowledge.title,
        content=knowledge.content,
        summary=knowledge.summary,
        tags=knowledge.tags or [],
        source=knowledge.source,
        source_type=knowledge.source_type,
        user_id=user_id
    )
    db.add(db_knowledge)
    await db.commit()
    await db.refresh(db_knowledge)
    return db_knowledge


async def update_knowledge(
    db: AsyncSession, 
    knowledge_id: int, 
    knowledge: KnowledgeUpdate, 
    user_id: int
) -> Optional[Knowledge]:
    """更新知识条目"""
    db_knowledge = await get_knowledge(db, knowledge_id, user_id)
    if not db_knowledge:
        return None
    
    update_data = knowledge.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_knowledge, key, value)
    
    await db.commit()
    await db.refresh(db_knowledge)
    return db_knowledge


async def delete_knowledge(db: AsyncSession, knowledge_id: int, user_id: int) -> bool:
    """删除知识条目"""
    db_knowledge = await get_knowledge(db, knowledge_id, user_id)
    if not db_knowledge:
        return False
    
    await db.delete(db_knowledge)
    await db.commit()
    return True


async def search_knowledge(db: AsyncSession, query: str, user_id: int, limit: int = 10) -> List[Knowledge]:
    """搜索知识条目"""
    db_query = select(Knowledge).where(Knowledge.user_id == user_id)
    
    # 简单的文本搜索，实际应用中可能需要使用全文搜索或向量搜索
    db_query = db_query.where(
        or_(
            Knowledge.title.contains(query),
            Knowledge.content.contains(query),
            Knowledge.summary.contains(query)
        )
    )
    
    db_query = db_query.order_by(desc(Knowledge.created_at)).limit(limit)
    result = await db.execute(db_query)
    return result.scalars().all()


async def process_document(db: AsyncSession, file: UploadFile, user_id: int) -> Knowledge:
    """处理上传的文档"""
    # 读取文件内容
    content = await file.read()
    
    # 简单处理，实际应用中可能需要根据文件类型进行不同的处理
    if file.content_type == "text/plain":
        text_content = content.decode("utf-8")
    elif file.content_type == "application/pdf":
        # 这里需要实现PDF文本提取
        text_content = "PDF文档内容提取功能待实现"
    elif file.content_type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
        # 这里需要实现Word文档文本提取
        text_content = "Word文档内容提取功能待实现"
    else:
        text_content = "不支持的文档类型"
    
    # 创建知识条目
    knowledge = Knowledge(
        title=file.filename,
        content=text_content,
        source_type="document",
        source=file.filename,
        user_id=user_id
    )
    
    db.add(knowledge)
    await db.commit()
    await db.refresh(knowledge)
    return knowledge


async def link_knowledge_to_reminder(
    db: AsyncSession, 
    knowledge_id: int, 
    reminder_id: int, 
    relevance_score: float = 1.0
) -> KnowledgeReminderLink:
    """关联知识条目与提醒"""
    link = KnowledgeReminderLink(
        knowledge_id=knowledge_id,
        reminder_id=reminder_id,
        relevance_score=relevance_score
    )
    db.add(link)
    await db.commit()
    await db.refresh(link)
    return link


async def unlink_knowledge_from_reminder(
    db: AsyncSession, 
    knowledge_id: int, 
    reminder_id: int
) -> bool:
    """取消知识条目与提醒的关联"""
    result = await db.execute(
        select(KnowledgeReminderLink).where(
            and_(
                KnowledgeReminderLink.knowledge_id == knowledge_id,
                KnowledgeReminderLink.reminder_id == reminder_id
            )
        )
    )
    link = result.scalar_one_or_none()
    
    if not link:
        return False
    
    await db.delete(link)
    await db.commit()
    return True
from datetime import datetime
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.models.collector import Collector, CollectionItem
from app.schemas.collectors import (
    CollectorCreate, CollectorUpdate, CollectorResponse,
    CollectionItemCreate, CollectionItemResponse, CollectorRun
)


async def get_collectors(
    db: Session, 
    user_id: int, 
    skip: int = 0, 
    limit: int = 100,
    is_active: Optional[bool] = None
) -> List[Collector]:
    """获取收集器列表"""
    query = db.query(Collector).filter(Collector.user_id == user_id)
    
    if is_active is not None:
        query = query.filter(Collector.is_active == is_active)
    
    return query.order_by(desc(Collector.created_at)).offset(skip).limit(limit).all()


async def get_collector(db: Session, collector_id: int, user_id: int) -> Optional[Collector]:
    """获取单个收集器"""
    return db.query(Collector).filter(
        Collector.id == collector_id, 
        Collector.user_id == user_id
    ).first()


async def create_collector(db: Session, collector: CollectorCreate, user_id: int) -> Collector:
    """创建收集器"""
    db_collector = Collector(
        name=collector.name,
        description=collector.description,
        source_type=collector.source_type,
        source_config=collector.source_config,
        is_active=collector.is_active,
        collection_interval=collector.collection_interval,
        user_id=user_id
    )
    db.add(db_collector)
    db.commit()
    db.refresh(db_collector)
    return db_collector


async def update_collector(
    db: Session, 
    collector_id: int, 
    collector_update: CollectorUpdate, 
    user_id: int
) -> Optional[Collector]:
    """更新收集器"""
    db_collector = await get_collector(db, collector_id, user_id)
    if not db_collector:
        return None
    
    update_data = collector_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_collector, field, value)
    
    db.commit()
    db.refresh(db_collector)
    return db_collector


async def delete_collector(db: Session, collector_id: int, user_id: int) -> bool:
    """删除收集器"""
    db_collector = await get_collector(db, collector_id, user_id)
    if not db_collector:
        return False
    
    # 删除关联的收集项
    db.query(CollectionItem).filter(CollectionItem.collector_id == collector_id).delete()
    
    db.delete(db_collector)
    db.commit()
    return True


async def run_collector(db: Session, collector_id: int, user_id: int) -> CollectorRun:
    """运行收集器"""
    db_collector = await get_collector(db, collector_id, user_id)
    if not db_collector:
        return CollectorRun(
            success=False,
            items_collected=0,
            errors=["收集器不存在"],
            run_time=datetime.utcnow()
        )
    
    # 更新最后运行时间
    db_collector.last_run = datetime.utcnow()
    db.commit()
    
    # 这里应该实现实际的收集逻辑
    # 根据source_type调用不同的收集器
    try:
        if db_collector.source_type == "rss":
            items = await _collect_from_rss(db_collector)
        elif db_collector.source_type == "api":
            items = await _collect_from_api(db_collector)
        elif db_collector.source_type == "web":
            items = await _collect_from_web(db_collector)
        elif db_collector.source_type == "email":
            items = await _collect_from_email(db_collector)
        else:
            items = []
            return CollectorRun(
                success=False,
                items_collected=0,
                errors=[f"不支持的收集器类型: {db_collector.source_type}"],
                run_time=datetime.utcnow()
            )
        
        # 保存收集到的项目
        items_collected = 0
        for item_data in items:
            collection_item = CollectionItem(
                title=item_data.get("title", ""),
                content=item_data.get("content", ""),
                source_url=item_data.get("source_url"),
                extra_data=item_data.get("extra_data", {}),
                collector_id=collector_id
            )
            db.add(collection_item)
            items_collected += 1
        
        db.commit()
        
        return CollectorRun(
            success=True,
            items_collected=items_collected,
            errors=[],
            run_time=datetime.utcnow()
        )
    except Exception as e:
        return CollectorRun(
            success=False,
            items_collected=0,
            errors=[str(e)],
            run_time=datetime.utcnow()
        )


async def get_collection_items(
    db: Session, 
    collector_id: int, 
    user_id: int,
    skip: int = 0,
    limit: int = 100,
    processed: Optional[bool] = None
) -> List[CollectionItem]:
    """获取收集项列表"""
    # 首先验证收集器属于该用户
    db_collector = await get_collector(db, collector_id, user_id)
    if not db_collector:
        return []
    
    query = db.query(CollectionItem).filter(CollectionItem.collector_id == collector_id)
    
    if processed is not None:
        query = query.filter(CollectionItem.processed == processed)
    
    return query.order_by(desc(CollectionItem.created_at)).offset(skip).limit(limit).all()


async def get_collection_item(
    db: Session, 
    item_id: int, 
    user_id: int
) -> Optional[CollectionItem]:
    """获取单个收集项"""
    # 通过关联查询验证用户权限
    return db.query(CollectionItem).join(Collector).filter(
        CollectionItem.id == item_id,
        Collector.user_id == user_id
    ).first()


async def mark_item_as_processed(
    db: Session, 
    item_id: int, 
    user_id: int
) -> Optional[CollectionItem]:
    """标记收集项为已处理"""
    db_item = await get_collection_item(db, item_id, user_id)
    if not db_item:
        return None
    
    db_item.processed = True
    db.commit()
    db.refresh(db_item)
    return db_item


# 以下是各种收集器的实现示例，实际应用中需要根据具体需求实现

async def _collect_from_rss(collector: Collector) -> List[Dict[str, Any]]:
    """从RSS源收集数据"""
    import feedparser
    
    source_config = collector.source_config
    rss_url = source_config.get("url")
    
    if not rss_url:
        raise ValueError("RSS URL未配置")
    
    feed = feedparser.parse(rss_url)
    items = []
    
    for entry in feed.entries:
                items.append({
                    "title": entry.title,
                    "content": entry.description if hasattr(entry, "description") else entry.summary,
                    "source_url": entry.link,
                    "extra_data": {
                        "published": entry.published if hasattr(entry, "published") else None,
                        "author": entry.author if hasattr(entry, "author") else None
                    }
                })
    
    return items


async def _collect_from_api(collector: Collector) -> List[Dict[str, Any]]:
    """从API收集数据"""
    import httpx
    
    source_config = collector.source_config
    api_url = source_config.get("url")
    headers = source_config.get("headers", {})
    params = source_config.get("params", {})
    
    if not api_url:
        raise ValueError("API URL未配置")
    
    async with httpx.AsyncClient() as client:
        response = await client.get(api_url, headers=headers, params=params)
        response.raise_for_status()
        
        data = response.json()
        items = []
        
        # 这里需要根据API响应格式进行解析
        # 以下是一个示例，实际应用中需要根据API响应格式调整
        if isinstance(data, list):
            for item in data:
                items.append({
                    "title": item.get("title", ""),
                    "content": item.get("content", ""),
                    "source_url": item.get("url"),
                    "extra_data": item
                })
        elif isinstance(data, dict) and "items" in data:
            for item in data["items"]:
                items.append({
                    "title": item.get("title", ""),
                    "content": item.get("content", ""),
                    "source_url": item.get("url"),
                    "extra_data": item
                })
        
        return items


async def _collect_from_web(collector: Collector) -> List[Dict[str, Any]]:
    """从网页收集数据"""
    import httpx
    from bs4 import BeautifulSoup
    
    source_config = collector.source_config
    web_url = source_config.get("url")
    selector = source_config.get("selector")
    
    if not web_url:
        raise ValueError("网页URL未配置")
    
    async with httpx.AsyncClient() as client:
        response = await client.get(web_url)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, "html.parser")
        items = []
        
        if selector:
            elements = soup.select(selector)
            for element in elements:
                items.append({
                    "title": element.get_text().strip(),
                    "content": element.get_text().strip(),
                    "source_url": web_url,
                    "extra_data": {"html": str(element)}
                })
        else:
            # 如果没有指定选择器，则提取整个页面的主要内容
            title = soup.title.string if soup.title else ""
            content = soup.get_text().strip()
            
            items.append({
                "title": title,
                "content": content,
                "source_url": web_url,
                "extra_data": {"html": response.text}
            })
        
        return items


async def _collect_from_email(collector: Collector) -> List[Dict[str, Any]]:
    """从邮箱收集数据"""
    import imaplib
    import email
    from email.header import decode_header
    
    source_config = collector.source_config
    server = source_config.get("server")
    username = source_config.get("username")
    password = source_config.get("password")
    folder = source_config.get("folder", "INBOX")
    
    if not all([server, username, password]):
        raise ValueError("邮箱配置不完整")
    
    # 连接到IMAP服务器
    imap = imaplib.IMAP4_SSL(server)
    imap.login(username, password)
    imap.select(folder)
    
    # 搜索邮件
    status, messages = imap.search(None, "UNSEEN")  # 只获取未读邮件
    
    items = []
    if status == "OK":
        email_ids = messages[0].split()
        
        for email_id in email_ids:
            status, msg_data = imap.fetch(email_id, "(RFC822)")
            
            if status == "OK":
                raw_email = msg_data[0][1]
                msg = email.message_from_bytes(raw_email)
                
                # 解码邮件主题
                subject = decode_header(msg["Subject"])[0][0]
                if isinstance(subject, bytes):
                    subject = subject.decode()
                
                # 获取邮件正文
                body = ""
                if msg.is_multipart():
                    for part in msg.walk():
                        content_type = part.get_content_type()
                        if content_type == "text/plain":
                            try:
                                body = part.get_payload(decode=True).decode()
                                break
                            except:
                                pass
                else:
                    try:
                        body = msg.get_payload(decode=True).decode()
                    except:
                        body = str(msg.get_payload())
                
                items.append({
                    "title": subject,
                    "content": body,
                    "source_url": f"mailto:{username}",
                    "extra_data": {
                        "from": msg["From"],
                        "to": msg["To"],
                        "date": msg["Date"]
                    }
                })
    
    imap.close()
    imap.logout()
    
    return items
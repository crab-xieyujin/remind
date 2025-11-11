from typing import List, Optional, Dict, Any
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import and_, desc
from app.models.collector import Collector, CollectorRun, CollectionItem, CollectorStatus
from app.models.user import User
from app.schemas.collector import CollectorCreate, CollectorUpdate


def get_collector(db: Session, collector_id: int, user_id: int) -> Optional[Collector]:
    """获取单个收集器"""
    return db.query(Collector).filter(
        and_(Collector.id == collector_id, Collector.user_id == user_id)
    ).first()


def get_collector_list(
    db: Session, 
    user_id: int, 
    skip: int = 0, 
    limit: int = 100,
    is_active: Optional[bool] = None,
    collector_type: Optional[str] = None
) -> List[Collector]:
    """获取收集器列表"""
    query = db.query(Collector).filter(Collector.user_id == user_id)
    
    if is_active is not None:
        query = query.filter(Collector.is_active == is_active)
    
    if collector_type:
        query = query.filter(Collector.collector_type == collector_type)
    
    return query.order_by(desc(Collector.created_at)).offset(skip).limit(limit).all()


def create_collector(db: Session, collector: CollectorCreate, user_id: int) -> Collector:
    """创建收集器"""
    db_collector = Collector(
        name=collector.name,
        description=collector.description,
        collector_type=collector.collector_type,
        config=collector.config,
        schedule=collector.schedule,
        is_active=collector.is_active,
        user_id=user_id
    )
    db.add(db_collector)
    db.commit()
    db.refresh(db_collector)
    return db_collector


def update_collector(
    db: Session, 
    collector_id: int, 
    collector: CollectorUpdate, 
    user_id: int
) -> Optional[Collector]:
    """更新收集器"""
    db_collector = get_collector(db, collector_id, user_id)
    if not db_collector:
        return None
    
    update_data = collector.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_collector, key, value)
    
    db.commit()
    db.refresh(db_collector)
    return db_collector


def delete_collector(db: Session, collector_id: int, user_id: int) -> bool:
    """删除收集器"""
    db_collector = get_collector(db, collector_id, user_id)
    if not db_collector:
        return False
    
    db.delete(db_collector)
    db.commit()
    return True


def run_collector(db: Session, collector_id: int, user_id: int) -> Optional[CollectorRun]:
    """运行收集器"""
    db_collector = get_collector(db, collector_id, user_id)
    if not db_collector or not db_collector.is_active:
        return None
    
    # 创建收集器运行记录
    run = CollectorRun(
        collector_id=collector_id,
        status="running",
        started_at=datetime.utcnow()
    )
    db.add(run)
    db.commit()
    db.refresh(run)
    
    # 更新收集器状态和最后运行时间
    db_collector.status = CollectorStatus.RUNNING
    db_collector.last_run_at = run.started_at
    db.commit()
    
    # 这里应该调用实际的收集器逻辑
    # 为了简化，我们只是模拟收集过程
    try:
        # 模拟收集过程
        collected_items = _simulate_collection(db_collector.config)
        
        # 保存收集到的项目
        for item_data in collected_items:
            item = CollectionItem(
                collector_run_id=run.id,
                title=item_data["title"],
                content=item_data["content"],
                source_url=item_data.get("source_url"),
                metadata=item_data.get("metadata", {})
            )
            db.add(item)
        
        # 更新运行记录
        run.status = "completed"
        run.completed_at = datetime.utcnow()
        run.items_collected = len(collected_items)
        
        # 更新收集器状态
        db_collector.status = CollectorStatus.IDLE
        db.commit()
        
    except Exception as e:
        # 更新运行记录为失败
        run.status = "failed"
        run.completed_at = datetime.utcnow()
        run.error_message = str(e)
        
        # 更新收集器状态
        db_collector.status = CollectorStatus.FAILED
        db.commit()
    
    db.refresh(run)
    return run


def _simulate_collection(config: Dict[str, Any]) -> List[Dict[str, Any]]:
    """模拟收集过程（实际应用中应该替换为真实的收集逻辑）"""
    # 这里只是一个示例，实际应用中应该根据收集器类型和配置执行相应的收集逻辑
    # 例如：爬取网页、读取RSS、调用API等
    
    # 模拟返回一些收集到的项目
    return [
        {
            "title": "示例标题1",
            "content": "这是通过收集器收集到的示例内容1",
            "source_url": "https://example.com/item1",
            "metadata": {"source": "example", "category": "tech"}
        },
        {
            "title": "示例标题2",
            "content": "这是通过收集器收集到的示例内容2",
            "source_url": "https://example.com/item2",
            "metadata": {"source": "example", "category": "news"}
        }
    ]


def get_collector_runs(
    db: Session, 
    collector_id: int, 
    user_id: int, 
    skip: int = 0, 
    limit: int = 50
) -> List[CollectorRun]:
    """获取收集器运行记录"""
    # 首先验证收集器属于该用户
    collector = get_collector(db, collector_id, user_id)
    if not collector:
        return []
    
    return db.query(CollectorRun).filter(
        CollectorRun.collector_id == collector_id
    ).order_by(desc(CollectorRun.started_at)).offset(skip).limit(limit).all()


def get_collection_items(
    db: Session, 
    run_id: int, 
    user_id: int, 
    skip: int = 0, 
    limit: int = 100
) -> List[CollectionItem]:
    """获取收集项目"""
    # 首先验证运行记录属于该用户的收集器
    run = db.query(CollectorRun).filter(CollectorRun.id == run_id).first()
    if not run:
        return []
    
    collector = get_collector(db, run.collector_id, user_id)
    if not collector:
        return []
    
    return db.query(CollectionItem).filter(
        CollectionItem.collector_run_id == run_id
    ).offset(skip).limit(limit).all()


def link_collection_item_to_knowledge(
    db: Session, 
    item_id: int, 
    knowledge_id: int, 
    user_id: int
) -> Optional[CollectionItem]:
    """将收集项目关联到知识条目"""
    # 首先验证收集项目属于该用户
    item = db.query(CollectionItem).filter(CollectionItem.id == item_id).first()
    if not item:
        return None
    
    run = db.query(CollectorRun).filter(CollectorRun.id == item.collector_run_id).first()
    if not run:
        return None
    
    collector = get_collector(db, run.collector_id, user_id)
    if not collector:
        return None
    
    # 更新收集项目
    item.knowledge_id = knowledge_id
    db.commit()
    db.refresh(item)
    return item
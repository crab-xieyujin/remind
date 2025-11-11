from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from app.core.database import get_db
from app.schemas.auth import UserResponse
from app.schemas.collectors import CollectorCreate, CollectorResponse, CollectorConfig, CollectorRun
from app.services.auth import get_current_user
from app.services.collectors import create_collector, get_collectors, get_collector, update_collector, delete_collector, run_collector

router = APIRouter()


@router.post("/", response_model=CollectorResponse, status_code=status.HTTP_201_CREATED)
async def create_new_collector(
    collector_data: CollectorCreate,
    db: AsyncSession = Depends(get_db),
    current_user: UserResponse = Depends(get_current_user)
):
    """创建新采集器"""
    collector = await create_collector(db, collector_data, current_user.id)
    return collector


@router.get("/", response_model=List[CollectorResponse])
async def read_collectors(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
    current_user: UserResponse = Depends(get_current_user)
):
    """获取采集器列表"""
    collectors = await get_collectors(db, current_user.id, skip, limit)
    return collectors


@router.get("/{collector_id}", response_model=CollectorResponse)
async def read_collector(
    collector_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: UserResponse = Depends(get_current_user)
):
    """获取特定采集器"""
    collector = await get_collector(db, collector_id, current_user.id)
    if not collector:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="采集器不存在"
        )
    return collector


@router.put("/{collector_id}", response_model=CollectorResponse)
async def update_collector_item(
    collector_id: int,
    collector_data: dict,
    db: AsyncSession = Depends(get_db),
    current_user: UserResponse = Depends(get_current_user)
):
    """更新采集器"""
    collector = await update_collector(db, collector_id, collector_data, current_user.id)
    if not collector:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="采集器不存在"
        )
    return collector


@router.delete("/{collector_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_collector_item(
    collector_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: UserResponse = Depends(get_current_user)
):
    """删除采集器"""
    success = await delete_collector(db, collector_id, current_user.id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="采集器不存在"
        )


@router.post("/{collector_id}/run", response_model=dict)
async def run_collector_job(
    collector_id: int,
    run_config: CollectorRun,
    db: AsyncSession = Depends(get_db),
    current_user: UserResponse = Depends(get_current_user)
):
    """运行采集器"""
    result = await run_collector(db, collector_id, run_config, current_user.id)
    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="采集器不存在或运行失败"
        )
    return {"status": "success", "message": "采集器运行成功", "result": result}


@router.get("/types", response_model=List[dict])
async def get_collector_types():
    """获取支持的采集器类型"""
    # 这里返回支持的采集器类型
    return [
        {"id": "web_scraper", "name": "网页采集器", "description": "从网页采集内容"},
        {"id": "rss_reader", "name": "RSS阅读器", "description": "从RSS源采集内容"},
        {"id": "email_reader", "name": "邮件采集器", "description": "从邮箱采集内容"},
        {"id": "document_processor", "name": "文档处理器", "description": "处理上传的文档"},
        {"id": "api_collector", "name": "API采集器", "description": "从API接口采集数据"},
        {"id": "social_media", "name": "社交媒体采集器", "description": "从社交媒体平台采集内容"}
    ]


@router.get("/types/{type_id}/config", response_model=dict)
async def get_collector_type_config(type_id: str):
    """获取特定采集器类型的配置模板"""
    # 这里返回特定采集器类型的配置模板
    if type_id == "web_scraper":
        return {
            "url": "https://example.com",
            "selector": "article.content",
            "schedule": "0 9 * * *",  # Cron表达式
            "headers": {"User-Agent": "ReMind/1.0"}
        }
    elif type_id == "rss_reader":
        return {
            "url": "https://example.com/rss.xml",
            "schedule": "0 */6 * * *",  # 每6小时运行一次
            "max_items": 10
        }
    elif type_id == "email_reader":
        return {
            "server": "imap.gmail.com",
            "port": 993,
            "username": "user@example.com",
            "password": "password",
            "folder": "INBOX",
            "schedule": "0 */2 * * *",  # 每2小时运行一次
            "filters": {"subject_contains": "重要", "sender": "boss@example.com"}
        }
    else:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="不支持的采集器类型"
        )
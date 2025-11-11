from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from app.core.database import get_db
from app.schemas.auth import UserResponse
from app.schemas.knowledge import KnowledgeCreate, KnowledgeResponse, KnowledgeSearch
from app.services.auth import get_current_user
from app.services.knowledge import create_knowledge, get_knowledge, search_knowledge, process_document

router = APIRouter()


@router.post("/", response_model=KnowledgeResponse, status_code=status.HTTP_201_CREATED)
async def create_new_knowledge(
    knowledge_data: KnowledgeCreate,
    db: AsyncSession = Depends(get_db),
    current_user: UserResponse = Depends(get_current_user)
):
    """创建新知识条目"""
    knowledge = await create_knowledge(db, knowledge_data, current_user.id)
    return knowledge


@router.get("/", response_model=List[KnowledgeResponse])
async def read_knowledge(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
    current_user: UserResponse = Depends(get_current_user)
):
    """获取知识列表"""
    from app.services.knowledge import get_knowledge_list
    knowledge_list = await get_knowledge_list(db, current_user.id, skip, limit)
    return knowledge_list


@router.post("/search", response_model=List[KnowledgeResponse])
async def search_knowledge_items(
    search_query: KnowledgeSearch,
    db: AsyncSession = Depends(get_db),
    current_user: UserResponse = Depends(get_current_user)
):
    """搜索知识条目"""
    results = await search_knowledge(db, search_query.query, current_user.id)
    return results


@router.post("/upload", response_model=KnowledgeResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: UserResponse = Depends(get_current_user)
):
    """上传并处理文档"""
    # 检查文件类型
    allowed_types = ["text/plain", "application/pdf", 
                     "application/vnd.openxmlformats-officedocument.wordprocessingml.document"]
    
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="不支持的文件类型"
        )
    
    # 处理文档
    knowledge = await process_document(db, file, current_user.id)
    return knowledge


@router.get("/{knowledge_id}", response_model=KnowledgeResponse)
async def read_knowledge_item(
    knowledge_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: UserResponse = Depends(get_current_user)
):
    """获取特定知识条目"""
    knowledge = await get_knowledge(db, knowledge_id, current_user.id)
    if not knowledge:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="知识条目不存在"
        )
    return knowledge


@router.put("/{knowledge_id}", response_model=KnowledgeResponse)
async def update_knowledge_item(
    knowledge_id: int,
    knowledge_data: dict,
    db: AsyncSession = Depends(get_db),
    current_user: UserResponse = Depends(get_current_user)
):
    """更新知识条目"""
    # 这里需要实现更新知识条目的逻辑
    # 暂时返回一个示例响应
    return KnowledgeResponse(
        id=knowledge_id,
        title=knowledge_data.get("title", "示例标题"),
        content=knowledge_data.get("content", "示例内容"),
        tags=knowledge_data.get("tags", []),
        user_id=current_user.id
    )


@router.delete("/{knowledge_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_knowledge_item(
    knowledge_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: UserResponse = Depends(get_current_user)
):
    """删除知识条目"""
    # 这里需要实现删除知识条目的逻辑
    pass
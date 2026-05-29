from pydantic import BaseModel
from fastapi import APIRouter, HTTPException
from app.services.search import SearchService

router = APIRouter()
search_service = SearchService()


class SearchRequest(BaseModel):
    query: str
    doc_type: str | None = None


class SearchResponse(BaseModel):
    query: str
    keywords: list[str]
    total: int
    results: list[dict]


@router.post("/search", response_model=SearchResponse)
async def search(req: SearchRequest):
    if not req.query or not req.query.strip():
        raise HTTPException(status_code=400, detail="查询内容不能为空")
    result = search_service.search(req.query.strip(), doc_type=req.doc_type)
    return result


@router.get("/law/{law_id}")
async def get_law_detail(law_id: str):
    detail = search_service.get_law_detail(law_id)
    if not detail:
        raise HTTPException(status_code=404, detail="法条未找到")
    return detail

from fastapi import APIRouter, Query, Depends, HTTPException
from typing import Optional, Dict, Any
from sqlalchemy.orm import Session
import math

from app.core.search_engine import SearchEngine
from app.core.feedback_trainer import FeedbackTrainer
from app.database import get_db
from app.models import User, SearchLog
from app.auth import get_current_user
from app.schemas import SearchResponse, SearchHit
from app.config import settings

router = APIRouter()
search_engine = SearchEngine()
trainer = FeedbackTrainer()

def log_search(
    db: Session,
    user_id: int,
    query: str,
    semantic_weight: float,
    results_count: int,
    execution_time_ms: int,
    filters: Optional[Dict] = None
):
    """Log search query for analytics"""
    try:
        log = SearchLog(
            user_id=user_id,
            query=query,
            semantic_weight=semantic_weight,
            results_count=results_count,
            filters=filters,
            execution_time_ms=execution_time_ms
        )
        db.add(log)
        db.commit()
    except Exception as e:
        print(f"Failed to log search: {e}")

@router.get("/search", response_model=SearchResponse)
def hybrid_search(
    q: str = Query(..., description="Search query"),
    weight: float = Query(
        default=settings.DEFAULT_SEMANTIC_WEIGHT,
        ge=0.0,
        le=1.0,
        description="Semantic weight (0=keyword, 1=semantic)"
    ),
    size: int = Query(
        default=settings.DEFAULT_SEARCH_SIZE,
        ge=1,
        le=settings.MAX_SEARCH_SIZE,
        description="Number of results per page"
    ),
    page: int = Query(default=1, ge=1, description="Page number"),
    asset_type: Optional[str] = Query(None, description="Filter by asset type"),
    category: Optional[str] = Query(None, description="Filter by category"),
    tags: Optional[str] = Query(None, description="Filter by tags (comma-separated)"),
    date_from: Optional[str] = Query(None, description="Filter from date (ISO format)"),
    date_to: Optional[str] = Query(None, description="Filter to date (ISO format)"),
    sort_by: str = Query(default="score", description="Sort field"),
    sort_order: str = Query(default="desc", description="Sort order (asc/desc)"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Advanced hybrid search with filters, pagination, and sorting

    Combines BM25 keyword search with semantic vector search for best results.
    Adjust the weight parameter to control the balance.
    """
    # Calculate offset
    offset = (page - 1) * size

    # Build filters
    filters = {}
    if asset_type:
        filters["asset_type"] = asset_type
    if category:
        filters["category"] = category
    if tags:
        filters["tags"] = [tag.strip() for tag in tags.split(",")]
    if date_from:
        filters["date_from"] = date_from
    if date_to:
        filters["date_to"] = date_to

    # Add user filter to only show their assets
    filters["user_id"] = current_user.id

    # Execute search
    try:
        results = search_engine.hybrid_search(
            query_text=q,
            size=size,
            offset=offset,
            semantic_weight=weight,
            filters=filters,
            sort_by=sort_by,
            sort_order=sort_order
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Search failed: {str(e)}"
        )

    # Extract results
    hits = results.get("hits", {})
    total = hits.get("total", {}).get("value", 0)
    max_score = hits.get("max_score")
    search_hits = hits.get("hits", [])

    # Add personalized scores
    for hit in search_hits:
        vec = hit.get("_source", {}).get("embedding")
        if vec:
            try:
                hit["_source"]["personalized_score"] = trainer.personalized_score(vec)
            except Exception:
                hit["_source"]["personalized_score"] = None

    # Calculate pagination
    total_pages = math.ceil(total / size) if total > 0 else 0

    # Log search
    execution_time_ms = int(results.get("took", 0))
    log_search(
        db=db,
        user_id=current_user.id,
        query=q,
        semantic_weight=weight,
        results_count=len(search_hits),
        execution_time_ms=execution_time_ms,
        filters=filters
    )

    return {
        "total": total,
        "max_score": max_score,
        "hits": search_hits,
        "took": execution_time_ms,
        "page": page,
        "size": size,
        "total_pages": total_pages
    }

@router.get("/search/semantic", response_model=SearchResponse)
def semantic_search(
    q: str = Query(..., description="Search query"),
    size: int = Query(default=10, ge=1, le=100),
    page: int = Query(default=1, ge=1),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Pure semantic/vector search"""
    offset = (page - 1) * size
    filters = {"user_id": current_user.id}

    try:
        results = search_engine.semantic_search(
            query_text=q,
            size=size,
            offset=offset,
            filters=filters
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search failed: {str(e)}")

    hits = results.get("hits", {})
    total = hits.get("total", {}).get("value", 0)
    total_pages = math.ceil(total / size) if total > 0 else 0

    return {
        "total": total,
        "max_score": hits.get("max_score"),
        "hits": hits.get("hits", []),
        "took": results.get("took", 0),
        "page": page,
        "size": size,
        "total_pages": total_pages
    }

@router.get("/search/keyword", response_model=SearchResponse)
def keyword_search(
    q: str = Query(..., description="Search query"),
    size: int = Query(default=10, ge=1, le=100),
    page: int = Query(default=1, ge=1),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Pure keyword/BM25 search"""
    offset = (page - 1) * size
    filters = {"user_id": current_user.id}

    try:
        results = search_engine.keyword_search(
            query_text=q,
            size=size,
            offset=offset,
            filters=filters
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search failed: {str(e)}")

    hits = results.get("hits", {})
    total = hits.get("total", {}).get("value", 0)
    total_pages = math.ceil(total / size) if total > 0 else 0

    return {
        "total": total,
        "max_score": hits.get("max_score"),
        "hits": hits.get("hits", []),
        "took": results.get("took", 0),
        "page": page,
        "size": size,
        "total_pages": total_pages
    }

from fastapi import APIRouter, HTTPException
from app.core.index_manager import IndexManager
from app.core.search_engine import SearchEngine
from app.database import check_db_connection, init_db
from app.schemas import HealthResponse
from app.config import settings

router = APIRouter()
index_manager = IndexManager()
search_engine = SearchEngine()

@router.get("/health", response_model=HealthResponse)
def health_check():
    """Comprehensive health check for the system"""
    # Check OpenSearch
    opensearch_status = "healthy" if search_engine.check_connection() else "unhealthy"

    # Check Database
    database_status = "healthy" if check_db_connection() else "unhealthy"

    overall_status = "healthy" if opensearch_status == "healthy" and database_status == "healthy" else "degraded"

    return {
        "status": overall_status,
        "version": settings.APP_VERSION,
        "opensearch_status": opensearch_status,
        "database_status": database_status
    }

@router.post("/create-index")
def create_index(delete_if_exists: bool = False):
    """Create OpenSearch index with proper mappings"""
    try:
        result = index_manager.create_index(delete_if_exists=delete_if_exists)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create index: {str(e)}")

@router.get("/index-stats")
def get_index_stats():
    """Get index statistics"""
    try:
        stats = index_manager.get_index_stats()
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get index stats: {str(e)}")

@router.delete("/delete-index")
def delete_index():
    """Delete the OpenSearch index (use with caution!)"""
    try:
        result = index_manager.delete_index()
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete index: {str(e)}")

@router.post("/init-db")
def initialize_database():
    """Initialize database tables"""
    try:
        init_db()
        return {"status": "success", "message": "Database initialized"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to initialize database: {str(e)}")

from fastapi import APIRouter
from app.core.index_manager import IndexManager

router = APIRouter()
index_manager = IndexManager()

@router.post("/create-index")
def create_index():
    result = index_manager.create_index()
    return {"message": result}

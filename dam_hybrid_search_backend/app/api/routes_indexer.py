from fastapi import APIRouter
from app.core.embedding_service import EmbeddingService
from app.core.index_manager import IndexManager

router = APIRouter()
embedder = EmbeddingService()
indexer = IndexManager()

@router.post("/index")
def index_asset(asset_id: str, title: str, tags: str, description: str):
    text = f"{title} {tags} {description}"
    embedding = embedder.generate(text, asset_id)
    doc = {"asset_id": asset_id, "title": title, "tags": tags, "description": description, "embedding": embedding}
    indexer.index_doc(doc)
    return {"status": "indexed", "asset_id": asset_id}

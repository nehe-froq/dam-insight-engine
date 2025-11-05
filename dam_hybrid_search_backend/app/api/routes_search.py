from fastapi import APIRouter, Query
from app.core.search_engine import SearchEngine
from app.core.feedback_trainer import FeedbackTrainer

router = APIRouter()
search_engine = SearchEngine()
trainer = FeedbackTrainer()

@router.get("/search")
def hybrid_search(q: str, weight: float = 0.3, k: int = 10):
    results = search_engine.hybrid_search(q, k, weight)
    for hit in results["hits"]["hits"]:
        vec = hit["_source"].get("embedding")
        if vec:
            hit["_source"]["personalized_score"] = trainer.personalized_score(vec)
    return results

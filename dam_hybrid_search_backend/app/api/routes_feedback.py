from fastapi import APIRouter
from app.core.feedback_trainer import FeedbackTrainer
import numpy as np, os

router = APIRouter()
trainer = FeedbackTrainer()

@router.post("/feedback")
def feedback(asset_id: str, relevant: bool):
    path = f"app/data/embeddings/{asset_id}.npy"
    if not os.path.exists(path):
        return {"error": "embedding not found"}
    vector = np.load(path)
    trainer.record_feedback(vector, 1 if relevant else 0)
    return {"status": "feedback received"}

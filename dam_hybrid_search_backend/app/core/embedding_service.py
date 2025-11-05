import os, numpy as np
from app.core.model_loader import ModelLoader
from app.config import settings

class EmbeddingService:
    def __init__(self):
        self.model = ModelLoader.get_model()
        os.makedirs(settings.EMBEDDING_DIR, exist_ok=True)

    def generate(self, text: str, asset_id: str):
        emb = self.model.encode(text, normalize_embeddings=True)
        np.save(os.path.join(settings.EMBEDDING_DIR, f"{asset_id}.npy"), emb)
        return emb.tolist()

    def load_embedding(self, asset_id: str):
        path = os.path.join(settings.EMBEDDING_DIR, f"{asset_id}.npy")
        return np.load(path) if os.path.exists(path) else None

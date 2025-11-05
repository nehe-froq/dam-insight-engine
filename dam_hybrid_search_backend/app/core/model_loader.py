from sentence_transformers import SentenceTransformer
from app.config import settings

class ModelLoader:
    _model = None

    @classmethod
    def get_model(cls):
        if cls._model is None:
            print("Loading embedding model ...")
            cls._model = SentenceTransformer(settings.MODEL_PATH)
        return cls._model

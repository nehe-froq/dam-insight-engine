import os

class Settings:
    OPENSEARCH_HOST = os.getenv("OPENSEARCH_HOST", "localhost")
    OPENSEARCH_PORT = int(os.getenv("OPENSEARCH_PORT", "9200"))
    OPENSEARCH_USER = os.getenv("OPENSEARCH_USER", "admin")
    OPENSEARCH_PASS = os.getenv("OPENSEARCH_PASS", "admin")
    INDEX_NAME = os.getenv("INDEX_NAME", "dam_assets_hybrid")
    EMBEDDING_DIR = os.getenv("EMBEDDING_DIR", "app/data/embeddings")
    MODEL_PATH = os.getenv("MODEL_PATH", "intfloat/e5-multilingual-base")

settings = Settings()

from opensearchpy import OpenSearch
from app.config import settings

class IndexManager:
    def __init__(self):
        self.client = OpenSearch(
            hosts=[{"host": settings.OPENSEARCH_HOST, "port": settings.OPENSEARCH_PORT}],
            http_auth=(settings.OPENSEARCH_USER, settings.OPENSEARCH_PASS),
            use_ssl=False,
        )

    def create_index(self):
        if self.client.indices.exists(index=settings.INDEX_NAME):
            return "Index already exists"
        body = {
            "settings": {"index": {"knn": True}},
            "mappings": {
                "properties": {
                    "asset_id": {"type": "keyword"},
                    "title": {"type": "text"},
                    "tags": {"type": "text"},
                    "description": {"type": "text"},
                    "embedding": {
                        "type": "knn_vector",
                        "dimension": 768,
                        "method": {"name": "hnsw", "engine": "nmslib", "space_type": "cosinesimil"}
                    },
                }
            }
        }
        self.client.indices.create(index=settings.INDEX_NAME, body=body)
        return "Index created"

    def index_doc(self, doc):
        self.client.index(index=settings.INDEX_NAME, body=doc)

from opensearchpy import OpenSearch
from app.core.embedding_service import EmbeddingService
from app.config import settings

class SearchEngine:
    def __init__(self):
        self.client = OpenSearch(
            hosts=[{"host": settings.OPENSEARCH_HOST, "port": settings.OPENSEARCH_PORT}],
            http_auth=(settings.OPENSEARCH_USER, settings.OPENSEARCH_PASS),
            use_ssl=False,
        )
        self.index = settings.INDEX_NAME
        self.embedder = EmbeddingService()

    def hybrid_search(self, query_text: str, top_k=15, semantic_weight=0.3):
        vector = self.embedder.model.encode(query_text, normalize_embeddings=True).tolist()
        body = {
            "size": top_k,
            "query": {
                "script_score": {
                    "query": {"multi_match": {"query": query_text, "fields": ["title^5", "tags^3", "description"]}},
                    "script": {
                        "source": f"{semantic_weight} * cosineSimilarity(params.qv, 'embedding') + (1 - {semantic_weight}) * _score",
                        "params": {"qv": vector},
                    },
                }
            },
        }
        return self.client.search(index=self.index, body=body)

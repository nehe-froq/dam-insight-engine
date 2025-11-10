from opensearchpy import OpenSearch
from app.config import settings
from typing import Dict, Any, Optional

class IndexManager:
    def __init__(self):
        self.client = OpenSearch(
            hosts=[{"host": settings.OPENSEARCH_HOST, "port": settings.OPENSEARCH_PORT}],
            http_auth=(settings.OPENSEARCH_USER, settings.OPENSEARCH_PASS),
            use_ssl=settings.OPENSEARCH_USE_SSL,
            verify_certs=settings.OPENSEARCH_VERIFY_CERTS,
        )

    def create_index(self, delete_if_exists: bool = False):
        """
        Create the OpenSearch index with proper mappings for hybrid search

        Args:
            delete_if_exists: If True, delete existing index before creating
        """
        if self.client.indices.exists(index=settings.INDEX_NAME):
            if delete_if_exists:
                self.client.indices.delete(index=settings.INDEX_NAME)
            else:
                return {"status": "exists", "message": "Index already exists"}

        body = {
            "settings": {
                "index": {
                    "knn": True,
                    "knn.algo_param.ef_search": 100,  # HNSW search parameter
                    "number_of_shards": 1,
                    "number_of_replicas": 0,
                },
                "analysis": {
                    "analyzer": {
                        "custom_text_analyzer": {
                            "type": "custom",
                            "tokenizer": "standard",
                            "filter": ["lowercase", "asciifolding", "stop"]
                        }
                    }
                }
            },
            "mappings": {
                "properties": {
                    "asset_id": {
                        "type": "keyword"
                    },
                    "title": {
                        "type": "text",
                        "analyzer": "custom_text_analyzer",
                        "fields": {
                            "keyword": {"type": "keyword"}
                        }
                    },
                    "description": {
                        "type": "text",
                        "analyzer": "custom_text_analyzer"
                    },
                    "tags": {
                        "type": "text",
                        "analyzer": "custom_text_analyzer",
                        "fields": {
                            "keyword": {"type": "keyword"}
                        }
                    },
                    "asset_type": {
                        "type": "keyword"
                    },
                    "category": {
                        "type": "keyword"
                    },
                    "user_id": {
                        "type": "integer"
                    },
                    "file_path": {
                        "type": "keyword"
                    },
                    "thumbnail_path": {
                        "type": "keyword"
                    },
                    "file_size": {
                        "type": "long"
                    },
                    "mime_type": {
                        "type": "keyword"
                    },
                    "metadata": {
                        "type": "object",
                        "enabled": True
                    },
                    "created_at": {
                        "type": "date"
                    },
                    "updated_at": {
                        "type": "date"
                    },
                    "embedding": {
                        "type": "knn_vector",
                        "dimension": settings.EMBEDDING_DIMENSION,
                        "method": {
                            "name": "hnsw",
                            "engine": "nmslib",
                            "space_type": "cosinesimil",
                            "parameters": {
                                "ef_construction": 128,
                                "m": 24
                            }
                        }
                    }
                }
            }
        }

        self.client.indices.create(index=settings.INDEX_NAME, body=body)
        return {"status": "created", "message": "Index created successfully"}

    def index_doc(self, doc: Dict[str, Any], doc_id: Optional[str] = None):
        """
        Index a document

        Args:
            doc: Document to index
            doc_id: Optional document ID (uses asset_id if not provided)
        """
        if doc_id is None:
            doc_id = doc.get("asset_id")

        self.client.index(
            index=settings.INDEX_NAME,
            id=doc_id,
            body=doc,
            refresh=True  # Make immediately available for search
        )

    def update_doc(self, doc_id: str, doc: Dict[str, Any]):
        """Update an existing document"""
        self.client.update(
            index=settings.INDEX_NAME,
            id=doc_id,
            body={"doc": doc},
            refresh=True
        )

    def delete_doc(self, doc_id: str):
        """Delete a document by ID"""
        self.client.delete(
            index=settings.INDEX_NAME,
            id=doc_id,
            refresh=True
        )

    def delete_index(self):
        """Delete the entire index"""
        if self.client.indices.exists(index=settings.INDEX_NAME):
            self.client.indices.delete(index=settings.INDEX_NAME)
            return {"status": "deleted", "message": "Index deleted successfully"}
        return {"status": "not_found", "message": "Index does not exist"}

    def get_index_stats(self) -> Dict:
        """Get index statistics"""
        if not self.client.indices.exists(index=settings.INDEX_NAME):
            return {"exists": False}

        stats = self.client.indices.stats(index=settings.INDEX_NAME)
        count = self.client.count(index=settings.INDEX_NAME)

        return {
            "exists": True,
            "document_count": count.get("count", 0),
            "size_in_bytes": stats["_all"]["total"]["store"]["size_in_bytes"],
            "health": self.client.cluster.health(index=settings.INDEX_NAME)["status"]
        }

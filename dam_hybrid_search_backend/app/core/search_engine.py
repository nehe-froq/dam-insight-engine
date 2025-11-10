from opensearchpy import OpenSearch
from app.core.embedding_service import EmbeddingService
from app.config import settings
from typing import Dict, List, Optional, Any
import time

class SearchEngine:
    def __init__(self):
        self.client = OpenSearch(
            hosts=[{"host": settings.OPENSEARCH_HOST, "port": settings.OPENSEARCH_PORT}],
            http_auth=(settings.OPENSEARCH_USER, settings.OPENSEARCH_PASS),
            use_ssl=settings.OPENSEARCH_USE_SSL,
            verify_certs=settings.OPENSEARCH_VERIFY_CERTS,
        )
        self.index = settings.INDEX_NAME
        self.embedder = EmbeddingService()

    def check_connection(self) -> bool:
        """Check if OpenSearch is reachable"""
        try:
            return self.client.ping()
        except Exception:
            return False

    def build_filters(self, filters: Optional[Dict[str, Any]] = None) -> List[Dict]:
        """Build OpenSearch filter clauses from filter dict"""
        filter_clauses = []

        if not filters:
            return filter_clauses

        # Asset type filter
        if "asset_type" in filters and filters["asset_type"]:
            filter_clauses.append({"term": {"asset_type": filters["asset_type"]}})

        # Category filter
        if "category" in filters and filters["category"]:
            filter_clauses.append({"term": {"category": filters["category"]}})

        # Tags filter (match any of the provided tags)
        if "tags" in filters and filters["tags"]:
            if isinstance(filters["tags"], list):
                filter_clauses.append({"terms": {"tags": filters["tags"]}})
            else:
                filter_clauses.append({"term": {"tags": filters["tags"]}})

        # User ID filter
        if "user_id" in filters and filters["user_id"]:
            filter_clauses.append({"term": {"user_id": filters["user_id"]}})

        # Date range filter
        if "date_from" in filters or "date_to" in filters:
            date_range = {"range": {"created_at": {}}}
            if "date_from" in filters and filters["date_from"]:
                date_range["range"]["created_at"]["gte"] = filters["date_from"]
            if "date_to" in filters and filters["date_to"]:
                date_range["range"]["created_at"]["lte"] = filters["date_to"]
            filter_clauses.append(date_range)

        return filter_clauses

    def hybrid_search(
        self,
        query_text: str,
        size: int = 10,
        offset: int = 0,
        semantic_weight: float = 0.3,
        filters: Optional[Dict[str, Any]] = None,
        sort_by: str = "score",
        sort_order: str = "desc"
    ) -> Dict:
        """
        Advanced hybrid search combining BM25 and vector similarity with filters

        Args:
            query_text: Search query string
            size: Number of results to return
            offset: Pagination offset
            semantic_weight: Weight for semantic similarity (0-1, 0=keyword only, 1=semantic only)
            filters: Dictionary of filters to apply
            sort_by: Field to sort by (score, created_at, updated_at, title)
            sort_order: Sort order (asc or desc)

        Returns:
            OpenSearch response with results
        """
        start_time = time.time()

        # Generate query embedding
        vector = self.embedder.model.encode(query_text, normalize_embeddings=True).tolist()

        # Build filter clauses
        filter_clauses = self.build_filters(filters)

        # Build the base query with multi_match for keyword search
        base_query = {
            "multi_match": {
                "query": query_text,
                "fields": ["title^5", "tags^3", "description"],
                "type": "best_fields",
                "tie_breaker": 0.3,
                "minimum_should_match": "30%"
            }
        }

        # If filters exist, wrap in bool query
        if filter_clauses:
            query_clause = {
                "bool": {
                    "must": [base_query],
                    "filter": filter_clauses
                }
            }
        else:
            query_clause = base_query

        # Build the search body with script_score for hybrid ranking
        body = {
            "size": size,
            "from": offset,
            "query": {
                "script_score": {
                    "query": query_clause,
                    "script": {
                        "source": """
                            double vector_score = cosineSimilarity(params.qv, 'embedding') + 1.0;
                            double keyword_score = _score;
                            double normalized_keyword = keyword_score / (keyword_score + 10.0);
                            double normalized_vector = vector_score / 2.0;
                            return params.semantic_weight * normalized_vector + (1 - params.semantic_weight) * normalized_keyword;
                        """,
                        "params": {
                            "qv": vector,
                            "semantic_weight": semantic_weight
                        },
                    },
                }
            },
            "_source": {
                "excludes": ["embedding"]  # Don't return embedding vectors in results
            },
            "track_total_hits": True
        }

        # Add sorting if not sorting by score
        if sort_by != "score":
            sort_field = sort_by if sort_by in ["created_at", "updated_at", "title"] else "created_at"
            body["sort"] = [{sort_field: {"order": sort_order}}]

        # Add highlighting
        body["highlight"] = {
            "fields": {
                "title": {},
                "description": {},
                "tags": {}
            },
            "pre_tags": ["<mark>"],
            "post_tags": ["</mark>"]
        }

        # Execute search
        response = self.client.search(index=self.index, body=body)

        # Add execution time
        response["took_seconds"] = time.time() - start_time

        return response

    def semantic_search(
        self,
        query_text: str,
        size: int = 10,
        offset: int = 0,
        filters: Optional[Dict[str, Any]] = None
    ) -> Dict:
        """Pure semantic/vector search using KNN"""
        vector = self.embedder.model.encode(query_text, normalize_embeddings=True).tolist()

        filter_clauses = self.build_filters(filters)

        body = {
            "size": size,
            "from": offset,
            "query": {
                "knn": {
                    "embedding": {
                        "vector": vector,
                        "k": min(size * 2, 100)  # Search more candidates for better results
                    }
                }
            },
            "_source": {
                "excludes": ["embedding"]
            },
            "track_total_hits": True
        }

        if filter_clauses:
            body["query"] = {
                "bool": {
                    "must": [body["query"]],
                    "filter": filter_clauses
                }
            }

        return self.client.search(index=self.index, body=body)

    def keyword_search(
        self,
        query_text: str,
        size: int = 10,
        offset: int = 0,
        filters: Optional[Dict[str, Any]] = None
    ) -> Dict:
        """Pure keyword search using BM25"""
        filter_clauses = self.build_filters(filters)

        query = {
            "multi_match": {
                "query": query_text,
                "fields": ["title^5", "tags^3", "description"],
                "type": "best_fields",
                "tie_breaker": 0.3,
                "minimum_should_match": "30%"
            }
        }

        if filter_clauses:
            query = {
                "bool": {
                    "must": [query],
                    "filter": filter_clauses
                }
            }

        body = {
            "size": size,
            "from": offset,
            "query": query,
            "_source": {
                "excludes": ["embedding"]
            },
            "track_total_hits": True
        }

        return self.client.search(index=self.index, body=body)

    def get_by_id(self, asset_id: str) -> Optional[Dict]:
        """Get a single asset by ID"""
        try:
            response = self.client.search(
                index=self.index,
                body={
                    "query": {"term": {"asset_id": asset_id}},
                    "_source": {"excludes": ["embedding"]}
                }
            )
            hits = response.get("hits", {}).get("hits", [])
            return hits[0] if hits else None
        except Exception:
            return None

    def delete_by_id(self, asset_id: str) -> bool:
        """Delete an asset from the index"""
        try:
            self.client.delete_by_query(
                index=self.index,
                body={"query": {"term": {"asset_id": asset_id}}}
            )
            return True
        except Exception:
            return False

    def count_documents(self, filters: Optional[Dict[str, Any]] = None) -> int:
        """Count documents matching filters"""
        filter_clauses = self.build_filters(filters)

        if filter_clauses:
            query = {"bool": {"filter": filter_clauses}}
        else:
            query = {"match_all": {}}

        try:
            response = self.client.count(index=self.index, body={"query": query})
            return response.get("count", 0)
        except Exception:
            return 0

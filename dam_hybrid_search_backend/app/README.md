# Hybrid DAM Search Backend

A backend service providing hybrid (BM25 + vector) search for a Digital Asset Management system.

### Features
- OpenSearch hybrid retrieval
- Cached embeddings
- Model loaded once (singleton)
- User feedback → AI personalization
- API endpoints for indexing, searching, and feedback

### Run
```bash
uvicorn app.main:app --reload

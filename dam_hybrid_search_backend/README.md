# DAM Hybrid Search Backend

A local FastAPI backend providing hybrid (BM25 + semantic vector) search for Digital Asset Management.

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- OpenSearch running locally on port 9200
- Docker (for OpenSearch)

### 1. Start OpenSearch

```bash
docker run -d -p 9200:9200 -p 9600:9600 \
  -e "discovery.type=single-node" \
  -e "OPENSEARCH_INITIAL_ADMIN_PASSWORD=Admin123!" \
  opensearchproject/opensearch:latest
```

### 2. Install Dependencies

```bash
cd dam_hybrid_search_backend
pip install -r app/requirements.txt
```

### 3. Run the Backend

```bash
cd dam_hybrid_search_backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`

### 4. Initialize the Index

```bash
curl -X POST http://localhost:8000/api/create-index
```

## 📚 API Endpoints

### Search Assets
```bash
GET /api/search?q=mango&weight=0.3&k=10
```

Parameters:
- `q`: Search query (required)
- `weight`: Semantic weight 0-1 (default: 0.3)
- `k`: Number of results (default: 10)

### Index New Asset
```bash
POST /api/index
Content-Type: application/json

{
  "asset_id": "unique-id",
  "title": "Fresh Mango Juice",
  "tags": "fruit beverage organic",
  "description": "Cold-pressed mango juice..."
}
```

### Submit Feedback
```bash
POST /api/feedback
Content-Type: application/json

{
  "asset_id": "unique-id",
  "score": 1.0
}
```

## 🔧 Configuration

Environment variables (optional):
- `OPENSEARCH_HOST`: Default `localhost`
- `OPENSEARCH_PORT`: Default `9200`
- `OPENSEARCH_USER`: Default `admin`
- `OPENSEARCH_PASS`: Default `admin`
- `INDEX_NAME`: Default `dam_assets_hybrid`
- `MODEL_PATH`: Default `intfloat/e5-multilingual-base`

## 📦 Features

- ✅ Hybrid search (BM25 + semantic vectors)
- ✅ Multilingual embeddings
- ✅ Personalized scoring with user feedback
- ✅ Cached embeddings for performance
- ✅ CORS enabled for frontend integration

## 🧪 Testing

```bash
# Search
curl "http://localhost:8000/api/search?q=mango&weight=0.3"

# Index sample asset
curl -X POST http://localhost:8000/api/index \
  -H "Content-Type: application/json" \
  -d '{"asset_id":"test1","title":"Mango Juice","tags":"fruit drink","description":"Fresh mango juice"}'
```

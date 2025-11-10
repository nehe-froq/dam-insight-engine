# DAM Insight Engine - API Documentation

## Overview

The DAM Insight Engine provides a comprehensive REST API for managing digital assets with AI-powered hybrid search capabilities. The API combines BM25 keyword search with semantic vector search for optimal results.

## Base URL

```
http://localhost:8000/api
```

## Authentication

Most endpoints require authentication using JWT Bearer tokens.

### Get Token

**POST** `/api/auth/login`

```json
{
  "username": "your_username",
  "password": "your_password"
}
```

**Response:**
```json
{
  "user": {
    "id": 1,
    "email": "user@example.com",
    "username": "your_username",
    "full_name": "John Doe",
    "is_active": true,
    "created_at": "2025-01-01T00:00:00Z",
    "updated_at": "2025-01-01T00:00:00Z"
  },
  "token": {
    "access_token": "eyJ...",
    "refresh_token": "eyJ...",
    "token_type": "bearer",
    "expires_in": 1800
  }
}
```

### Use Token

Include the token in the Authorization header:

```
Authorization: Bearer <access_token>
```

---

## API Endpoints

### System Endpoints

#### Health Check

**GET** `/api/health`

Check system health status.

**Response:**
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "opensearch_status": "healthy",
  "database_status": "healthy"
}
```

#### Initialize Database

**POST** `/api/init-db`

Initialize database tables (run once on first setup).

**Response:**
```json
{
  "status": "success",
  "message": "Database initialized"
}
```

#### Create OpenSearch Index

**POST** `/api/create-index?delete_if_exists=false`

Create the OpenSearch index with proper mappings.

**Query Parameters:**
- `delete_if_exists` (boolean): Delete existing index before creating

**Response:**
```json
{
  "status": "created",
  "message": "Index created successfully"
}
```

#### Get Index Statistics

**GET** `/api/index-stats`

Get OpenSearch index statistics.

**Response:**
```json
{
  "exists": true,
  "document_count": 1234,
  "size_in_bytes": 567890,
  "health": "green"
}
```

---

### Authentication Endpoints

#### Register User

**POST** `/api/auth/register`

Register a new user account.

**Request Body:**
```json
{
  "email": "user@example.com",
  "username": "username",
  "full_name": "John Doe",
  "password": "securepassword123"
}
```

**Response:** `201 Created`
```json
{
  "id": 1,
  "email": "user@example.com",
  "username": "username",
  "full_name": "John Doe",
  "is_active": true,
  "created_at": "2025-01-01T00:00:00Z",
  "updated_at": "2025-01-01T00:00:00Z"
}
```

#### Get Current User

**GET** `/api/auth/me`

Get current authenticated user information.

**Headers:** `Authorization: Bearer <token>`

**Response:**
```json
{
  "id": 1,
  "email": "user@example.com",
  "username": "username",
  "full_name": "John Doe",
  "is_active": true,
  "created_at": "2025-01-01T00:00:00Z",
  "updated_at": "2025-01-01T00:00:00Z"
}
```

---

### Asset Endpoints

#### Upload Asset

**POST** `/api/assets/upload`

Upload a new digital asset file.

**Headers:**
- `Authorization: Bearer <token>`
- `Content-Type: multipart/form-data`

**Form Data:**
- `file` (file, required): The file to upload
- `title` (string, required): Asset title
- `description` (string, optional): Asset description
- `tags` (string, optional): Comma-separated tags
- `category` (string, optional): Asset category

**Response:** `201 Created`
```json
{
  "asset_id": "550e8400-e29b-41d4-a716-446655440000",
  "file_path": "app/data/uploads/550e8400-e29b-41d4-a716-446655440000.pdf",
  "thumbnail_path": "app/data/thumbnails/550e8400_thumb.jpg",
  "file_size": 1234567,
  "mime_type": "application/pdf",
  "message": "Asset uploaded successfully"
}
```

#### Get Asset by ID

**GET** `/api/assets/{asset_id}`

Get asset metadata by ID.

**Headers:** `Authorization: Bearer <token>`

**Response:**
```json
{
  "id": 1,
  "asset_id": "550e8400-e29b-41d4-a716-446655440000",
  "title": "Marketing Presentation",
  "description": "Q4 marketing strategy presentation",
  "tags": ["marketing", "presentation", "q4"],
  "asset_type": "pdf",
  "category": "marketing",
  "file_path": "app/data/uploads/...",
  "thumbnail_path": "app/data/thumbnails/...",
  "file_size": 1234567,
  "mime_type": "application/pdf",
  "user_id": 1,
  "created_at": "2025-01-01T00:00:00Z",
  "updated_at": "2025-01-01T00:00:00Z",
  "metadata": {
    "original_filename": "presentation.pdf"
  }
}
```

#### Download Asset

**GET** `/api/assets/{asset_id}/download`

Download the asset file.

**Headers:** `Authorization: Bearer <token>`

**Response:** File download

#### Get Asset Thumbnail

**GET** `/api/assets/{asset_id}/thumbnail`

Get asset thumbnail image.

**Headers:** `Authorization: Bearer <token>`

**Response:** JPEG image

#### Update Asset

**PUT** `/api/assets/{asset_id}`

Update asset metadata.

**Headers:** `Authorization: Bearer <token>`

**Request Body:**
```json
{
  "title": "Updated Title",
  "description": "Updated description",
  "tags": ["new", "tags"],
  "category": "documentation"
}
```

**Response:**
```json
{
  "id": 1,
  "asset_id": "550e8400-e29b-41d4-a716-446655440000",
  "title": "Updated Title",
  ...
}
```

#### Delete Asset

**DELETE** `/api/assets/{asset_id}`

Delete an asset and its files.

**Headers:** `Authorization: Bearer <token>`

**Response:**
```json
{
  "message": "Asset deleted successfully",
  "asset_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

#### List Assets

**GET** `/api/assets/?skip=0&limit=20&asset_type=pdf&category=marketing`

List user's assets with pagination and filters.

**Headers:** `Authorization: Bearer <token>`

**Query Parameters:**
- `skip` (integer, default: 0): Number of records to skip
- `limit` (integer, default: 20): Number of records to return
- `asset_type` (string, optional): Filter by asset type
- `category` (string, optional): Filter by category

**Response:**
```json
[
  {
    "id": 1,
    "asset_id": "...",
    "title": "...",
    ...
  }
]
```

---

### Search Endpoints

#### Hybrid Search

**GET** `/api/search`

Advanced hybrid search combining BM25 and semantic vector search.

**Headers:** `Authorization: Bearer <token>`

**Query Parameters:**
- `q` (string, required): Search query
- `weight` (float, 0-1, default: 0.3): Semantic weight (0=keyword only, 1=semantic only)
- `size` (integer, default: 10, max: 100): Results per page
- `page` (integer, default: 1): Page number
- `asset_type` (string, optional): Filter by asset type
- `category` (string, optional): Filter by category
- `tags` (string, optional): Filter by tags (comma-separated)
- `date_from` (string, optional): Filter from date (ISO format)
- `date_to` (string, optional): Filter to date (ISO format)
- `sort_by` (string, default: "score"): Sort field (score, created_at, updated_at, title)
- `sort_order` (string, default: "desc"): Sort order (asc, desc)

**Example:**
```
GET /api/search?q=marketing%20presentation&weight=0.3&size=10&page=1&asset_type=pdf&category=marketing
```

**Response:**
```json
{
  "total": 42,
  "max_score": 15.234,
  "hits": [
    {
      "_id": "550e8400-e29b-41d4-a716-446655440000",
      "_score": 15.234,
      "_source": {
        "asset_id": "550e8400-e29b-41d4-a716-446655440000",
        "title": "Marketing Presentation",
        "description": "...",
        "tags": "marketing presentation q4",
        "asset_type": "pdf",
        "category": "marketing",
        "file_path": "...",
        "thumbnail_path": "...",
        "created_at": "2025-01-01T00:00:00Z",
        "personalized_score": 1.2
      }
    }
  ],
  "took": 45,
  "page": 1,
  "size": 10,
  "total_pages": 5
}
```

#### Semantic Search

**GET** `/api/search/semantic?q=presentation&size=10&page=1`

Pure semantic/vector search using embeddings.

**Headers:** `Authorization: Bearer <token>`

**Query Parameters:**
- `q` (string, required): Search query
- `size` (integer, default: 10): Results per page
- `page` (integer, default: 1): Page number

**Response:** Same format as hybrid search

#### Keyword Search

**GET** `/api/search/keyword?q=presentation&size=10&page=1`

Pure keyword/BM25 search.

**Headers:** `Authorization: Bearer <token>`

**Query Parameters:**
- `q` (string, required): Search query
- `size` (integer, default: 10): Results per page
- `page` (integer, default: 1): Page number

**Response:** Same format as hybrid search

---

### Feedback Endpoint

#### Submit Feedback

**POST** `/api/feedback`

Submit user feedback for personalization.

**Headers:** `Authorization: Bearer <token>`

**Request Body:**
```json
{
  "asset_id": "550e8400-e29b-41d4-a716-446655440000",
  "relevant": true,
  "query": "marketing presentation"
}
```

**Response:**
```json
{
  "status": "feedback received"
}
```

---

## Error Responses

### 400 Bad Request
```json
{
  "detail": "Invalid request parameters",
  "status_code": 400
}
```

### 401 Unauthorized
```json
{
  "detail": "Could not validate credentials",
  "status_code": 401
}
```

### 403 Forbidden
```json
{
  "detail": "Not authorized to access this resource",
  "status_code": 403
}
```

### 404 Not Found
```json
{
  "detail": "Asset not found",
  "status_code": 404
}
```

### 422 Validation Error
```json
{
  "detail": [
    {
      "loc": ["body", "title"],
      "msg": "field required",
      "type": "value_error.missing"
    }
  ],
  "status_code": 422
}
```

### 500 Internal Server Error
```json
{
  "detail": "Internal server error",
  "status_code": 500
}
```

---

## Interactive Documentation

The API provides interactive documentation at:

- **Swagger UI:** http://localhost:8000/api/docs
- **ReDoc:** http://localhost:8000/api/redoc
- **OpenAPI JSON:** http://localhost:8000/api/openapi.json

---

## Rate Limiting

Currently, no rate limiting is implemented. This should be added for production use.

---

## Pagination

All list endpoints support pagination using `skip` and `limit` (or `page` and `size` for search endpoints).

Maximum limits:
- Regular lists: 100 items
- Search results: 100 items (configurable via `MAX_SEARCH_SIZE`)

---

## Filtering

Search endpoints support multiple filters:
- **asset_type**: pdf, image, video, document, other
- **category**: marketing, design, documentation, media, other
- **tags**: Comma-separated list
- **date_from/date_to**: ISO 8601 format (YYYY-MM-DDTHH:MM:SSZ)

Filters use AND logic (all filters must match).

---

## Sorting

Search results can be sorted by:
- **score** (default): Relevance score (hybrid search only)
- **created_at**: Creation timestamp
- **updated_at**: Last update timestamp
- **title**: Alphabetical order

Sort order: `asc` or `desc` (default: `desc`)

---

## Search Weight Parameter

The `weight` parameter controls the balance between keyword and semantic search:

- **0.0**: Pure keyword/BM25 search (exact matching)
- **0.3**: Default balanced search (30% semantic, 70% keyword)
- **0.5**: Equal balance
- **1.0**: Pure semantic search (meaning-based)

**Recommendations:**
- Use 0.0-0.2 for exact term matching (e.g., product codes)
- Use 0.3-0.5 for general search (balanced)
- Use 0.6-1.0 for conceptual search (find similar meaning)

---

## Examples

### Complete Workflow Example

```bash
# 1. Register user
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"user@example.com","username":"john","password":"secure123","full_name":"John Doe"}'

# 2. Login
TOKEN=$(curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"john","password":"secure123"}' | jq -r '.token.access_token')

# 3. Upload asset
curl -X POST http://localhost:8000/api/assets/upload \
  -H "Authorization: Bearer $TOKEN" \
  -F "file=@presentation.pdf" \
  -F "title=Marketing Presentation" \
  -F "description=Q4 Strategy" \
  -F "tags=marketing,presentation,q4" \
  -F "category=marketing"

# 4. Search for assets
curl "http://localhost:8000/api/search?q=marketing&weight=0.3&size=10" \
  -H "Authorization: Bearer $TOKEN"

# 5. Download asset
curl "http://localhost:8000/api/assets/{asset_id}/download" \
  -H "Authorization: Bearer $TOKEN" \
  -o downloaded_file.pdf
```

---

## Notes

- All timestamps are in UTC
- File uploads are limited to 100MB by default (configurable)
- Supported file types: PDF, images (PNG, JPG, GIF), videos (MP4, MOV, AVI), documents (DOC, DOCX, XLS, XLSX)
- Thumbnails are automatically generated for images
- Search queries are logged for analytics
- Embeddings are cached for performance

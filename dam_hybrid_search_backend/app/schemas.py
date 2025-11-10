from pydantic import BaseModel, Field, validator
from typing import Optional, List
from datetime import datetime
from enum import Enum

# Enums
class AssetType(str, Enum):
    PDF = "pdf"
    IMAGE = "image"
    VIDEO = "video"
    DOCUMENT = "document"
    OTHER = "other"

class AssetCategory(str, Enum):
    MARKETING = "marketing"
    DESIGN = "design"
    DOCUMENTATION = "documentation"
    MEDIA = "media"
    OTHER = "other"

# Asset Schemas
class AssetBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=2000)
    tags: Optional[List[str]] = Field(default_factory=list)
    asset_type: AssetType = Field(default=AssetType.OTHER)
    category: Optional[AssetCategory] = None
    metadata: Optional[dict] = Field(default_factory=dict)

class AssetCreate(AssetBase):
    pass

class AssetUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=2000)
    tags: Optional[List[str]] = None
    asset_type: Optional[AssetType] = None
    category: Optional[AssetCategory] = None
    metadata: Optional[dict] = None

class AssetInDB(AssetBase):
    id: int
    asset_id: str
    file_path: str
    thumbnail_path: Optional[str] = None
    file_size: int
    mime_type: str
    user_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class AssetResponse(AssetInDB):
    score: Optional[float] = None
    personalized_score: Optional[float] = None

# Index Schemas
class IndexAssetRequest(BaseModel):
    asset_id: str = Field(..., min_length=1)
    title: str = Field(..., min_length=1, max_length=255)
    tags: str = Field(default="")
    description: str = Field(default="")

class IndexResponse(BaseModel):
    status: str
    asset_id: str
    message: Optional[str] = None

# Search Schemas
class SearchRequest(BaseModel):
    query: str = Field(..., alias="q", min_length=1)
    semantic_weight: float = Field(default=0.3, alias="weight", ge=0.0, le=1.0)
    size: int = Field(default=10, alias="k", ge=1, le=100)
    offset: int = Field(default=0, alias="offset", ge=0)
    filters: Optional[dict] = Field(default_factory=dict)
    sort_by: Optional[str] = Field(default="score")
    sort_order: Optional[str] = Field(default="desc")

    @validator("sort_by")
    def validate_sort_by(cls, v):
        allowed = ["score", "created_at", "updated_at", "title"]
        if v not in allowed:
            raise ValueError(f"sort_by must be one of {allowed}")
        return v

    @validator("sort_order")
    def validate_sort_order(cls, v):
        if v not in ["asc", "desc"]:
            raise ValueError("sort_order must be 'asc' or 'desc'")
        return v

class SearchHit(BaseModel):
    id: str = Field(..., alias="_id")
    score: float = Field(..., alias="_score")
    source: dict = Field(..., alias="_source")

    class Config:
        populate_by_name = True

class SearchResponse(BaseModel):
    total: int
    max_score: Optional[float]
    hits: List[SearchHit]
    took: int  # milliseconds
    page: int
    size: int
    total_pages: int

# Feedback Schemas
class FeedbackRequest(BaseModel):
    asset_id: str = Field(..., min_length=1)
    relevant: bool
    query: Optional[str] = None
    user_id: Optional[int] = None

class FeedbackResponse(BaseModel):
    status: str
    message: str

# User Schemas
class UserBase(BaseModel):
    email: str = Field(..., max_length=255)
    username: str = Field(..., min_length=3, max_length=50)
    full_name: Optional[str] = Field(None, max_length=255)

class UserCreate(UserBase):
    password: str = Field(..., min_length=8)

class UserUpdate(BaseModel):
    email: Optional[str] = Field(None, max_length=255)
    username: Optional[str] = Field(None, min_length=3, max_length=50)
    full_name: Optional[str] = Field(None, max_length=255)
    password: Optional[str] = Field(None, min_length=8)

class UserInDB(UserBase):
    id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class UserResponse(UserInDB):
    pass

# Authentication Schemas
class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int

class TokenData(BaseModel):
    user_id: Optional[int] = None
    username: Optional[str] = None

class LoginRequest(BaseModel):
    username: str
    password: str

class LoginResponse(BaseModel):
    user: UserResponse
    token: Token

# Upload Schemas
class UploadResponse(BaseModel):
    asset_id: str
    file_path: str
    thumbnail_path: Optional[str] = None
    file_size: int
    mime_type: str
    message: str

# Health Check
class HealthResponse(BaseModel):
    status: str
    version: str
    opensearch_status: str
    database_status: str

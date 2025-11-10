from pydantic_settings import BaseSettings
from pydantic import Field, validator
from typing import Optional
import os

class Settings(BaseSettings):
    # Application
    APP_NAME: str = "DAM Insight Engine"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = Field(default=False, env="DEBUG")

    # Server
    HOST: str = Field(default="0.0.0.0", env="HOST")
    PORT: int = Field(default=8000, env="PORT")

    # OpenSearch
    OPENSEARCH_HOST: str = Field(default="localhost", env="OPENSEARCH_HOST")
    OPENSEARCH_PORT: int = Field(default=9200, env="OPENSEARCH_PORT")
    OPENSEARCH_USER: str = Field(default="admin", env="OPENSEARCH_USER")
    OPENSEARCH_PASS: str = Field(default="admin", env="OPENSEARCH_PASS")
    OPENSEARCH_USE_SSL: bool = Field(default=False, env="OPENSEARCH_USE_SSL")
    OPENSEARCH_VERIFY_CERTS: bool = Field(default=False, env="OPENSEARCH_VERIFY_CERTS")
    INDEX_NAME: str = Field(default="dam_assets_hybrid", env="INDEX_NAME")

    # Embedding & ML
    EMBEDDING_DIR: str = Field(default="app/data/embeddings", env="EMBEDDING_DIR")
    MODEL_PATH: str = Field(default="intfloat/e5-multilingual-base", env="MODEL_PATH")
    EMBEDDING_DIMENSION: int = Field(default=768, env="EMBEDDING_DIMENSION")
    MODEL_DIR: str = Field(default="app/models", env="MODEL_DIR")

    # File Storage
    UPLOAD_DIR: str = Field(default="app/data/uploads", env="UPLOAD_DIR")
    MAX_UPLOAD_SIZE: int = Field(default=100 * 1024 * 1024, env="MAX_UPLOAD_SIZE")  # 100MB
    ALLOWED_EXTENSIONS: list = Field(
        default=["pdf", "png", "jpg", "jpeg", "gif", "mp4", "mov", "avi", "doc", "docx", "xls", "xlsx"],
        env="ALLOWED_EXTENSIONS"
    )
    THUMBNAIL_DIR: str = Field(default="app/data/thumbnails", env="THUMBNAIL_DIR")

    # Database
    DATABASE_URL: str = Field(
        default="sqlite:///./app/data/dam.db",
        env="DATABASE_URL"
    )

    # Authentication
    SECRET_KEY: str = Field(
        default="your-secret-key-change-this-in-production",
        env="SECRET_KEY"
    )
    ALGORITHM: str = Field(default="HS256", env="ALGORITHM")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=30, env="ACCESS_TOKEN_EXPIRE_MINUTES")
    REFRESH_TOKEN_EXPIRE_DAYS: int = Field(default=7, env="REFRESH_TOKEN_EXPIRE_DAYS")

    # Search Configuration
    DEFAULT_SEARCH_SIZE: int = Field(default=10, env="DEFAULT_SEARCH_SIZE")
    MAX_SEARCH_SIZE: int = Field(default=100, env="MAX_SEARCH_SIZE")
    DEFAULT_SEMANTIC_WEIGHT: float = Field(default=0.3, env="DEFAULT_SEMANTIC_WEIGHT")

    # CORS
    CORS_ORIGINS: list = Field(
        default=["http://localhost:5173", "http://localhost:3000", "http://localhost:8080"],
        env="CORS_ORIGINS"
    )

    # Logging
    LOG_LEVEL: str = Field(default="INFO", env="LOG_LEVEL")
    LOG_FILE: str = Field(default="app/data/logs/system.log", env="LOG_FILE")

    @validator("EMBEDDING_DIR", "MODEL_DIR", "UPLOAD_DIR", "THUMBNAIL_DIR", always=True)
    def create_directories(cls, v):
        """Ensure directories exist"""
        os.makedirs(v, exist_ok=True)
        return v

    @validator("DATABASE_URL", always=True)
    def create_db_directory(cls, v):
        """Ensure database directory exists"""
        if v.startswith("sqlite"):
            db_path = v.replace("sqlite:///", "")
            db_dir = os.path.dirname(db_path)
            if db_dir:
                os.makedirs(db_dir, exist_ok=True)
        return v

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True

settings = Settings()

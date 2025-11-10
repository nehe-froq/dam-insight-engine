from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from typing import List, Optional
import uuid
from datetime import datetime

from app.database import get_db
from app.models import User, Asset
from app.schemas import (
    AssetResponse,
    AssetUpdate,
    UploadResponse
)
from app.auth import get_current_user
from app.core.file_storage import FileStorage
from app.core.embedding_service import EmbeddingService
from app.core.index_manager import IndexManager
from app.config import settings

router = APIRouter()
file_storage = FileStorage()
embedder = EmbeddingService()
indexer = IndexManager()

@router.post("/upload", response_model=UploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_asset(
    file: UploadFile = File(...),
    title: str = Form(...),
    description: Optional[str] = Form(None),
    tags: Optional[str] = Form(None),
    category: Optional[str] = Form(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Upload a new asset file"""
    # Check file size
    file_data = await file.read()
    if len(file_data) > settings.MAX_UPLOAD_SIZE:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File too large. Max size: {settings.MAX_UPLOAD_SIZE / (1024*1024):.0f}MB"
        )

    # Save file
    try:
        file_path, unique_filename, file_size, mime_type, asset_type = await file_storage.save_file(
            file_data, file.filename
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

    # Create thumbnail
    thumbnail_path = file_storage.create_thumbnail(file_path, asset_type)

    # Generate asset ID
    asset_id = str(uuid.uuid4())

    # Parse tags
    tags_list = [tag.strip() for tag in tags.split(",")] if tags else []

    # Create database record
    db_asset = Asset(
        asset_id=asset_id,
        title=title,
        description=description or "",
        tags=tags_list,
        asset_type=asset_type,
        category=category,
        file_path=file_path,
        thumbnail_path=thumbnail_path,
        file_size=file_size,
        mime_type=mime_type,
        user_id=current_user.id,
        metadata={"original_filename": file.filename}
    )

    db.add(db_asset)
    db.commit()
    db.refresh(db_asset)

    # Index in OpenSearch
    try:
        text = f"{title} {' '.join(tags_list)} {description or ''}"
        embedding = embedder.generate(text, asset_id)

        index_doc = {
            "asset_id": asset_id,
            "title": title,
            "description": description or "",
            "tags": " ".join(tags_list),
            "asset_type": asset_type,
            "category": category,
            "user_id": current_user.id,
            "file_path": file_path,
            "thumbnail_path": thumbnail_path,
            "file_size": file_size,
            "mime_type": mime_type,
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat(),
            "embedding": embedding
        }

        indexer.index_doc(index_doc, asset_id)
    except Exception as e:
        # If indexing fails, still return success but log the error
        print(f"Failed to index asset: {e}")

    return {
        "asset_id": asset_id,
        "file_path": file_path,
        "thumbnail_path": thumbnail_path,
        "file_size": file_size,
        "mime_type": mime_type,
        "message": "Asset uploaded successfully"
    }

@router.get("/{asset_id}", response_model=AssetResponse)
def get_asset(
    asset_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get asset by ID"""
    asset = db.query(Asset).filter(Asset.asset_id == asset_id).first()

    if not asset:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Asset not found"
        )

    return asset

@router.get("/{asset_id}/download")
def download_asset(
    asset_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Download asset file"""
    asset = db.query(Asset).filter(Asset.asset_id == asset_id).first()

    if not asset:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Asset not found"
        )

    if not file_storage.file_exists(asset.file_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found on storage"
        )

    return FileResponse(
        path=asset.file_path,
        filename=asset.metadata.get("original_filename", "download"),
        media_type=asset.mime_type
    )

@router.get("/{asset_id}/thumbnail")
def get_thumbnail(
    asset_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get asset thumbnail"""
    asset = db.query(Asset).filter(Asset.asset_id == asset_id).first()

    if not asset:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Asset not found"
        )

    if not asset.thumbnail_path or not file_storage.file_exists(asset.thumbnail_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Thumbnail not found"
        )

    return FileResponse(
        path=asset.thumbnail_path,
        media_type="image/jpeg"
    )

@router.put("/{asset_id}", response_model=AssetResponse)
def update_asset(
    asset_id: str,
    update_data: AssetUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update asset metadata"""
    asset = db.query(Asset).filter(Asset.asset_id == asset_id).first()

    if not asset:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Asset not found"
        )

    # Check ownership
    if asset.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this asset"
        )

    # Update fields
    update_dict = update_data.dict(exclude_unset=True)
    for field, value in update_dict.items():
        setattr(asset, field, value)

    db.commit()
    db.refresh(asset)

    # Update in OpenSearch
    try:
        text = f"{asset.title} {' '.join(asset.tags or [])} {asset.description or ''}"
        embedding = embedder.generate(text, asset_id)

        index_doc = {
            "title": asset.title,
            "description": asset.description or "",
            "tags": " ".join(asset.tags or []),
            "asset_type": asset.asset_type,
            "category": asset.category,
            "updated_at": datetime.utcnow().isoformat(),
            "embedding": embedding
        }

        indexer.update_doc(asset_id, index_doc)
    except Exception as e:
        print(f"Failed to update index: {e}")

    return asset

@router.delete("/{asset_id}")
def delete_asset(
    asset_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete asset"""
    asset = db.query(Asset).filter(Asset.asset_id == asset_id).first()

    if not asset:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Asset not found"
        )

    # Check ownership
    if asset.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this asset"
        )

    # Delete files
    file_storage.delete_file(asset.file_path)
    if asset.thumbnail_path:
        file_storage.delete_thumbnail(asset.thumbnail_path)

    # Delete from database
    db.delete(asset)
    db.commit()

    # Delete from OpenSearch
    try:
        indexer.delete_doc(asset_id)
    except Exception as e:
        print(f"Failed to delete from index: {e}")

    return {"message": "Asset deleted successfully", "asset_id": asset_id}

@router.get("/", response_model=List[AssetResponse])
def list_assets(
    skip: int = 0,
    limit: int = 20,
    asset_type: Optional[str] = None,
    category: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List user's assets with pagination and filters"""
    query = db.query(Asset).filter(Asset.user_id == current_user.id)

    if asset_type:
        query = query.filter(Asset.asset_type == asset_type)

    if category:
        query = query.filter(Asset.category == category)

    assets = query.order_by(Asset.created_at.desc()).offset(skip).limit(limit).all()

    return assets

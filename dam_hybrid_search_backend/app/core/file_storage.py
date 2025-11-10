import os
import shutil
import uuid
from typing import Optional, Tuple
from pathlib import Path
from PIL import Image
import mimetypes

from app.config import settings

class FileStorage:
    def __init__(self):
        self.upload_dir = Path(settings.UPLOAD_DIR)
        self.thumbnail_dir = Path(settings.THUMBNAIL_DIR)
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        self.thumbnail_dir.mkdir(parents=True, exist_ok=True)

    def generate_unique_filename(self, original_filename: str) -> Tuple[str, str]:
        """
        Generate a unique filename while preserving the extension

        Returns:
            Tuple of (unique_filename, file_extension)
        """
        file_ext = Path(original_filename).suffix.lower()
        unique_id = str(uuid.uuid4())
        unique_filename = f"{unique_id}{file_ext}"
        return unique_filename, file_ext

    def get_mime_type(self, filename: str) -> str:
        """Get MIME type from filename"""
        mime_type, _ = mimetypes.guess_type(filename)
        return mime_type or "application/octet-stream"

    def get_asset_type(self, mime_type: str, file_ext: str) -> str:
        """Determine asset type from MIME type and extension"""
        if mime_type.startswith("image/"):
            return "image"
        elif mime_type.startswith("video/"):
            return "video"
        elif mime_type == "application/pdf":
            return "pdf"
        elif file_ext in [".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx"]:
            return "document"
        else:
            return "other"

    def is_allowed_file(self, filename: str) -> bool:
        """Check if file extension is allowed"""
        file_ext = Path(filename).suffix.lower().replace(".", "")
        return file_ext in settings.ALLOWED_EXTENSIONS

    async def save_file(self, file_data: bytes, original_filename: str) -> Tuple[str, str, int, str, str]:
        """
        Save uploaded file to disk

        Args:
            file_data: Binary file data
            original_filename: Original filename from upload

        Returns:
            Tuple of (file_path, unique_filename, file_size, mime_type, asset_type)
        """
        if not self.is_allowed_file(original_filename):
            raise ValueError(f"File type not allowed: {original_filename}")

        # Generate unique filename
        unique_filename, file_ext = self.generate_unique_filename(original_filename)

        # Get MIME type and asset type
        mime_type = self.get_mime_type(original_filename)
        asset_type = self.get_asset_type(mime_type, file_ext)

        # Save file
        file_path = self.upload_dir / unique_filename
        with open(file_path, "wb") as f:
            f.write(file_data)

        file_size = len(file_data)

        return str(file_path), unique_filename, file_size, mime_type, asset_type

    def create_thumbnail(self, file_path: str, asset_type: str) -> Optional[str]:
        """
        Create a thumbnail for the asset

        Args:
            file_path: Path to the original file
            asset_type: Type of asset (image, video, pdf, etc.)

        Returns:
            Path to thumbnail or None if thumbnail creation failed
        """
        try:
            if asset_type == "image":
                return self._create_image_thumbnail(file_path)
            elif asset_type == "pdf":
                return self._create_pdf_thumbnail(file_path)
            # For other types, we could add video thumbnail extraction, etc.
            return None
        except Exception as e:
            print(f"Failed to create thumbnail: {e}")
            return None

    def _create_image_thumbnail(self, file_path: str, size: Tuple[int, int] = (300, 300)) -> str:
        """Create thumbnail for image file"""
        img = Image.open(file_path)

        # Convert RGBA to RGB if necessary
        if img.mode in ("RGBA", "LA", "P"):
            background = Image.new("RGB", img.size, (255, 255, 255))
            if img.mode == "P":
                img = img.convert("RGBA")
            background.paste(img, mask=img.split()[-1] if img.mode in ("RGBA", "LA") else None)
            img = background

        # Create thumbnail
        img.thumbnail(size, Image.Resampling.LANCZOS)

        # Save thumbnail
        thumbnail_filename = Path(file_path).stem + "_thumb.jpg"
        thumbnail_path = self.thumbnail_dir / thumbnail_filename
        img.save(thumbnail_path, "JPEG", quality=85, optimize=True)

        return str(thumbnail_path)

    def _create_pdf_thumbnail(self, file_path: str) -> Optional[str]:
        """Create thumbnail for PDF file (first page)"""
        try:
            # This would require pdf2image or PyMuPDF (fitz)
            # For now, return None - can be implemented later
            # from pdf2image import convert_from_path
            # images = convert_from_path(file_path, first_page=1, last_page=1)
            # if images:
            #     thumbnail_filename = Path(file_path).stem + "_thumb.jpg"
            #     thumbnail_path = self.thumbnail_dir / thumbnail_filename
            #     images[0].save(thumbnail_path, "JPEG")
            #     return str(thumbnail_path)
            return None
        except Exception:
            return None

    def delete_file(self, file_path: str) -> bool:
        """Delete a file from storage"""
        try:
            path = Path(file_path)
            if path.exists():
                path.unlink()
                return True
            return False
        except Exception:
            return False

    def delete_thumbnail(self, thumbnail_path: str) -> bool:
        """Delete a thumbnail from storage"""
        return self.delete_file(thumbnail_path)

    def get_file_size(self, file_path: str) -> int:
        """Get file size in bytes"""
        try:
            return Path(file_path).stat().st_size
        except Exception:
            return 0

    def file_exists(self, file_path: str) -> bool:
        """Check if file exists"""
        return Path(file_path).exists()

    def cleanup_orphaned_files(self):
        """Clean up files that don't have database entries (advanced feature)"""
        # This would require database access to check which files are referenced
        # Can be implemented as a maintenance task
        pass

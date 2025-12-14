"""
Cloudinary photo upload service.
Handles profile photos and check-in/out photos with automatic optimization.
"""

from typing import Optional

import cloudinary
import cloudinary.uploader
from fastapi import UploadFile

from app.config import settings

# Configure Cloudinary
cloudinary.config(
    cloud_name=settings.cloudinary_cloud_name,
    api_key=settings.cloudinary_api_key,
    api_secret=settings.cloudinary_api_secret,
    secure=True,
)


class CloudinaryService:
    """Service for uploading photos to Cloudinary."""

    @staticmethod
    async def upload_profile_photo(file: UploadFile, user_id: int) -> str:
        """
        Upload user profile photo to Cloudinary.

        Args:
            file: Uploaded file from FastAPI
            user_id: User ID for unique naming

        Returns:
            Cloudinary secure URL of uploaded photo

        Raises:
            Exception: If upload fails
        """
        try:
            # Read file content
            contents = await file.read()

            # Upload to Cloudinary with transformations
            result = cloudinary.uploader.upload(
                contents,
                folder="chronos-work/profiles",
                public_id=f"profile-{user_id}",
                overwrite=True,
                resource_type="image",
                transformation=[
                    {"width": 500, "height": 500, "crop": "limit"},
                    {"quality": "auto"},
                    {"fetch_format": "auto"},
                ],
            )

            return result["secure_url"]

        except Exception as e:
            print(f"Cloudinary upload error: {e}")
            raise Exception(f"Erro ao fazer upload da foto: {str(e)}")

    @staticmethod
    async def upload_checkin_photo(
        file: UploadFile, user_id: int, checkin_id: Optional[int] = None
    ) -> str:
        """
        Upload check-in/out photo to Cloudinary.

        Args:
            file: Uploaded file from FastAPI
            user_id: User ID for folder organization
            checkin_id: Check-in ID for unique naming (optional)

        Returns:
            Cloudinary secure URL of uploaded photo

        Raises:
            Exception: If upload fails
        """
        try:
            # Read file content
            contents = await file.read()

            # Generate unique public ID
            import uuid
            public_id = f"checkin-{user_id}-{checkin_id or uuid.uuid4()}"

            # Upload to Cloudinary with transformations
            result = cloudinary.uploader.upload(
                contents,
                folder="chronos-work/checkins",
                public_id=public_id,
                resource_type="image",
                transformation=[
                    {"width": 1000, "height": 1000, "crop": "limit"},
                    {"quality": "auto"},
                    {"fetch_format": "auto"},
                ],
            )

            return result["secure_url"]

        except Exception as e:
            print(f"Cloudinary upload error: {e}")
            raise Exception(f"Erro ao fazer upload da foto: {str(e)}")

    @staticmethod
    def delete_photo(public_id: str) -> bool:
        """
        Delete photo from Cloudinary.

        Args:
            public_id: Cloudinary public ID of the photo

        Returns:
            True if deleted successfully, False otherwise
        """
        try:
            result = cloudinary.uploader.destroy(public_id)
            return result.get("result") == "ok"
        except Exception as e:
            print(f"Cloudinary delete error: {e}")
            return False

import os
from pathlib import Path
from uuid import UUID

from minio import Minio
from minio.error import S3Error

from app.core.config import get_settings

settings = get_settings()


class StorageService:
    def __init__(self):
        self.client = Minio(
            settings.minio_endpoint,
            access_key=settings.minio_access_key,
            secret_key=settings.minio_secret_key,
            secure=False,
        )
        self.bucket = settings.minio_bucket
        self._ensure_bucket()

    def _ensure_bucket(self):
        try:
            if not self.client.bucket_exists(self.bucket):
                self.client.make_bucket(self.bucket)
        except S3Error:
            pass

    def upload_file(self, file_path: str, object_name: str) -> str:
        self.client.fput_object(self.bucket, object_name, file_path)
        return object_name

    def upload_bytes(self, data: bytes, object_name: str, content_type: str = "application/octet-stream") -> str:
        from io import BytesIO

        self.client.put_object(
            self.bucket,
            object_name,
            BytesIO(data),
            length=len(data),
            content_type=content_type,
        )
        return object_name

    def download_file(self, object_name: str, file_path: str) -> str:
        self.client.fget_object(self.bucket, object_name, file_path)
        return file_path

    def get_object_url(self, object_name: str, expires: int = 3600) -> str:
        try:
            url = self.client.presigned_get_object(self.bucket, object_name, expires=expires)
            return url
        except S3Error:
            return ""

    def delete_file(self, object_name: str) -> bool:
        try:
            self.client.remove_object(self.bucket, object_name)
            return True
        except S3Error:
            return False


storage_service = StorageService()

import os
from pathlib import Path
from typing import Optional
from uuid import UUID

from app.core.config import get_settings

settings = get_settings()


class StorageService:
    def __init__(self):
        self._client = None
        self.bucket = settings.minio_bucket
        self._use_local = False
        
        self._local_storage_path = Path("./data/storage")
        self._local_storage_path.mkdir(parents=True, exist_ok=True)

    @property
    def client(self):
        if self._client is None:
            try:
                from minio import Minio
                self._client = Minio(
                    settings.minio_endpoint,
                    access_key=settings.minio_access_key,
                    secret_key=settings.minio_secret_key,
                    secure=False,
                )
                self._ensure_bucket()
            except Exception:
                self._use_local = True
        return self._client

    def _ensure_bucket(self):
        if self._use_local:
            return
        try:
            from minio.error import S3Error
            if not self.client.bucket_exists(self.bucket):
                self.client.make_bucket(self.bucket)
        except Exception:
            self._use_local = True

    def upload_file(self, file_path: str, object_name: str) -> str:
        if self._use_local:
            dest = self._local_storage_path / object_name
            dest.parent.mkdir(parents=True, exist_ok=True)
            Path(file_path).copy(dest)
            return object_name
        
        self.client.fput_object(self.bucket, object_name, file_path)
        return object_name

    def upload_bytes(self, data: bytes, object_name: str, content_type: str = "application/octet-stream") -> str:
        if self._use_local:
            dest = self._local_storage_path / object_name
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
            return object_name
        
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
        if self._use_local:
            src = self._local_storage_path / object_name
            Path(file_path).write_bytes(src.read_bytes())
            return file_path
        
        self.client.fget_object(self.bucket, object_name, file_path)
        return file_path

    def get_object_url(self, object_name: str, expires: int = 3600) -> str:
        if self._use_local:
            return f"/storage/{object_name}"
        
        try:
            from minio.error import S3Error
            url = self.client.presigned_get_object(self.bucket, object_name, expires=expires)
            return url
        except Exception:
            return ""

    def delete_file(self, object_name: str) -> bool:
        if self._use_local:
            try:
                (self._local_storage_path / object_name).unlink()
                return True
            except Exception:
                return False
        
        try:
            from minio.error import S3Error
            self.client.remove_object(self.bucket, object_name)
            return True
        except Exception:
            return False


storage_service = StorageService()
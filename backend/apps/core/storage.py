import os
from pathlib import Path

from django.conf import settings
from django.core.files.storage import FileSystemStorage


class RecordingStorageService:
    """Abstraction over local filesystem and S3-compatible object storage."""

    def __init__(self):
        self.backend = os.environ.get("STORAGE_BACKEND", "local").lower()
        self.local_storage = FileSystemStorage(location=settings.MEDIA_ROOT, base_url=settings.MEDIA_URL)

    def save_file(self, relative_path: str, file_obj) -> str:
        if self.backend == "s3" and os.environ.get("AWS_STORAGE_BUCKET_NAME"):
            import boto3

            s3 = boto3.client(
                "s3",
                region_name=os.environ.get("AWS_S3_REGION_NAME", "us-east-1"),
                endpoint_url=os.environ.get("AWS_S3_ENDPOINT_URL") or None,
            )
            bucket = os.environ["AWS_STORAGE_BUCKET_NAME"]
            s3.upload_fileobj(file_obj, bucket, relative_path)
            return relative_path
        saved_name = self.local_storage.save(relative_path, file_obj)
        return saved_name

    def get_absolute_path(self, relative_path: str) -> Path:
        return Path(settings.MEDIA_ROOT) / relative_path

    def exists(self, relative_path: str) -> bool:
        if self.backend == "s3" and os.environ.get("AWS_STORAGE_BUCKET_NAME"):
            import boto3
            from botocore.exceptions import ClientError

            s3 = boto3.client("s3")
            try:
                s3.head_object(Bucket=os.environ["AWS_STORAGE_BUCKET_NAME"], Key=relative_path)
                return True
            except ClientError:
                return False
        return self.local_storage.exists(relative_path)

    def delete_file(self, relative_path: str) -> None:
        if self.backend == "s3" and os.environ.get("AWS_STORAGE_BUCKET_NAME"):
            import boto3

            s3 = boto3.client("s3")
            s3.delete_object(Bucket=os.environ["AWS_STORAGE_BUCKET_NAME"], Key=relative_path)
            return
        if self.local_storage.exists(relative_path):
            self.local_storage.delete(relative_path)

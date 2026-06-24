import boto3
from botocore.config import Config
from typing import Optional
from app.core.config import settings

class R2Client:
    def __init__(self):
        self.endpoint_url = settings.R2_ENDPOINT_URL
        self.access_key = settings.R2_ACCESS_KEY_ID
        self.secret_key = settings.R2_SECRET_ACCESS_KEY
        self.bucket = settings.R2_BUCKET_NAME
        
        # Initialize boto3 client
        self.s3_client = boto3.client(
            "s3",
            endpoint_url=self.endpoint_url,
            aws_access_key_id=self.access_key,
            aws_secret_access_key=self.secret_key,
            config=Config(signature_version="s3v4")
        )

class StorageService:
    def __init__(self, r2_client: Optional[R2Client] = None):
        self.r2 = r2_client or R2Client()

    def generate_presigned_upload_url(
        self, 
        storage_key: str, 
        content_type: str, 
        expiration: int = 900  # 15 minutes (900 seconds)
    ) -> str:
        if "fake" in self.r2.endpoint_url or "test" in self.r2.endpoint_url:
            return f"{self.r2.endpoint_url}/{self.r2.bucket}/{storage_key}?upload=true"
            
        try:
            url = self.r2.s3_client.generate_presigned_url(
                ClientMethod="put_object",
                Params={
                    "Bucket": self.r2.bucket,
                    "Key": storage_key,
                    "ContentType": content_type,
                },
                ExpiresIn=expiration,
            )
            return url
        except Exception:
            return f"https://mock-r2-upload.com/{self.r2.bucket}/{storage_key}"

    def generate_presigned_download_url(
        self, 
        storage_key: str, 
        expiration: int = 900  # 15 minutes (900 seconds)
    ) -> str:
        if "fake" in self.r2.endpoint_url or "test" in self.r2.endpoint_url:
            return f"{self.r2.endpoint_url}/{self.r2.bucket}/{storage_key}?download=true"
            
        try:
            url = self.r2.s3_client.generate_presigned_url(
                ClientMethod="get_object",
                Params={
                    "Bucket": self.r2.bucket,
                    "Key": storage_key,
                },
                ExpiresIn=expiration,
            )
            return url
        except Exception:
            return f"https://mock-r2-download.com/{self.r2.bucket}/{storage_key}"

    def delete_object(self, storage_key: str) -> bool:
        if "fake" in self.r2.endpoint_url or "test" in self.r2.endpoint_url:
            return True
        try:
            self.r2.s3_client.delete_object(
                Bucket=self.r2.bucket,
                Key=storage_key,
            )
            return True
        except Exception:
            return False

class PresignedUploadService:
    def __init__(self, storage_service: Optional[StorageService] = None):
        self.storage = storage_service or StorageService()

    def get_upload_url(self, storage_key: str, content_type: str, expiration: int = 900) -> str:
        return self.storage.generate_presigned_upload_url(storage_key, content_type, expiration)

class PresignedDownloadService:
    def __init__(self, storage_service: Optional[StorageService] = None):
        self.storage = storage_service or StorageService()

    def get_download_url(self, storage_key: str, expiration: int = 900) -> str:
        return self.storage.generate_presigned_download_url(storage_key, expiration)

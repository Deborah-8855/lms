import os
import boto3
from botocore.config import Config
from worker.config import Settings


def s3_client(settings: Settings):
    cfg = Config(
        s3={"addressing_style": "path"} if settings.s3_use_path_style else {}
    )

    return boto3.client(
        "s3",
        endpoint_url=settings.s3_endpoint,
        aws_access_key_id=settings.s3_access_key,
        aws_secret_access_key=settings.s3_secret_key,
        config=cfg,
        region_name="us-east-1",
    )


def download_pdf(settings: Settings, bucket: str, key: str, out_path: str) -> str:
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    client = s3_client(settings)
    client.download_file(bucket, key, out_path)
    return out_path

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    database_url: str
    rabbitmq_url: str

    s3_endpoint: str
    s3_access_key: str
    s3_secret_key: str
    s3_bucket: str
    s3_use_path_style: bool

    queue_name: str = "ingest_pdf"
    tmp_dir: str = "/tmp/ai-ingestion"


def get_settings() -> Settings:
    return Settings(
        database_url=os.environ["DATABASE_URL"],
        rabbitmq_url=os.environ["RABBITMQ_URL"],
        s3_endpoint=os.environ["S3_ENDPOINT"],
        s3_access_key=os.environ["S3_ACCESS_KEY"],
        s3_secret_key=os.environ["S3_SECRET_KEY"],
        s3_bucket=os.environ.get("S3_BUCKET", "lms-content"),
        s3_use_path_style=os.environ.get("S3_USE_PATH_STYLE", "true").lower() in ("1", "true", "yes"),
    )

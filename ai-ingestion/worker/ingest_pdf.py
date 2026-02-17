import os
import traceback
from typing import Dict, Any

from worker.config import Settings
from worker.storage import download_pdf
from worker.extract import extract_blocks
from worker.chunk import chunk_blocks
from worker.db import get_conn, update_doc_status, insert_chunks, delete_existing_chunks


def ingest_one(settings: Settings, job: Dict[str, Any]) -> None:
    """
    Job expected:
    {
      "doc_id": 1,
      "bucket": "lms-content",
      "storage_path": "ai-docs/1/file.pdf",
      "doc_type": "syllabus",
      "metadata": {...}
    }
    """
    doc_id = int(job["doc_id"])
    bucket = job.get("bucket") or settings.s3_bucket
    key = job["storage_path"]
    doc_type = job.get("doc_type", "other")
    meta = job.get("metadata", {}) or {}

    os.makedirs(settings.tmp_dir, exist_ok=True)
    local_pdf = os.path.join(settings.tmp_dir, f"doc_{doc_id}.pdf")

    # Mark processing
    with get_conn(settings.database_url) as conn:
        conn.execute("BEGIN")
        update_doc_status(conn, doc_id, "processing", "Downloading PDF from MinIO")
        conn.commit()

    try:
        # Download
        download_pdf(settings, bucket=bucket, key=key, out_path=local_pdf)

        # Extract
        with get_conn(settings.database_url) as conn:
            conn.execute("BEGIN")
            update_doc_status(conn, doc_id, "processing", "Extracting text blocks")
            conn.commit()

        blocks = extract_blocks(local_pdf)

        # Chunk
        chunks = chunk_blocks(blocks, {"doc_type": doc_type, **meta})

        # Insert
        with get_conn(settings.database_url) as conn:
            conn.execute("BEGIN")
            update_doc_status(conn, doc_id, "processing", f"Inserting {len(chunks)} chunks")
            delete_existing_chunks(conn, doc_id)
            inserted = insert_chunks(conn, doc_id, chunks)
            update_doc_status(conn, doc_id, "done", f"Inserted chunks={inserted}")
            conn.commit()

        print(f"[ai_ingestion_worker] DONE doc_id={doc_id} chunks={len(chunks)}")

    except Exception as e:
        err = f"{type(e).__name__}: {e}"
        tb = traceback.format_exc()

        with get_conn(settings.database_url) as conn:
            conn.execute("BEGIN")
            update_doc_status(conn, doc_id, "failed", err)
            conn.commit()

        print("[ai_ingestion_worker] FAILED:", err)
        print(tb)

    finally:
        if os.path.exists(local_pdf):
            try:
                os.remove(local_pdf)
            except Exception:
                pass

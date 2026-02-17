from typing import List, Optional, Dict, Any
import json
import psycopg
from psycopg.rows import dict_row
from worker.chunk import Chunk


def get_conn(database_url: str):
    return psycopg.connect(database_url, row_factory=dict_row)


def update_doc_status(conn, doc_id: int, status: str, message: Optional[str] = None):
    conn.execute(
        """
        UPDATE ai.source_documents
        SET status = %s,
            status_message = %s,
            updated_at = now()
        WHERE id = %s
        """,
        (status, message, doc_id),
    )


def delete_existing_chunks(conn, doc_id: int):
    conn.execute("DELETE FROM ai.source_chunks WHERE source_document_id = %s", (doc_id,))


def insert_chunks(conn, doc_id: int, chunks: List[Chunk]) -> int:
    inserted = 0
    for idx, ch in enumerate(chunks):
        conn.execute(
            """
            INSERT INTO ai.source_chunks
              (source_document_id, chunk_index, heading, page_start, page_end, text, metadata, created_at, updated_at)
            VALUES
              (%s, %s, %s, %s, %s, %s, %s::jsonb, now(), now())
            """,
            (
                doc_id,
                idx,
                ch.heading,
                ch.page_start,
                ch.page_end,
                ch.text,
                json.dumps(ch.metadata, ensure_ascii=False),
            ),
        )
        inserted += 1
    return inserted

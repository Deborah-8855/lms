import re
from dataclasses import dataclass
from typing import List, Optional, Dict, Any
from worker.extract import Block

HEADING_RE = re.compile(r"^\s*\d+(\.\d+)+\s+.+$")
EXERCISE_RE = re.compile(r"^\s*(Exercise)\s+\d+(\.\d+)?", re.IGNORECASE)
EXAMPLE_RE = re.compile(r"^\s*(Example)\s+\d+(\.\d+)?", re.IGNORECASE)


@dataclass
class Chunk:
    heading: Optional[str]
    page_start: int
    page_end: int
    text: str
    metadata: Dict[str, Any]


def classify(first_line: str) -> Optional[str]:
    if EXERCISE_RE.match(first_line):
        return "exercise"
    if EXAMPLE_RE.match(first_line):
        return "worked_example"
    if HEADING_RE.match(first_line):
        return "heading"
    return None


def chunk_blocks(blocks: List[Block], base_meta: Dict[str, Any]) -> List[Chunk]:
    chunks: List[Chunk] = []

    cur_heading: Optional[str] = None
    cur_type: str = "section_body"
    cur_text: List[str] = []
    page_start: Optional[int] = None
    page_end: Optional[int] = None

    def flush():
        nonlocal cur_text, page_start, page_end, cur_heading, cur_type
        if not cur_text or page_start is None or page_end is None:
            cur_text = []
            return

        text = "\n\n".join(cur_text).strip()
        if not text:
            cur_text = []
            return

        meta = {**base_meta, "chunk_type": cur_type}
        chunks.append(
            Chunk(
                heading=cur_heading,
                page_start=page_start,
                page_end=page_end,
                text=text,
                metadata=meta,
            )
        )

        cur_text = []
        cur_type = "section_body"

    for b in blocks:
        lines = b.text.splitlines()
        first_line = lines[0].strip() if lines else ""

        kind = classify(first_line)

        if page_start is None:
            page_start = b.page_num
        page_end = b.page_num

        # Heading starts a new chunk
        if kind == "heading":
            flush()
            cur_heading = first_line
            cur_type = "section_body"
            page_start = b.page_num
            page_end = b.page_num
            cur_text.append(b.text)
            continue

        # Exercise/Example becomes its own chunk
        if kind in ("exercise", "worked_example"):
            flush()
            cur_heading = first_line
            cur_type = kind
            page_start = b.page_num
            page_end = b.page_num
            cur_text.append(b.text)
            flush()
            cur_heading = None
            page_start = None
            page_end = None
            continue

        # Normal text
        cur_text.append(b.text)

        # Size guard
        if sum(len(t) for t in cur_text) > 8000:
            flush()
            cur_heading = None
            page_start = None
            page_end = None

    flush()
    return chunks

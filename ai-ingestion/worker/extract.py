from dataclasses import dataclass
from typing import List
import fitz  # PyMuPDF


@dataclass
class Block:
    page_num: int  # 1-based PDF page number
    text: str


def extract_blocks(pdf_path: str) -> List[Block]:
    doc = fitz.open(pdf_path)
    blocks: List[Block] = []

    for p in range(len(doc)):
        page = doc[p]
        raw = page.get_text("blocks")  # (x0,y0,x1,y1,text,block_no,block_type)

        for b in raw:
            text = (b[4] or "").strip()
            if not text:
                continue

            # Normalize whitespace and remove empty lines
            text = "\n".join(line.strip() for line in text.splitlines() if line.strip())
            if text:
                blocks.append(Block(page_num=p + 1, text=text))

    return blocks

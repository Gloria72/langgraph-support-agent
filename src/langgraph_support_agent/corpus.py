from __future__ import annotations

import re
from pathlib import Path

from .models import Chunk, Document


DEFAULT_CORPUS_DIR = Path(__file__).resolve().parents[2] / "knowledge_base"


def load_documents(corpus_dir: str | Path = DEFAULT_CORPUS_DIR) -> list[Document]:
    root = Path(corpus_dir)
    docs: list[Document] = []
    for path in sorted(root.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        title = first_heading(text) or path.stem
        docs.append(Document(repo=path.stem, path=path, title=title, text=text))
    return docs


def chunk_documents(documents: list[Document], *, chunk_size: int = 900, overlap: int = 120) -> list[Chunk]:
    chunks: list[Chunk] = []
    for doc in documents:
        sections = split_sections(doc.text)
        index = 0
        for section in sections:
            for text in sliding_chunks(section, chunk_size=chunk_size, overlap=overlap):
                chunks.append(
                    Chunk(
                        repo=doc.repo,
                        path=str(doc.path),
                        title=doc.title,
                        text=text,
                        index=index,
                    )
                )
                index += 1
    return chunks


def first_heading(text: str) -> str | None:
    for line in text.splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return None


def split_sections(text: str) -> list[str]:
    parts = re.split(r"\n(?=##? )", text)
    return [part.strip() for part in parts if part.strip()]


def sliding_chunks(text: str, *, chunk_size: int, overlap: int) -> list[str]:
    if len(text) <= chunk_size:
        return [text]
    chunks: list[str] = []
    start = 0
    while start < len(text):
        end = min(len(text), start + chunk_size)
        chunks.append(text[start:end].strip())
        if end == len(text):
            break
        start = max(0, end - overlap)
    return chunks


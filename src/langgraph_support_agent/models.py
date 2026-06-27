from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Literal, TypedDict


Intent = Literal["setup", "debug", "benchmark", "onboarding", "concept"]


@dataclass(frozen=True)
class Document:
    repo: str
    path: Path
    title: str
    text: str


@dataclass(frozen=True)
class Chunk:
    repo: str
    path: str
    title: str
    text: str
    index: int


@dataclass(frozen=True)
class Hit:
    chunk: Chunk
    score: float


class SupportState(TypedDict, total=False):
    question: str
    corpus_dir: str
    intent: Intent
    hits: list[dict[str, object]]
    answer: str
    confidence: float
    escalate: bool
    trace: list[str]


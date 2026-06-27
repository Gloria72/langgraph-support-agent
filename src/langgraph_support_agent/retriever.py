from __future__ import annotations

import math
import re
from collections import Counter, defaultdict

from .corpus import chunk_documents, load_documents
from .models import Chunk, Hit


TOKEN_RE = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_.:/-]*")


class LocalRetriever:
    def __init__(self, chunks: list[Chunk]) -> None:
        self.chunks = chunks
        self.chunk_tokens = [tokenize(chunk.text + " " + chunk.repo) for chunk in chunks]
        self.doc_freq: Counter[str] = Counter()
        for tokens in self.chunk_tokens:
            self.doc_freq.update(set(tokens))
        self.repo_terms = {chunk.repo: set(tokenize(chunk.repo.replace("-", " "))) for chunk in chunks}

    @classmethod
    def from_corpus(cls, corpus_dir: str) -> "LocalRetriever":
        return cls(chunk_documents(load_documents(corpus_dir)))

    def search(self, query: str, *, k: int = 4) -> list[Hit]:
        query_terms = tokenize(query)
        if not query_terms:
            return []
        scores: dict[int, float] = defaultdict(float)
        total_docs = max(len(self.chunks), 1)
        for idx, tokens in enumerate(self.chunk_tokens):
            counts = Counter(tokens)
            length_norm = math.sqrt(max(len(tokens), 1))
            for term in query_terms:
                if term in counts:
                    idf = math.log((1 + total_docs) / (1 + self.doc_freq[term])) + 1
                    scores[idx] += (counts[term] * idf) / length_norm
            repo = self.chunks[idx].repo.lower()
            if repo in query.lower():
                scores[idx] += 1.5
            if repo_alias_matches(repo, query):
                scores[idx] += 2.0
            text_lower = self.chunks[idx].text.lower()
            if "test" in query_terms and ("cargo test" in text_lower or "pytest" in text_lower):
                scores[idx] += 2.0
            if "run" in query_terms and "```" in text_lower:
                scores[idx] += 0.5
            if "benchmark" in query_terms and "--backend numpy" in text_lower:
                scores[idx] += 2.0
        ranked = sorted(scores.items(), key=lambda item: item[1], reverse=True)[:k]
        return [Hit(self.chunks[idx], round(score, 4)) for idx, score in ranked if score > 0]


def tokenize(text: str) -> list[str]:
    tokens: list[str] = []
    for match in TOKEN_RE.finditer(text):
        token = normalize_token(match.group(0))
        if token:
            tokens.append(token)
    return tokens


def normalize_token(token: str) -> str:
    token = token.lower()
    if token.endswith("ies") and len(token) > 4:
        return token[:-3] + "y"
    if token.endswith("s") and len(token) > 3 and not token.endswith("ss"):
        return token[:-1]
    return token


def repo_alias_matches(repo: str, query: str) -> bool:
    query = query.lower()
    aliases = {
        "sglang-observability-router": ["sglang", "router", "localhost"],
        "flashinfer-kernel-bench": ["flashinfer", "cuda", "numpy"],
        "rust-candle-gateway": ["rust", "candle", "cargo"],
    }
    return any(alias in query for alias in aliases.get(repo, []))

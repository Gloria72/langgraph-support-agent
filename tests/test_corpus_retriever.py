from __future__ import annotations

from langgraph_support_agent.corpus import DEFAULT_CORPUS_DIR, chunk_documents, load_documents
from langgraph_support_agent.retriever import LocalRetriever


def test_load_documents() -> None:
    docs = load_documents(DEFAULT_CORPUS_DIR)
    repos = {doc.repo for doc in docs}

    assert "sglang-observability-router" in repos
    assert "flashinfer-kernel-bench" in repos
    assert "rust-candle-gateway" in repos


def test_chunk_documents_preserves_repo_metadata() -> None:
    chunks = chunk_documents(load_documents(DEFAULT_CORPUS_DIR))

    assert chunks
    assert all(chunk.repo for chunk in chunks)
    assert all(chunk.text for chunk in chunks)


def test_retriever_finds_rust_test_docs() -> None:
    retriever = LocalRetriever.from_corpus(str(DEFAULT_CORPUS_DIR))
    hits = retriever.search("How do I run cargo test for rust-candle-gateway?")

    assert hits
    assert hits[0].chunk.repo == "rust-candle-gateway"


"""Chunking strategies. Each function takes Documents and returns chunked Documents.

Parent-child chunking is a *retriever* strategy, so it lives in retrievers.py.
"""
import warnings

from langchain_core.documents import Document
from langchain_text_splitters import (
    CharacterTextSplitter,
    MarkdownHeaderTextSplitter,
    RecursiveCharacterTextSplitter,
)


def fixed_chunks(docs: list[Document], chunk_size=300, chunk_overlap=0) -> list[Document]:
    """Split on a single separator. Simple, but long paragraphs stay oversized."""
    splitter = CharacterTextSplitter(
        separator="\n\n", chunk_size=chunk_size, chunk_overlap=chunk_overlap
    )
    return splitter.split_documents(docs)


def recursive_chunks(docs: list[Document], chunk_size=500, chunk_overlap=75) -> list[Document]:
    """Paragraphs -> lines -> sentences -> words. The sensible default."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    return splitter.split_documents(docs)


def token_chunks(docs: list[Document], chunk_size=120, chunk_overlap=20) -> list[Document]:
    """Size measured in tokens (tiktoken). Approximate for Gemini's tokenizer.

    tiktoken downloads its encoding file on first use. If that fails (offline, proxy),
    we warn and fall back to ~4 characters per token.
    """
    try:
        splitter = RecursiveCharacterTextSplitter.from_tiktoken_encoder(
            encoding_name="cl100k_base", chunk_size=chunk_size, chunk_overlap=chunk_overlap
        )
        return splitter.split_documents(docs)
    except Exception as e:  # network / cache problems
        warnings.warn(
            f"tiktoken unavailable ({type(e).__name__}); approximating tokens as 4 chars each."
        )
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size * 4, chunk_overlap=chunk_overlap * 4
        )
        return splitter.split_documents(docs)


def markdown_chunks(docs: list[Document], chunk_size=500, chunk_overlap=50) -> list[Document]:
    """Split on Markdown headers; header path is kept in metadata (h1/h2/h3).

    Non-Markdown documents (e.g. PDF pages) fall back to recursive chunking.
    """
    header_splitter = MarkdownHeaderTextSplitter(
        headers_to_split_on=[("#", "h1"), ("##", "h2"), ("###", "h3")]
    )
    size_cap = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size, chunk_overlap=chunk_overlap
    )
    out: list[Document] = []
    for doc in docs:
        source = doc.metadata.get("source", "")
        if source.lower().endswith(".md"):
            sections = header_splitter.split_text(doc.page_content)
            for s in sections:
                s.metadata = {**doc.metadata, **s.metadata}
            out.extend(size_cap.split_documents(sections))
        else:
            out.extend(size_cap.split_documents([doc]))
    return out


def semantic_chunks(docs: list[Document], embeddings=None) -> list[Document]:
    """Split where the topic shifts (embedding-based). Needs API calls at ingest."""
    from langchain_experimental.text_splitter import SemanticChunker

    from .config import get_embeddings

    chunker = SemanticChunker(
        embeddings or get_embeddings(), breakpoint_threshold_type="percentile"
    )
    return chunker.split_documents(docs)


# Name -> function registry used by the CLI scripts
CHUNKERS = {
    "fixed": fixed_chunks,
    "recursive": recursive_chunks,
    "token": token_chunks,
    "markdown": markdown_chunks,
    "semantic": semantic_chunks,
}

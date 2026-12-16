"""Retrieval strategies. Use build_retriever(name, ctx) to get any of them.

All returned objects are LangChain Runnables: retriever.invoke("question") -> list[Document]
"""
from __future__ import annotations

import uuid
from dataclasses import dataclass, field

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough


# --------------------------------------------------------------------------- #
# Vector store helpers
# --------------------------------------------------------------------------- #
def _clean_metadata(docs: list[Document]) -> list[Document]:
    """Chroma only accepts str/int/float/bool metadata values. Drop None, stringify the rest."""
    cleaned = []
    for d in docs:
        md = {}
        for k, v in d.metadata.items():
            if v is None:
                continue
            md[k] = v if isinstance(v, (str, int, float, bool)) else str(v)
        cleaned.append(Document(page_content=d.page_content, metadata=md))
    return cleaned


def new_chroma(embeddings, name: str = "rag") -> Chroma:
    # Cosine space so relevance scores are in [0, 1] and thresholds are intuitive.
    # Unique suffix avoids collisions between runs in the same process.
    return Chroma(
        collection_name=f"{name}-{uuid.uuid4().hex[:8]}",
        embedding_function=embeddings,
        collection_metadata={"hnsw:space": "cosine"},
    )


def build_vectorstore(chunks: list[Document], embeddings, name: str = "rag") -> Chroma:
    vs = new_chroma(embeddings, name)
    vs.add_documents(_clean_metadata(chunks))
    return vs


@dataclass
class RagContext:
    """Everything a retriever might need."""

    docs: list[Document]  # original (unchunked) documents, needed for parent-child
    chunks: list[Document]
    embeddings: object
    llm: object
    k: int = 4
    vs: Chroma = field(init=False)

    def __post_init__(self):
        self.chunks = _clean_metadata(self.chunks)
        self.docs = _clean_metadata(self.docs)
        self.vs = build_vectorstore(self.chunks, self.embeddings)


# --------------------------------------------------------------------------- #
# Strategies
# --------------------------------------------------------------------------- #
def similarity(ctx: RagContext):
    """Plain nearest-neighbour search. The baseline."""
    return ctx.vs.as_retriever(search_kwargs={"k": ctx.k})


def mmr(ctx: RagContext):
    """Fetch 20 candidates, keep k that balance relevance and diversity."""
    return ctx.vs.as_retriever(
        search_type="mmr",
        search_kwargs={"k": ctx.k, "fetch_k": 20, "lambda_mult": 0.5},
    )


def threshold(ctx: RagContext, score_threshold: float = 0.4):
    """Return only chunks above a relevance score. May return nothing -> 'I don't know'."""
    return ctx.vs.as_retriever(
        search_type="similarity_score_threshold",
        search_kwargs={"score_threshold": score_threshold, "k": ctx.k},
    )


def metadata_filter(ctx: RagContext, filter: dict | None = None):
    """Restrict search by metadata. Defaults to the first document's source."""
    filter = filter or {"source": ctx.chunks[0].metadata["source"]}
    return ctx.vs.as_retriever(search_kwargs={"k": ctx.k, "filter": filter})


def multi_query(ctx: RagContext):
    """LLM rewrites the question into several variants; results are merged."""
    from langchain_classic.retrievers.multi_query import MultiQueryRetriever

    return MultiQueryRetriever.from_llm(retriever=similarity(ctx), llm=ctx.llm)


def hyde(ctx: RagContext):
    """HyDE: embed a hypothetical answer instead of the raw question."""
    hyde_prompt = ChatPromptTemplate.from_template(
        "Write a short passage (3-4 sentences) that would answer this question "
        "as it might appear in a company handbook:\n{question}"
    )
    return (
        {"question": RunnablePassthrough()}
        | hyde_prompt
        | ctx.llm
        | StrOutputParser()
        | similarity(ctx)
    )


def bm25(ctx: RagContext):
    """Keyword (lexical) search. Great for IDs, codes and exact terms."""
    from langchain_community.retrievers import BM25Retriever

    r = BM25Retriever.from_documents(ctx.chunks)
    r.k = ctx.k
    return r


def hybrid(ctx: RagContext, k: int | None = None):
    """BM25 + dense vectors merged with Reciprocal Rank Fusion."""
    from langchain_classic.retrievers import EnsembleRetriever

    k = k or ctx.k
    sparse = bm25(ctx)
    sparse.k = k
    dense = ctx.vs.as_retriever(search_kwargs={"k": k})
    return EnsembleRetriever(retrievers=[sparse, dense], weights=[0.4, 0.6])


def compression_embeddings(ctx: RagContext, similarity_threshold: float = 0.5):
    """Over-fetch, then drop chunks whose embedding similarity to the query is low. No LLM."""
    from langchain_classic.retrievers import ContextualCompressionRetriever
    from langchain_classic.retrievers.document_compressors import EmbeddingsFilter

    return ContextualCompressionRetriever(
        base_compressor=EmbeddingsFilter(
            embeddings=ctx.embeddings, similarity_threshold=similarity_threshold
        ),
        base_retriever=ctx.vs.as_retriever(search_kwargs={"k": ctx.k * 2}),
    )


def compression_llm(ctx: RagContext):
    """LLM extracts only the relevant sentences from each chunk (1 LLM call per chunk)."""
    from langchain_classic.retrievers import ContextualCompressionRetriever
    from langchain_classic.retrievers.document_compressors import LLMChainExtractor

    return ContextualCompressionRetriever(
        base_compressor=LLMChainExtractor.from_llm(ctx.llm),
        base_retriever=ctx.vs.as_retriever(search_kwargs={"k": ctx.k}),
    )


def hybrid_rerank(ctx: RagContext, model_name: str = "BAAI/bge-reranker-base"):
    """Hybrid retrieval of ~10 candidates, then a local cross-encoder keeps the best k."""
    try:
        from langchain_classic.retrievers import ContextualCompressionRetriever
        from langchain_classic.retrievers.document_compressors import CrossEncoderReranker
        from langchain_community.cross_encoders import HuggingFaceCrossEncoder

        model = HuggingFaceCrossEncoder(model_name=model_name)
    except ImportError as e:
        raise SystemExit(
            "Reranking needs sentence-transformers: pip install sentence-transformers"
        ) from e
    return ContextualCompressionRetriever(
        base_compressor=CrossEncoderReranker(model=model, top_n=ctx.k),
        base_retriever=hybrid(ctx, k=10),
    )


def parent_document(ctx: RagContext):
    """Search small child chunks, return the larger parent chunks they came from.

    Note: this builds its own child index from ctx.docs and ignores ctx.chunks.
    """
    from langchain_classic.retrievers import ParentDocumentRetriever
    from langchain_core.stores import InMemoryStore
    from langchain_text_splitters import RecursiveCharacterTextSplitter

    retriever = ParentDocumentRetriever(
        vectorstore=new_chroma(ctx.embeddings, "children"),
        docstore=InMemoryStore(),  # use a persistent store (Redis, etc.) in production
        child_splitter=RecursiveCharacterTextSplitter(chunk_size=200, chunk_overlap=30),
        parent_splitter=RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100),
        search_kwargs={"k": ctx.k},
    )
    retriever.add_documents(ctx.docs)
    return retriever


RETRIEVERS = {
    "similarity": similarity,
    "mmr": mmr,
    "threshold": threshold,
    "metadata_filter": metadata_filter,
    "multi_query": multi_query,
    "hyde": hyde,
    "bm25": bm25,
    "hybrid": hybrid,
    "compression_embeddings": compression_embeddings,
    "compression_llm": compression_llm,
    "hybrid_rerank": hybrid_rerank,
    "parent_document": parent_document,
}


def build_retriever(name: str, ctx: RagContext):
    if name not in RETRIEVERS:
        raise SystemExit(f"Unknown retriever '{name}'. Options: {', '.join(RETRIEVERS)}")
    return RETRIEVERS[name](ctx)

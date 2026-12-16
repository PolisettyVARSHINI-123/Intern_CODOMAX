"""Retrieval hit-rate benchmark: which chunker + retriever finds the right chunk?

A "hit" means the expected text appears in at least one retrieved chunk. This evaluates
RETRIEVAL only (the most common failure point). Edit GOLDEN to match your own documents.

Usage:
    python compare_all.py
    python compare_all.py --chunkers recursive markdown --retrievers similarity hybrid mmr
    python compare_all.py --retrievers all          # includes LLM-heavy / reranker options
"""
import argparse

from src.chunking import CHUNKERS
from src.config import get_embeddings, get_llm
from src.loaders import load_documents
from src.retrievers import RETRIEVERS, RagContext, build_retriever

# (question, text that must appear in the retrieved chunks)
GOLDEN = [
    ("How many days of annual leave do full-time employees get?", "25 days"),
    ("How many days can I carry over and when do they expire?", "31 March"),
    ("What is the hotel cap in high-cost cities?", "250 USD"),
    ("Which form do I use to report a security incident?", "SEC-INC-7"),
    ("How much is the home-office stipend?", "500 USD"),
    ("How long is parental leave for secondary caregivers?", "6 weeks"),
    ("What is policy POL-114?", "POL-114"),
    ("Are alcohol expenses reimbursable?", "Alcohol is not reimbursable"),
]

DEFAULT_RETRIEVERS = ["similarity", "mmr", "bm25", "hybrid", "multi_query", "parent_document"]
SLOW = {"compression_llm", "hybrid_rerank", "hyde"}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--data-dir", default="data")
    p.add_argument("--chunkers", nargs="+", default=["recursive", "markdown", "token"],
                   choices=list(CHUNKERS))
    p.add_argument("--retrievers", nargs="+", default=DEFAULT_RETRIEVERS,
                   help="names, or 'all'")
    p.add_argument("-k", type=int, default=4)
    args = p.parse_args()
    retriever_names = list(RETRIEVERS) if args.retrievers == ["all"] else args.retrievers

    llm, embeddings = get_llm(), get_embeddings()
    docs = load_documents(args.data_dir)

    rows = []
    for cname in args.chunkers:
        chunker = CHUNKERS[cname]
        chunks = chunker(docs, embeddings=embeddings) if cname == "semantic" else chunker(docs)
        ctx = RagContext(docs=docs, chunks=chunks, embeddings=embeddings, llm=llm, k=args.k)
        for rname in retriever_names:
            try:
                retriever = build_retriever(rname, ctx)
                hits = 0
                for question, expected in GOLDEN:
                    got = retriever.invoke(question)
                    if any(expected.lower() in d.page_content.lower() for d in got):
                        hits += 1
                rows.append((cname, len(chunks), rname, f"{hits}/{len(GOLDEN)}"))
            except SystemExit as e:  # e.g. reranker deps missing
                rows.append((cname, len(chunks), rname, f"skipped ({e})"))
            except Exception as e:
                rows.append((cname, len(chunks), rname, f"error: {type(e).__name__}"))
            print(f"done: {cname} + {rname} -> {rows[-1][3]}")

    print("\n" + "=" * 62)
    print(f"{'chunker':<11}{'chunks':<8}{'retriever':<24}{'hits'}")
    print("-" * 62)
    for r in rows:
        print(f"{r[0]:<11}{r[1]:<8}{r[2]:<24}{r[3]}")


if __name__ == "__main__":
    main()

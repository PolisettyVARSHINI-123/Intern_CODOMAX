"""Ask a question with any chunker + retriever combination.

Usage:
    python rag_cli.py -q "How many leave days can I carry over?"
    python rag_cli.py --chunker markdown --retriever hybrid -q "What is POL-114?"
    python rag_cli.py --chunker recursive --retriever multi_query --show-context -q "..."

Chunkers:   fixed | recursive | token | markdown | semantic
Retrievers: similarity | mmr | threshold | metadata_filter | multi_query | hyde | bm25 |
            hybrid | compression_embeddings | compression_llm | hybrid_rerank | parent_document
"""
import argparse

from src.chunking import CHUNKERS
from src.common import make_chain
from src.config import get_embeddings, get_llm
from src.loaders import load_documents
from src.retrievers import RETRIEVERS, RagContext, build_retriever


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    p.add_argument("-q", "--question", default="How many leave days can I carry over and when do they expire?")
    p.add_argument("--chunker", default="recursive", choices=list(CHUNKERS))
    p.add_argument("--retriever", default="similarity", choices=list(RETRIEVERS))
    p.add_argument("--data-dir", default="data")
    p.add_argument("-k", type=int, default=4)
    p.add_argument("--show-context", action="store_true", help="print retrieved chunks")
    args = p.parse_args()

    llm, embeddings = get_llm(), get_embeddings()
    docs = load_documents(args.data_dir)
    chunker = CHUNKERS[args.chunker]
    chunks = chunker(docs, embeddings=embeddings) if args.chunker == "semantic" else chunker(docs)
    print(f"[{args.chunker}] {len(chunks)} chunks | retriever=[{args.retriever}]")

    ctx = RagContext(docs=docs, chunks=chunks, embeddings=embeddings, llm=llm, k=args.k)
    retriever = build_retriever(args.retriever, ctx)

    if args.show_context:
        print("\n--- Retrieved chunks ---")
        for i, d in enumerate(retriever.invoke(args.question), 1):
            print(f"[{i}] {d.metadata.get('h2') or d.metadata.get('page', '')}: "
                  f"{d.page_content[:200].replace(chr(10), ' ')}...")

    print("\n--- Answer ---")
    print(make_chain(retriever, llm).invoke(args.question))


if __name__ == "__main__":
    main()

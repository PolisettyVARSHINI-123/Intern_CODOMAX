"""Compare chunking strategies side by side. No API key needed (except --strategies semantic).

Usage:
    python demo_chunking.py
    python demo_chunking.py --strategies recursive markdown token --show 2
    python demo_chunking.py --strategies semantic        # needs GOOGLE_API_KEY
"""
import argparse
import statistics

from src.chunking import CHUNKERS
from src.loaders import load_documents


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--data-dir", default="data")
    p.add_argument("--strategies", nargs="+", default=["fixed", "recursive", "token", "markdown"],
                   choices=list(CHUNKERS))
    p.add_argument("--show", type=int, default=1, help="how many sample chunks to print")
    args = p.parse_args()

    docs = load_documents(args.data_dir)
    print(f"Loaded {len(docs)} document(s)\n")

    for name in args.strategies:
        chunks = CHUNKERS[name](docs)
        sizes = [len(c.page_content) for c in chunks]
        print("=" * 70)
        print(f"{name.upper():10} chunks={len(chunks):3}  chars: "
              f"min={min(sizes)} avg={int(statistics.mean(sizes))} max={max(sizes)}")
        for c in chunks[: args.show]:
            print("-" * 70)
            print("metadata:", {k: v for k, v in c.metadata.items() if k != "source"})
            print(c.page_content[:300])
        print()


if __name__ == "__main__":
    main()

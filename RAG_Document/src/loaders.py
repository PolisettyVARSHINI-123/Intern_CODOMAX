"""Load .md / .txt / .pdf files from a directory into LangChain Documents."""
from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_core.documents import Document


def load_documents(data_dir: str = "data") -> list[Document]:
    docs: list[Document] = []
    for path in sorted(Path(data_dir).rglob("*")):
        if path.suffix.lower() in {".md", ".txt"}:
            docs.extend(TextLoader(str(path), encoding="utf-8").load())
        elif path.suffix.lower() == ".pdf":
            docs.extend(PyPDFLoader(str(path)).load())  # one Document per page
    if not docs:
        raise SystemExit(f"No .md/.txt/.pdf files found in '{data_dir}'.")
    return docs

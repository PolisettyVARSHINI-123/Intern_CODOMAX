"""Model configuration: one place to swap the LLM or the embedding model."""
import os

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings

load_dotenv()

LLM_MODEL = os.getenv("LLM_MODEL", "gemini-3.5-flash-lite")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "models/gemini-embedding-001")


def _check_key() -> None:
    if not os.getenv("GOOGLE_API_KEY"):
        raise SystemExit(
            "GOOGLE_API_KEY is not set. Copy .env.example to .env and add your key "
            "(https://aistudio.google.com/apikey)."
        )


def get_llm() -> ChatGoogleGenerativeAI:
    # NOTE: Do NOT pass temperature / top_p / top_k. Google deprecated these
    # sampling parameters for Gemini 3.5 Flash-Lite and newer models.
    # If you get a parameter error, upgrade: pip install -U langchain-google-genai
    _check_key()
    return ChatGoogleGenerativeAI(model=LLM_MODEL)


def get_embeddings() -> GoogleGenerativeAIEmbeddings:
    # Embeddings are a separate model from the LLM. Check Google's docs for
    # newer embedding models and set EMBEDDING_MODEL in .env to switch.
    _check_key()
    return GoogleGenerativeAIEmbeddings(model=EMBEDDING_MODEL)

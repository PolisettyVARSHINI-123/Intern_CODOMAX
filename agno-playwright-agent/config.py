"""Settings loaded from the environment / .env file."""
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

MODEL_ID = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
OUTPUT_DIR = Path(os.getenv("OUTPUT_DIR", "output"))

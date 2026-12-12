import os
from datetime import timedelta, timezone
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

RAIZ = Path(__file__).resolve().parent.parent
DATA_DIR = RAIZ / "data"
CHROMA_DIR = Path(os.getenv("CHROMA_DIR", "chroma_db"))
CHAT_MODEL = os.getenv("CHAT_MODEL", "google_genai:gemini-3.5-flash-lite")
EMBED_MODEL = os.getenv("EMBED_MODEL", "models/gemini-embedding-001")
API_URL = os.getenv("API_URL", "https://clinica-api-theta.vercel.app")
FUSO = timezone(timedelta(hours=-3))
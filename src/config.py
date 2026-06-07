import os
from dotenv import load_dotenv

load_dotenv()

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2")
MAX_EMAILS = int(os.getenv("MAX_EMAILS", "5"))
DRY_RUN = os.getenv("DRY_RUN", "true").lower() == "true"
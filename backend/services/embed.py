from openai import OpenAI
import sys
from pathlib import Path

# Ensure repo root is on sys.path so `backend.config` resolves whether run from root or backend/
THIS_FILE = Path(__file__).resolve()
BACKEND_DIR = THIS_FILE.parents[1]
REPO_ROOT = BACKEND_DIR.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from backend.config import OPENAI_API_KEY

client = OpenAI(api_key=OPENAI_API_KEY)

def embed(texts: list[str]) -> list[list[float]]:
    out = client.embeddings.create(model="text-embedding-3-small", input=texts)
    return [d.embedding for d in out.data]



#!/usr/bin/env python3
from pathlib import Path
import sys

# Ensure repo root is on sys.path so `backend.config` resolves whether run from root or backend/
THIS_FILE = Path(__file__).resolve()
BACKEND_DIR = THIS_FILE.parents[1]
REPO_ROOT = BACKEND_DIR.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from backend.services.chatbot import search_lancedb, query_postgres, get_company_suggestions, get_metric_suggestions

def smoke_tests():
    try:
        _ = get_company_suggestions()
        _ = get_metric_suggestions()
        print("✅ Suggestions endpoints callable")
    except Exception as e:
        print("⚠️ Suggestion calls failed:", e)

if __name__ == "__main__":
    smoke_tests()



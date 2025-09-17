#!/usr/bin/env python3
import os
import sys
from pathlib import Path

# Ensure repo root is on sys.path so `backend.config` resolves whether run from root or backend/
THIS_FILE = Path(__file__).resolve()
BACKEND_DIR = THIS_FILE.parents[1]
REPO_ROOT = BACKEND_DIR.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from backend.services.chatbot import query_postgres_with_tools

def test_tool_calling():
    queries = [
        "What is the market cap for Reliance Industries?",
        "Show me the revenue for all companies",
        "Which companies have the highest EPS?",
        "Get the PE ratio for Tata Motors",
        "What are the top 5 companies by market cap?",
    ]
    for q in queries:
        res = query_postgres_with_tools(q)
        assert isinstance(res, (list, dict))

if __name__ == "__main__":
    if not os.getenv("OPENAI_API_KEY"):
        print("❌ OPENAI_API_KEY not set"); sys.exit(1)
    test_tool_calling()



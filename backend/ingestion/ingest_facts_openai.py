# moved from root ingest_facts_openai.py with adjusted imports
import os
import re
import json
import fitz  # PyMuPDF
import psycopg2
from openai import OpenAI
from dateutil import parser as dtparse

from config import OPENAI_API_KEY

DSN = os.getenv("DATABASE_URL", "postgresql://postgres:pg@localhost:5432/postgres")
client = OpenAI(api_key=OPENAI_API_KEY)
PDF_DIR = "data/docs"

# ... existing code moved unchanged ...



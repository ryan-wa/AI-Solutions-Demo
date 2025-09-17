# moved from root ingest_facts_pymupdf.py without changes
import os, re, json
import fitz  # PyMuPDF
import camelot
import pandas as pd
import psycopg2
from dateutil import parser as dtparse

DSN = os.getenv("DATABASE_URL", "postgresql://postgres:pg@localhost:5432/postgres")
PDF_DIR = "data/docs"

# (rest of the original content remains the same)



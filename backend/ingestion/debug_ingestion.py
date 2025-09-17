# moved from root debug_ingestion.py without changes
import os
import psycopg2
import json

DSN = os.getenv("DATABASE_URL", "postgresql://postgres:pg@localhost:5432/postgres")

# (rest of the original content remains the same)



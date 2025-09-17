import os

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:pg@localhost:5432/postgres")
LANCEDB_PATH = "data/index/lancedb"

# OpenAI Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

# App settings
MAX_LANCEDB_RESULTS = 6
MAX_POSTGRES_RESULTS = 10
MAX_CONVERSATION_HISTORY = 20



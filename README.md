# AI Financial Research Assistant

A comprehensive financial research platform that combines structured financial data with qualitative analysis from company documents. The system uses RAG (Retrieval-Augmented Generation) to provide intelligent responses to financial queries by leveraging both PostgreSQL for numeric data and LanceDB for document-based insights.

## 🏗️ System Architecture

This is a full-stack application consisting of:

- **Backend**: FastAPI-based Python service with intelligent query routing
- **Frontend**: Next.js React application with modern chat interface
- **Database Layer**: 
  - PostgreSQL for structured financial metrics and company data
  - LanceDB for vector-based document search and qualitative analysis
- **AI Integration**: OpenAI GPT models for natural language processing and response generation

### Key Features

- **Dual Database Querying**: Automatically routes queries to appropriate data sources
- **Intelligent Analysis**: Uses AI to understand user intent and select relevant metrics
- **Document Search**: Vector-based search through company financial documents
- **Real-time Chat**: Modern web interface for interactive financial research
- **Comprehensive Financial Data**: Supports 200+ financial metrics and ratios

## 🛠️ Dependencies

### System Requirements

- **Python 3.8+** for backend services
- **Node.js 18+** for frontend development
- **PostgreSQL** database server
- **Docker** (recommended for easy database setup)

### Database Setup

#### PostgreSQL Database
The system requires a PostgreSQL database named `pg` with the following configuration:

```bash
# Using Docker (recommended)
docker run --name postgres-pg -e POSTGRES_PASSWORD=pg -e POSTGRES_DB=postgres -p 5432:5432 -d postgres:15

# Or using local PostgreSQL installation
createdb postgres
```

#### LanceDB Vector Database
LanceDB is used for vector-based document search. The database files are stored locally in `data/index/lancedb/` and will be created automatically when you run the ingestion scripts.

### Environment Variables

Create a `.env` file in the project root with the following variables:

```env
# OpenAI Configuration
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4o-mini

# Database Configuration
DATABASE_URL=postgresql://postgres:pg@localhost:5432/postgres

# Optional: Override default settings
MAX_LANCEDB_RESULTS=6
MAX_POSTGRES_RESULTS=10
MAX_CONVERSATION_HISTORY=20
```

## 🚀 Getting Started

### 1. Clone and Setup

```bash
git clone <your-repo-url>
cd AI-Solutions-Demo
```

### 2. Backend Setup

```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env  # Edit with your actual values
```

### 3. Frontend Setup

```bash
# Navigate to frontend directory (from project root)
cd frontend

# Install dependencies
npm install
# or
pnpm install
```

### 4. Database Setup

#### Start PostgreSQL
```bash
# Using Docker
docker run --name postgres-pg -e POSTGRES_PASSWORD=pg -e POSTGRES_DB=postgres -p 5432:5432 -d postgres:15

# Verify connection
psql -h localhost -U postgres -d postgres
```

#### Ingest Financial Data
```bash
# From the backend directory
cd backend

# Run data ingestion scripts
python ingestion/ingest_facts_openai.py  # For structured data
python ingestion/ingest_facts_pymupdf.py  # For document parsing
python ingestion/index_chunks.py  # For vector indexing
```

### 5. Start the Application

#### Start Backend Server
```bash
# From backend directory
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The backend API will be available at `http://localhost:8000`

#### Start Frontend Development Server
```bash
# From frontend directory
cd frontend
npm run dev
# or
pnpm dev
```

The frontend will be available at `http://localhost:3000`

## 📊 Data Structure

### PostgreSQL Schema
The system uses a `facts` table with 200+ financial metrics including:
- Market data (market cap, enterprise value, share prices)
- Financial ratios (PE, PB, ROE, ROCE)
- Income statement data (revenue, EBITDA, PAT, EPS)
- Balance sheet data (assets, liabilities, equity)
- Growth metrics (YoY, QoQ growth rates)
- Shareholding patterns

### LanceDB Vector Store
Document chunks are stored with embeddings for semantic search, including:
- Company financial reports
- Management commentary
- Qualitative analysis sections
- Page references for source attribution

## 🔧 API Endpoints

- `GET /api/health` - Health check endpoint
- `POST /api/chat` - Main chat endpoint for financial queries

### Chat Request Format
```json
{
  "message": "What is the market cap of ABB India Limited?",
  "conversation_id": "optional-conversation-id"
}
```

## 🧪 Testing

```bash
# Backend tests
cd backend
python -m pytest tests/

# Frontend tests
cd frontend
npm test
```

## 📁 Project Structure

```
AI-Solutions-Demo/
├── backend/
│   ├── main.py                 # FastAPI application entry point
│   ├── config.py              # Configuration settings
│   ├── requirements.txt       # Python dependencies
│   ├── routers/              # API route handlers
│   ├── services/             # Business logic and AI services
│   ├── schemas/              # Pydantic data models
│   ├── ingestion/            # Data ingestion scripts
│   └── tests/                # Backend test suite
├── frontend/
│   ├── app/                  # Next.js app directory
│   ├── package.json          # Node.js dependencies
│   └── public/               # Static assets
├── data/
│   ├── docs/                 # Source financial documents
│   └── index/                # LanceDB vector database
└── README.md
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Troubleshooting

### Common Issues

1. **Database Connection Errors**
   - Ensure PostgreSQL is running on port 5432
   - Check DATABASE_URL in your environment variables
   - Verify database credentials

2. **OpenAI API Errors**
   - Ensure OPENAI_API_KEY is set correctly
   - Check API key permissions and billing

3. **LanceDB Issues**
   - Ensure the `data/index/lancedb` directory exists
   - Run the ingestion scripts to populate the vector database

4. **Frontend Connection Issues**
   - Verify the backend is running on port 8000
   - Check NEXT_PUBLIC_API_BASE_URL environment variable

For additional support, please open an issue in the repository.

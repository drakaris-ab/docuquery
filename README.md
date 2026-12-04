# DocuQuery

**Hybrid RAG question-answering system** — FastAPI + Qdrant + PostgreSQL backend with **hybrid retrieval** (BM25 + dense embeddings fused via RRF) and a **cross-encoder reranker** over semantically chunked PDFs, with streaming, citation-grounded answers.

## 🎯 Results (RAGAS on 200-question set)

| Metric | Naive Dense | Hybrid + Reranker |
|--------|-------------|-------------------|
| **Recall@5** | 0.61 | **0.84** |
| **Faithfulness** | — | **0.91** |
| **Latency (p95)** | — | **1.3 s** |

## 🏗 Architecture

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   Ingestion │────▶│  Retrieval  │────▶│  Reranker   │
│  (PDF→Chunks)│    │ (BM25+Dense)│    │ (Cross-Enc) │
└─────────────┘     └─────────────┘     └─────────────┘
                           │                    │
                           ▼                    ▼
                    ┌─────────────┐     ┌─────────────┐
                    │   Qdrant    │     │  Answer Gen │
                    │  (Vector DB)│     │ (Streaming) │
                    └─────────────┘     └─────────────┘
                           │
                           ▼
                    ┌─────────────┐
                    │ PostgreSQL  │
                    │  (Metadata) │
                    └─────────────┘
```

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Docker & Docker Compose
- Qdrant (via Docker)
- PostgreSQL (via Docker)

### Installation

```bash
# Clone the repo
git clone https://github.com/drakaris-ab/docuquery.git
cd docuquery

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Start services
docker compose up -d

# Run migrations
alembic upgrade head

# Start the API
uvicorn app.main:app --reload
```

### Environment Variables

Copy `.env.example` to `.env` and configure:

```env
# Database
DATABASE_URL=postgresql+asyncpg://user:pass@localhost:5432/docuquery

# Qdrant
QDRANT_URL=http://localhost:6333
QDRANT_API_KEY=

# Embeddings
EMBEDDING_MODEL=BAAI/bge-large-en-v1.5
EMBEDDING_DIM=1024

# Reranker
RERANKER_MODEL=cross-encoder/ms-marco-MiniLM-L-6-v2

# LLM
LLM_MODEL=gpt-4o-mini
OPENAI_API_KEY=

# App
API_HOST=0.0.0.0
API_PORT=8000
LOG_LEVEL=INFO
```

## 📁 Project Structure

```
docuquery/
├── app/
│   ├── api/              # FastAPI routes
│   │   ├── routes/
│   │   │   ├── ingest.py
│   │   │   ├── query.py
│   │   │   └── health.py
│   │   └── deps.py
│   ├── core/             # Core configuration
│   │   ├── config.py
│   │   ├── database.py
│   │   └── security.py
│   ├── models/           # Pydantic & SQLAlchemy models
│   │   ├── schemas.py
│   │   └── orm.py
│   ├── services/         # Business logic
│   │   ├── embedding.py
│   │   ├── llm.py
│   │   └── chunking.py
│   ├── retrieval/        # Hybrid retrieval pipeline
│   │   ├── bm25.py
│   │   ├── dense.py
│   │   ├── fusion.py
│   │   └── reranker.py
│   ├── ingestion/        # Document processing
│   │   ├── parser.py
│   │   ├── chunker.py
│   │   └── indexer.py
│   ├── eval/             # RAGAS evaluation
│   │   └── ragas_eval.py
│   └── main.py           # FastAPI app entry
├── tests/                # Unit & integration tests
├── config/               # Configuration files
├── scripts/              # Utility scripts
├── docs/                 # Documentation
├── docker-compose.yml
├── requirements.txt
├── pyproject.toml
├── .env.example
└── README.md
```

## 🔍 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/v1/ingest` | Upload and index PDF documents |
| `POST` | `/api/v1/query` | Query with streaming, cited answers |
| `GET` | `/api/v1/health` | Health check |
| `GET` | `/api/v1/stats` | Collection statistics |

### Example Query Request

```bash
curl -X POST "http://localhost:8000/api/v1/query" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What is the main finding of the paper?",
    "top_k": 5,
    "rerank_top_k": 3,
    "stream": true
  }'
```

### Example Response (Streaming)

```json
{
  "answer": "The paper finds that hybrid retrieval...",
  "citations": [
    {"doc_id": "abc123", "chunk_id": 0, "text": "Hybrid retrieval combines...", "score": 0.92},
    {"doc_id": "def456", "chunk_id": 2, "text": "RRF fusion improves...", "score": 0.87}
  ],
  "latency_ms": 1247
}
```

## 🧪 Evaluation

Run RAGAS evaluation on the 200-question benchmark:

```bash
python -m app.eval.ragas_eval --dataset data/eval_set.json --output results/
```

## 🐳 Docker Deployment

```bash
# Production build
docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build

# Scale workers
docker compose up -d --scale worker=3
```

## 📊 Monitoring

- **Prometheus metrics**: `/metrics`
- **Health checks**: `/api/v1/health`
- **Structured logging**: JSON format via `structlog`

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Run tests: `pytest tests/ -v`
4. Submit a PR

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

## 🙏 Acknowledgments

- [Qdrant](https://qdrant.tech/) for vector search
- [RAGAS](https://github.com/explodinggradients/ragas) for evaluation
- [BGE Embeddings](https://huggingface.co/BAAI/bge-large-en-v1.5)
- [Cross-Encoder](https://huggingface.co/cross-encoder/ms-marco-MiniLM-L-6-v2)

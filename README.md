# 🤖 RAG Chat Pro

A production-ready, modular Retrieval-Augmented Generation (RAG) system designed for secure, scalable, and privacy-focused document intelligence.

This application enables users to upload private documents (PDF/TXT) and interact with them using a local Large Language Model (LLM), combining semantic search with contextual generation.

Built with strong emphasis on **Clean Architecture**, **Security**, **Scalability**, and **Resilience**.

---

## ✨ Core Features

### 🔐 Secure Authentication Layer
- JWT-based authentication
- Password hashing with bcrypt
- Unified authentication errors (prevents user enumeration attacks)
- Strict environment-based configuration

### 📄 Intelligent Document Processing Pipeline
- Secure file uploads (PDF/TXT)
- Asynchronous background processing
- Sliding-window chunking with configurable size and overlap
- Automatic embedding generation
- Document status tracking (`processing`, `completed`, `failed`)

### 🧠 Semantic Search + Retrieval-Augmented Generation
- Cosine similarity search via `pgvector`
- Configurable top-k retrieval
- Context injection into local LLM
- Grounded, context-aware answers with reduced hallucination risk

### 🛡️ Production-Grade Security
- UUID-based file naming (Path Traversal protection)
- Fail-fast extraction pipeline
- Automatic database rollback on failures
- Per-user document isolation

### ⚙️ Fully Asynchronous Backend
- SQLAlchemy 2.0 Async
- Async I/O operations
- Scalable request handling under load

### 🎨 Modern Frontend Experience
- Dark-themed Streamlit interface
- Status indicators
- Expandable source citations
- Chat-style interaction with avatars

---

## 🛠️ Tech Stack

### Backend
- **FastAPI** – High-performance async web framework  
- **SQLAlchemy 2.0 (Async)** – Modern ORM  
- **Alembic** – Database migrations  
- **PostgreSQL + pgvector** – Relational + vector database  
- **Sentence-Transformers (`all-MiniLM-L6-v2`)** – Local embedding generation  
- **Ollama** – Local LLM inference engine  

### Frontend
- **Streamlit** – Rapid interactive UI framework  

### Infrastructure
- Docker  
- Docker Compose  

---

## ⚖️ Design Trade-offs

This project prioritizes architectural clarity and privacy over raw cloud-scale performance.

- **Local LLM (Ollama)** → Ensures privacy and no external API costs, but slower than hosted LLM APIs.
- **Lightweight embeddings (`MiniLM`)** → Efficient for local use, but lower semantic precision compared to larger embedding models.
- **Async SQLAlchemy** → Improves scalability but increases implementation complexity.
- **Sliding window chunking** → Better context coverage at the cost of increased storage.

These decisions reflect real-world engineering trade-offs rather than tutorial-level implementation.

---

## 🚀 Getting Started

### Prerequisites

1. **Docker Desktop** installed and running  
2. **Ollama** installed locally  

Download Ollama:  
https://ollama.com/

Pull a model:

```bash
ollama pull gemma3:1b
```

---

## 1️⃣ Environment Setup

Create a `.env` file in the project root:

```env
PROJECT_NAME="RAG Chat Pro"
SECRET_KEY="your_super_secret_random_jwt_key"

DATABASE_URL="postgresql+asyncpg://admin:adminpassword@db:5432/rag_db"

OLLAMA_API_URL="http://host.docker.internal:11434/api/generate"

UPLOAD_DIR="uploads"
```

---

## 2️⃣ Build and Run

```bash
docker-compose up --build -d
```

---

## 3️⃣ Run Database Migrations

```bash
docker exec -it rag_api alembic upgrade head
```

This initializes:
- Application tables
- `pgvector` extension
- Database indexes

---

## 🎮 Usage

### Frontend
http://localhost:8501

- Create account
- Upload document
- Chat with your files

### Backend API Docs
http://localhost:8000/docs

Interactive Swagger interface for testing endpoints.

---

## 🏗️ Architecture Overview

The system follows a layered architecture:

```
API Layer (Routers)
        ↓
Service Layer (Business Logic)
        ↓
Repository Layer (Database Access)
        ↓
PostgreSQL + pgvector
```

### Key Patterns Used

- Dependency Injection via FastAPI `Depends()`
- Domain-specific exceptions (e.g., `UserAlreadyExistsError`)
- Background task processing
- Fail-fast error handling
- Transaction rollbacks on extraction failures

---

## 📊 Performance Characteristics

- Lightweight embedding generation (CPU-friendly)
- Indexed cosine similarity search via `pgvector`
- Fully async database operations
- Designed for horizontal scalability with container orchestration

---

## 🔮 Future Improvements

- Streaming token responses
- Hybrid search (BM25 + Vector)
- Reranking models
- Redis caching layer
- Multi-model LLM support
- Chunk metadata filtering

---

## 🎯 Why This Project Matters

This is not a tutorial implementation.

It demonstrates:

- Real-world backend architecture
- Secure multi-user design
- Async database handling
- Vector database integration
- Local AI inference pipeline
- Failure-safe processing
- Production-oriented engineering mindset

---

## 👨‍💻 Author

Developed by **Guilherme Dias Fusari**

Backend & AI Systems Engineer focused on scalable ML-driven applications.

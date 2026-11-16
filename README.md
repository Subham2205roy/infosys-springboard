# Infosys Springboard FastAPI Backend

A production-ready FastAPI project integrated with PostgreSQL and SQLAlchemy ORM, featuring Pydantic settings validation, automated database table creation, health diagnostic probes, and interactive Swagger / ReDoc OpenAPI documentation.

---

## 🚀 Features

- **FastAPI Framework**: High performance, type-annotated REST API endpoints.
- **PostgreSQL & SQLAlchemy 2.0 ORM**: Robust relational persistence with connection pooling (`pool_pre_ping=True`) and dependency-injected session management (`get_db`).
- **Environment Management**: Configuration loaded via `pydantic-settings` from `.env` with fallback support and `.env.example`.
- **Interactive Documentation**:
  - **Swagger UI**: [`http://127.0.0.1:8000/docs`](http://127.0.0.1:8000/docs)
  - **ReDoc**: [`http://127.0.0.1:8000/redoc`](http://127.0.0.1:8000/redoc)
  - **OpenAPI JSON Schema**: [`http://127.0.0.1:8000/openapi.json`](http://127.0.0.1:8000/openapi.json)
- **Health & Diagnostics**: Real-time PostgreSQL connectivity check with response latency tracking.
- **Automated Test Suite**: Pytest test suite covering endpoints, database connectivity, and OpenAPI documentation.

---

## 📁 Project Structure

```text
infosys_springboard/
│
├── app/
│   ├── __init__.py               # Package marker
│   ├── main.py                   # FastAPI app, lifespan, CORS, & OpenAPI metadata
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py             # Pydantic Settings loaded from .env
│   │   └── database.py           # SQLAlchemy engine, sessionmaker & connection checks
│   ├── models/
│   │   ├── __init__.py           # Model exports
│   │   ├── base.py               # SQLAlchemy 2.0 DeclarativeBase & TimestampMixin
│   │   └── item.py               # Sample Item ORM model
│   ├── schemas/
│   │   ├── __init__.py           # Schema exports
│   │   ├── health.py             # Health check & DB diagnostic schemas
│   │   └── item.py               # Item validation and serialization schemas
│   └── api/
│       ├── __init__.py
│       └── v1/
│           ├── __init__.py
│           ├── router.py         # Consolidated API v1 router
│           └── endpoints/
│               ├── __init__.py
│               ├── health.py     # Health & DB diagnostic endpoints
│               └── items.py      # Item CRUD endpoints
│
├── tests/
│   ├── __init__.py
│   ├── conftest.py               # Pytest fixtures and test client setup
│   ├── test_database.py          # SQLAlchemy ORM and CRUD tests
│   ├── test_docs.py              # Swagger UI, ReDoc, and OpenAPI tests
│   └── test_health.py            # Health check & root endpoint tests
│
├── .env                          # Local environment variables
├── .env.example                  # Environment template for version control
├── .gitignore                    # Git ignore rules for Python & environments
├── requirements.txt              # Pinned Python package dependencies
├── run.py                        # Application entrypoint runner
└── README.md                     # Project documentation
```

---

## 🛠️ Prerequisites

- **Python**: 3.10+ (tested on Python 3.13)
- **PostgreSQL**: 14+ (tested on PostgreSQL 17.5)
- **Pip** package manager

---

## ⚙️ Installation & Setup

### 1. Clone or Open the Workspace
```bash
cd c:\Users\HP\OneDrive\Desktop\infosys_springboard
```

### 2. (Optional) Create and Activate a Virtual Environment
```bash
# Windows PowerShell
python -m venv .venv
.venv\Scripts\Activate.ps1

# Linux / macOS
python -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Copy `.env.example` to `.env` (already configured for local development):
```ini
# Project Configuration
PROJECT_NAME="Infosys Springboard FastAPI Backend"
PROJECT_DESCRIPTION="FastAPI Backend Application with PostgreSQL and SQLAlchemy ORM"
VERSION="1.0.0"
ENVIRONMENT="development"
DEBUG=True

# Server Configuration
HOST=127.0.0.1
PORT=8000

# PostgreSQL Database Configuration
DB_DRIVER=postgresql+psycopg2
DB_USER=postgres
DB_PASSWORD=root
DB_HOST=localhost
DB_PORT=5432
DB_NAME=fastapi_db
```

### 5. PostgreSQL Database Creation
Ensure PostgreSQL is running and the database specified in `.env` (`fastapi_db`) exists:
```sql
CREATE DATABASE fastapi_db;
```

---

## 🚀 Running the Application

### Option A: Using the Runner Script
```bash
python run.py
```

### Option B: Using Uvicorn CLI Directly
```bash
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

When the application starts, it connects to PostgreSQL and verifies/creates all database tables:
```
INFO:     Started server process
INFO:     Waiting for application startup.
INFO - Initializing application startup...
INFO - Successfully connected to PostgreSQL database 'fastapi_db'. Version: PostgreSQL 17.5 ...
INFO - Database tables verified/created successfully.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
```

---

## 📖 API Documentation (Swagger / ReDoc)

Once running, access the interactive documentation in your browser:

| Interface | URL | Description |
| :--- | :--- | :--- |
| **Interactive Swagger UI** | [`http://127.0.0.1:8000/docs`](http://127.0.0.1:8000/docs) | Test API requests interactively with schema introspection |
| **ReDoc UI** | [`http://127.0.0.1:8000/redoc`](http://127.0.0.1:8000/redoc) | Clean, readable OpenAPI documentation |
| **OpenAPI Specification** | [`http://127.0.0.1:8000/openapi.json`](http://127.0.0.1:8000/openapi.json) | Raw OpenAPI 3.1 JSON schema |

---

## 🔌 API Endpoints Reference

### General & Health
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/` | Root endpoint with service info and doc links |
| `GET` | `/api/v1/health` | Application status & PostgreSQL connectivity |
| `GET` | `/api/v1/health/db` | Direct PostgreSQL health check (latency & version) |

### Sample ORM Resources (Items)
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/api/v1/items` | Create an Item record in PostgreSQL |
| `GET` | `/api/v1/items` | List Items from PostgreSQL with pagination |
| `GET` | `/api/v1/items/{item_id}` | Retrieve an Item by ID |

---

## 🧪 Running Automated Tests

Run the full automated test suite using `pytest`:
```bash
python -m pytest tests/ -v
```

All 8 tests verify:
- Root API metadata
- Application & PostgreSQL health checks
- Swagger UI (`/docs`), ReDoc (`/redoc`), and OpenAPI JSON (`/openapi.json`)
- SQLAlchemy ORM model creation, queries, and HTTP CRUD integration with PostgreSQL

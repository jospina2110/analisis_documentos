# AGENTS.md

## Inicio rápido

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install uv
uv pip install -e .
Copy-Item .env.example .env
alembic upgrade head
uvicorn app.main:app --reload
```

## Docker

```bash
docker compose up --build
```

## Lint

```bash
ruff check .
```

## Arquitectura

- **Punto de entrada**: `app.main:app` (FastAPI)
- **Prefijo API**: `/api/v1`
- **Router**: `app/api/router.py`
- **DB**: SQLAlchemy + PGVector en PostgreSQL
- **Migraciones**: Alembic en `alembic/versions/`

## Flujo de Auth

1. `POST /api/v1/auth/register` - crear usuario
2. `POST /api/v1/auth/login` - obtener token JWT
3. Añadir header `Authorization: Bearer <token>` para endpoints protegidos

## Pipeline RAG

Upload (`POST /api/v1/documents/upload`) ejecuta:
1. Extraer texto (PDF, DOCX, TXT, MD)
2.Chunking de texto (config: CHUNK_SIZE, CHUNK_OVERLAP)
3.Generar embeddings (EMBEDDING_DIMENSIONS)
4.Indexar en PGVector tabla `document_chunks`

Query (`POST /api/v1/documents/query`):
- Obligatorio: `question`
- Opcionales: `document_id`, `top_k` (1-10, default 4)

## Variables de entorno

Claves en `.env.example`: DATABASE_URL, JWT_SECRET_KEY, EMBEDDING_DIMENSIONS (384), CHUNK_SIZE (900), CHUNK_OVERLAP (150).

## Ollama (LLM local)

Instalar modelos requeridos:
```bash
ollama pull nomic-embed-text
ollama pull llama3.2
```

Iniciar servidor: `ollama serve` (puerto 11434 por defecto)

Configuración en `.env`:
- `OLLAMA_BASE_URL` - URL del servidor Ollama
- `OLLAMA_EMBEDDING_MODEL` - Modelo para embeddings (default: nomic-embed-text)
- `OLLAMA_LLM_MODEL` - Modelo para generación de respuestas (default: llama3.2)
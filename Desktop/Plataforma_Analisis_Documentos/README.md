# Plataforma de análisis de documentos con IA

Backend base para construir un sistema tipo "Chat con PDFs" empresarial usando FastAPI, PostgreSQL y RAG.

## Stack inicial
- FastAPI + Uvicorn
- Pydantic + pydantic-settings
- PostgreSQL + SQLAlchemy
- PGVector (búsqueda semántica)
- Alembic (migraciones)
- Docker + Docker Compose
- Ruff para calidad de código

## Ejecutar en local (sin Docker)
1. Crear entorno virtual:
   - `python -m venv .venv`
2. Activar entorno:
   - PowerShell: `.\.venv\Scripts\Activate.ps1`
3. Instalar dependencias:
   - `pip install uv`
   - `uv pip install -e .`
4. Crear archivo de entorno:
   - `Copy-Item .env.example .env`
5. Ejecutar migraciones:
   - `alembic upgrade head`
6. Levantar API:
   - `uvicorn app.main:app --reload`

## Ejecutar con Docker
- `docker compose up --build`

## Endpoints base
- `GET /health`
- `GET /api/v1/health`
- `POST /api/v1/auth/register`
- `POST /api/v1/auth/login`
- `GET /api/v1/auth/me`
- `POST /api/v1/documents/upload`
- `POST /api/v1/documents/query`

## Autenticación
1. Registrar usuario con `POST /api/v1/auth/register`.
2. Obtener token JWT con `POST /api/v1/auth/login`.
3. Enviar header `Authorization: Bearer <token>` para endpoints protegidos.

## Procesamiento de documentos (RAG)
- Formatos soportados: `.pdf`, `.docx`, `.txt`, `.md`.
- Flujo al subir:
  1. Se crea el documento.
  2. Se extrae texto.
  3. Se hace chunking.
  4. Se generan embeddings.
  5. Se indexa en `document_chunks` (PGVector).
- Query:
  - Campo obligatorio: `question`.
  - Opcionales: `document_id` (filtrar por documento), `top_k` (1-10).


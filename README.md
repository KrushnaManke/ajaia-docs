# Ajaia Docs

A lightweight collaborative rich-text document editor built for the Ajaia full-stack assignment.

## Features

- Email/password demo authentication with signed server sessions
- Document creation, renaming, deletion, rich-text editing, and debounced autosave
- Bold, italic, underline, headings, bullet lists, and numbered lists
- Persistent structured Tiptap JSON content
- TXT and Markdown file import
- Owner/editor sharing, collaborator listing, and access revocation
- Backend authorization for every document operation
- Responsive dashboard and editor

## Technology

- Frontend: React, TypeScript, Vite, Tiptap, React Router, Lucide
- Backend: Python, FastAPI, SQLAlchemy, Pydantic
- Database: SQLite for local development; PostgreSQL/Supabase-compatible models for deployment
- Tests: pytest and FastAPI TestClient

## Prerequisites

- Python 3.9+
- Bun 1.4+ or Node.js 20+

## Local setup

### Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8001
```

> macOS note: use `source .venv/bin/activate`.

### Frontend

```bash
cd frontend
bun install
bun run dev
```

Open `http://localhost:5173`.

## Demo accounts

All accounts use password `password`:

- `krishna@example.com`
- `rahul@example.com`
- `priya@example.com`

## Environment variables

Copy `.env.example` to `.env` and adjust:

- `VITE_API_URL`: frontend API origin
- `DATABASE_URL`: local SQLite or production PostgreSQL URL
- `SESSION_SECRET`: secret used to sign demo sessions
- `ALLOWED_ORIGINS`: comma-separated browser origins

Never commit database credentials or session secrets.

## Supported imports

- `.txt`, maximum 2 MB
- `.md`, maximum 2 MB
- DOCX is not implemented

## Tests

```bash
cd backend
pytest -q
```

## Build

```bash
cd frontend
bun run build
```

## Deployment

Deploy the backend to Render or another Python host with `DATABASE_URL`, `SESSION_SECRET`, and `ALLOWED_ORIGINS` configured. Deploy the frontend to Vercel with `VITE_API_URL` set to the public backend URL. For persistent production storage, use PostgreSQL/Supabase and set `DATABASE_URL` to a server-side pooler connection. Configure CORS to include only the production frontend origin.

## Known limitations

- Demo authentication is not enterprise authentication.
- There is no real-time collaboration or presence.
- DOCX, comments, version history, and PDF/Markdown export are not implemented.

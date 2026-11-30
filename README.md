<div align="center">
  <img src="docs/images/ajaia-banner.svg" alt="Ajaia Docs — write together, keep work moving" width="100%" />

  <h1>Ajaia Docs</h1>
  <p><strong>A small, thoughtful collaborative editor for teams that need to get work done.</strong></p>
  <p>
    <a href="#features">Features</a> ·
    <a href="#screenshots">Screenshots</a> ·
    <a href="#quick-start">Quick start</a> ·
    <a href="ARCHITECTURE.md">Architecture</a> ·
    <a href="CONTRIBUTING.md">Contributing</a>
  </p>

  <img alt="CI" src="https://github.com/KrushnaManke/ajaia-docs/actions/workflows/ci.yml/badge.svg" />
  <img alt="React" src="https://img.shields.io/badge/React-19-149eca?logo=react&logoColor=white" />
  <img alt="FastAPI" src="https://img.shields.io/badge/API-FastAPI-009688?logo=fastapi&logoColor=white" />
  <img alt="Status" src="https://img.shields.io/badge/status-early%20MVP-7655d6" />
</div>

<br />

> **Project status:** Public deployment is live at [https://ajaia-docs-xkab.onrender.com](https://ajaia-docs-xkab.onrender.com). The free Render instance may take up to 50 seconds to wake after inactivity.

## What is Ajaia Docs?

Ajaia Docs is a lightweight document workspace built around a practical team workflow: write a document, import notes, share it with a teammate, and keep edits saved. It focuses on useful collaboration basics rather than trying to recreate a full office suite.

## Features

| Area | Included |
| --- | --- |
| Writing | Rich-text editor with bold, italic, underline, headings, and ordered or bulleted lists |
| Saving | Structured Tiptap JSON, debounced autosave, save status, and retry after errors |
| Organization | Create, rename, search, reopen, and delete documents |
| Import | `.txt` and `.md` files, up to 2 MB; Markdown headings and inline formatting are converted |
| Collaboration | Owner/editor access, collaborator list, share, revoke, and server-side permission checks |
| Persistence | SQLite locally; SQLAlchemy configuration supports PostgreSQL deployments |
| Testing | FastAPI tests cover private access, sharing, upload validation, and session behavior |

## Product preview

<div align="center">
  <img src="docs/images/workspace-preview.svg" alt="Illustration of the Ajaia Docs workspace and document editor" width="100%" />
</div>

## Screenshots

These are captures of the working local application using isolated demo data.

<div align="center">
  <img src="docs/screenshots/login.png" alt="Ajaia Docs demo sign-in screen" width="32%" />
  <img src="docs/screenshots/dashboard.png" alt="Ajaia Docs dashboard" width="32%" />
  <img src="docs/screenshots/editor.png" alt="Ajaia Docs rich-text editor with a saved product brief" width="32%" />
</div>

<div align="center">
  <img src="docs/screenshots/share-dialog.png" alt="Ajaia Docs sharing dialog showing an editor collaborator" width="32%" />
</div>

## Quick start

### Requirements

- Python 3.9+
- Bun 1.4+ (or Node.js 20+ with npm)

### 1. Start the API

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8001
```

The API is at `http://127.0.0.1:8001`; interactive API docs are at `/docs`.

### 2. Start the web app

In another terminal:

```bash
cd frontend
bun install
bun run dev
```

Open `http://localhost:5173`.

The Vite app uses `http://127.0.0.1:8001` by default. To point it elsewhere, set `VITE_API_URL` before starting the dev server.

## Demo sign-in

The backend seeds three demo identities at startup. They all use the demo password `password`:

| Name | Email |
| --- | --- |
| Krishna | `krishna@example.com` |
| Rahul | `rahul@example.com` |
| Priya | `priya@example.com` |

Sign in as Krishna, create a document, and share it with Rahul to try the collaboration flow. **These are demonstration credentials only. Do not use this authentication setup for real or sensitive data.**

## Quality checks

```bash
# Backend tests
cd backend
python3 -m pytest -q

# Frontend type-check and production bundle
cd ../frontend
bun run build
```

GitHub Actions runs both checks on pushes and pull requests.

## Project map

```text
.
├── backend/
│   ├── app/             # FastAPI routes, auth, models, and permissions
│   └── tests/           # API and authorization tests
├── frontend/
│   └── src/             # React app, Tiptap editor, and styles
├── docs/images/         # Repository artwork and product illustration
├── docs/screenshots/    # Captures of the working local application
├── AI_WORKFLOW.md
├── ARCHITECTURE.md
└── SUBMISSION.md
```

## Configuration and deployment

See [`.env.example`](.env.example) for the variables used by the app:

- `VITE_API_URL` — frontend API origin
- `DATABASE_URL` — SQLite locally or PostgreSQL in a hosted environment
- `SESSION_SECRET` — signing key for demo sessions; provide a unique secret in hosted environments
- `ALLOWED_ORIGINS` — comma-separated browser origins permitted by the API

The public deployment is hosted on Render as one Docker service with a PostgreSQL database, configured by [`render.yaml`](render.yaml). Open the [live application](https://ajaia-docs-xkab.onrender.com) or check its [health endpoint](https://ajaia-docs-xkab.onrender.com/health). The free web service may sleep when idle and take up to about 50 seconds to wake.

## Security notes

- Document access is checked by the API; client-provided user IDs are not treated as identity.
- Uploads are restricted to TXT/Markdown, checked for size and UTF-8 validity, and never executed.
- Secrets belong in environment variables, not commits.
- The seeded password hashing and demo session setup are assignment-grade demonstration code, not production authentication.

Please report security concerns privately; see [`SECURITY.md`](SECURITY.md).

## Scope and limitations

- No walkthrough recording is published yet.
- The Render deployment uses free-tier resources; review their current limits before relying on it for long-term persistence or production workloads.
- DOCX, real-time co-editing, comments, version history, and export are not implemented.
- Demo login is deliberately simple; production use needs a proper identity provider, password hashing policy, session rotation/revocation, and operational hardening.

See [the architecture notes](ARCHITECTURE.md) for design decisions and tradeoffs.

## Contributing

Issues and pull requests are welcome. Read [`CONTRIBUTING.md`](CONTRIBUTING.md) before making a change.

If this project is useful to you, consider [starring the repository](https://github.com/KrushnaManke/ajaia-docs/stargazers). Stars help other people discover it, but are never guaranteed.

## Links

- [Architecture](ARCHITECTURE.md)
- [Contribution guide](CONTRIBUTING.md)
- [Security policy](SECURITY.md)
- [AI workflow notes](AI_WORKFLOW.md)
- [Submission status](SUBMISSION.md)
- [Issue tracker](https://github.com/KrushnaManke/ajaia-docs/issues)

---

<div align="center">
  Built as a focused full-stack engineering MVP · React · FastAPI · Tiptap
  <br />
  <sub>No license has been selected yet; reuse rights are not granted by publication alone.</sub>
</div>

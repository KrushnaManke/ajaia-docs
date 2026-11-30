# Architecture

## Overview

Ajaia Docs is a two-tier web application: a React/Vite browser client communicates with a FastAPI REST API, while SQLAlchemy persists users, documents, and sharing relationships.

## Components

- React dashboard manages authentication state, document discovery, search, creation, and imports.
- Tiptap provides structured rich-text editing and emits Tiptap JSON.
- FastAPI routes enforce authentication and document authorization.
- SQLAlchemy models and transactions provide persistent storage.
- SQLite is used locally; PostgreSQL/Supabase is the deployment target.

## Data model

- `users`: id, name, email, password hash, timestamps
- `documents`: id, title, JSON content, owner id, timestamps
- `document_shares`: id, document id, shared user id, editor permission, timestamp

The document-share pair is unique. User and document foreign keys cascade where appropriate.

## Authentication

Demo users are seeded locally. Login validates server-side credentials and issues a signed bearer session token. The frontend sends the token in `Authorization: Bearer` requests. Protected routes load identity only from the validated session, never from a frontend-supplied user ID.

The implementation is explicitly for demonstration and should be replaced by a production identity provider or hardened password/session system before sensitive use.

## Authorization

- Owner: read, edit, rename, delete, share, and revoke
- Editor: read and edit content
- All document retrieval and mutation routes validate access
- Only owners can create or revoke shares
- Users cannot share a private document with themselves

## Persistence and autosave

Tiptap content is stored as JSON. The frontend debounces edits for 800 ms, shows `Saving...`, and becomes `Saved` after the response succeeds. Sequenced save requests prevent stale responses from changing the newest save status.

## Upload flow

The browser sends multipart data to the backend. FastAPI validates extension and size, decodes UTF-8 safely, rejects empty content, converts Markdown or text to Tiptap JSON, creates the document, and returns it for editor navigation.

## API

- `POST /api/auth/login`
- `GET /api/auth/me`
- `POST /api/auth/logout`
- `GET|POST /api/documents`
- `GET|PATCH|DELETE /api/documents/{id}`
- `POST /api/documents/upload`
- `POST|GET /api/documents/{id}/share[s]`
- `DELETE /api/documents/{id}/share/{user_id}`
- `GET /health`

## Security

Backend authorization, parameterized ORM queries, strict file validation, size limits, CORS allowlists, signed demo sessions, environment-only secrets, and no public database credentials in the browser.

## Tradeoffs

SQLite keeps local setup simple. Real-time collaboration was intentionally excluded. SQLite is replaced by PostgreSQL through `DATABASE_URL` for deployment. DOCX support was excluded because the extra parser and verification would not improve the core Markdown/TXT workflow within the timebox.

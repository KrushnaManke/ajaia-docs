# AI Workflow

## Tools used

- GitHub Copilot/Copilot SDK: implementation planning, code generation, debugging, test drafting, and documentation
- Existing package ecosystems: Bun, Vite, FastAPI, SQLAlchemy, pytest

Copilot assisted with the engineering work. No customer data or production credentials were intentionally provided to an AI tool.

## Material acceleration

AI was used to break the assignment into backend, frontend, testing, and submission work; generate initial project scaffolding; draft REST and database models; generate React and Tiptap components; and draft documentation.

## AI-generated output retained

Retained: project structure, route/component boilerplate, Tiptap setup, SQLAlchemy patterns, upload conversion logic, and documentation drafts.

## AI output changed

Generated code was reviewed and adjusted for actual package APIs and workspace tooling. TypeScript build errors were fixed, an incorrect search method was corrected, and unused frontend properties were removed. Backend compatibility and test fixtures were verified against installed package versions.

## AI output rejected or deferred

No real-time collaboration, comments, version history, PDF export, DOCX support, Redis, Kubernetes, or public Supabase browser access was added. These were rejected in favor of core requirements and maintainability.

## Verification

- Frontend production build is run with `bun run build`.
- Backend routes and authorization are covered by pytest where available.
- File and authentication behavior are exercised through FastAPI TestClient tests.
- The production build and backend test command are the release gates.
- The dashboard, editor, and sharing dialog were captured with isolated local demo data; see `docs/screenshots/`.

## UX evaluation

The interface was reviewed for clear hierarchy, responsive layout, visible save status, understandable errors, retry actions, empty states, loading states, and accessible labels.

## Reliability

Autosave is debounced and sequenced; failed saves remain visible with a retry action. Uploads are limited and validated server-side. Private document access and mutation require server-side authorization.

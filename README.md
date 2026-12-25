# DevPilot

An AI software engineering assistant that connects to a GitHub repository, understands its code, answers questions with source references, reviews pull requests, generates tests and proposes changes that a human approves.

**Status:** Phase 1 (foundation). This document is the planned design; update it as the code changes.

## 1. Features

| # | Feature | What it does | Stage | Target |
|---|---|---|---|---|
| 1 | Foundation | App setup, settings, database, health check | MVP | 3 Jan 2027 |
| 2 | Accounts and workspaces | Login, members, roles (Owner/Admin, Developer, Viewer) | MVP | 17 Jan |
| 3 | GitHub integration | GitHub App, repository selection, disconnect | MVP | 31 Jan |
| 4 | Repository ingestion | Fetch files, filter unsafe or large ones, track indexing | MVP | 31 Jan |
| 5 | Code intelligence | Extract functions and classes, chunk, embed | MVP | 14 Feb |
| 6 | Codebase chat (RAG) | Grounded answers with file and line references | MVP | 21 Feb |
| 7 | PR review | Static analysis plus LLM explanation | MVP | 7 Mar |
| 8 | Test generation | Tests run in an isolated sandbox | Phase 2 | 21 Mar |
| 9 | Development agent | Plan, patch, test, approval, pull request | Phase 2 | 28 Mar |
| 10 | Hardening and release | CI, deployment, monitoring, evaluation | Release | 11 Apr |

Audit logs, usage tracking and dashboard screens are built alongside the features that need them.

## 2. Architecture

A modular monolith: one FastAPI application plus a background worker.

| Layer | Technology | Role |
|---|---|---|
| Web client | Next.js, React, TypeScript, Tailwind | User interface |
| API | FastAPI, Pydantic | Requests, permissions, business logic |
| Database | PostgreSQL, pgvector | Data and embeddings |
| ORM | SQLAlchemy 2, Alembic | Models and migrations |
| Jobs | Redis, Celery | Indexing, analysis, tests, agent tasks |
| Sandbox | Docker containers | Safe execution of generated code |
| AI | LLM and embedding APIs, LangGraph for the agent | Chat, review, generation |

**Request flow:** browser → router → permission check → service → database. Slow work goes to the job queue and a worker picks it up.

## 3. Folder structure

"Later" means create it only when that feature starts.

```
devpilot/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── core/
│   │   │   ├── config.py
│   │   │   ├── logging.py
│   │   │   ├── security.py          (later)
│   │   │   └── exceptions.py
│   │   ├── db/
│   │   │   ├── base.py
│   │   │   └── session.py
│   │   ├── modules/
│   │   │   ├── users/
│   │   │   ├── workspaces/
│   │   │   ├── auth/                (later)
│   │   │   ├── github/              (later)
│   │   │   ├── repositories/        (later)
│   │   │   ├── code_intelligence/   (later)
│   │   │   ├── rag/                 (later)
│   │   │   ├── reviews/             (later)
│   │   │   ├── testgen/             (later)
│   │   │   ├── agents/              (later)
│   │   │   └── observability/       (later)
│   │   └── workers/                 (later)
│   ├── migrations/
│   ├── tests/
│   ├── alembic.ini
│   ├── pyproject.toml
│   └── Dockerfile                   (later)
├── frontend/                        (with the first screen)
├── docs/
├── .github/
├── docker-compose.yml
├── .env.example
├── .gitignore
└── README.md
```

### Why each item exists

| Item | Purpose |
|---|---|
| `main.py` | Creates the app and registers routers |
| `core/config.py` | Reads settings from environment variables |
| `core/logging.py` | One consistent log format, with no secrets |
| `core/security.py` | Password hashing and tokens |
| `core/exceptions.py` | Shared error types and responses |
| `db/base.py` | Common base for all models |
| `db/session.py` | Database engine and per-request sessions |
| `modules/` | One folder per feature |
| `workers/` | Background job setup |
| `migrations/` | Versioned history of schema changes |
| `tests/` | Automated tests, grouped by module |
| `alembic.ini` | Migration tool settings |
| `pyproject.toml` | Dependencies and tool settings |
| `Dockerfile` | How the backend is packaged |
| `docker-compose.yml` | Starts local services together |
| `docs/` | Decisions, API notes, evaluation results |
| `.github/` | CI workflows and pull request template |
| `.env.example` | Names of required variables, without real values |
| `.gitignore` | Keeps secrets and generated files out of Git |

### Files inside a module

| File | Responsibility |
|---|---|
| `__init__.py` | Marks the folder as a Python package |
| `router.py` | Endpoints only |
| `schemas.py` | Input validation and output shape |
| `models.py` | Database tables |
| `service.py` | Business rules |
| `dependencies.py` | Identity and permission checks, when needed |

## 4. Database schema

PK = primary key, FK = foreign key. Every table has `id` as its PK unless stated.

### Accounts

| Table | Fields |
|---|---|
| users | email (unique), password_hash (nullable if OAuth), auth_provider, status, created_at |
| workspaces | name, owner_user_id (FK users), plan, created_at |
| workspace_members | workspace_id (FK), user_id (FK), role, joined_at; PK is workspace_id + user_id |
| invitations | workspace_id (FK), email, role, token_hash, expires_at, accepted_at |

### Repositories and code

| Table | Fields |
|---|---|
| github_installations | workspace_id (FK), installation_id (unique), credential_ref, permissions, status |
| repositories | workspace_id (FK), github_repo_id, full_name, default_branch, last_indexed_sha, status |
| repository_members (optional) | repository_id (FK), user_id (FK), access_level |
| code_files | repository_id (FK), commit_sha, path, language, file_hash, size, indexed_at |
| code_chunks | file_id (FK), symbol_name, symbol_type, start_line, end_line, content, embedding |

### Chat and review

| Table | Fields |
|---|---|
| conversations | repository_id (FK), user_id (FK), title, created_at |
| messages | conversation_id (FK), role, content, source_refs, created_at |
| pull_requests | repository_id (FK), github_pr_number, title, head_sha, base_sha, status |
| reviews | pull_request_id (FK), model_version, status, summary, created_by (FK users) |
| review_findings | review_id (FK), path, line, severity, source_type, confidence, description, suggestion |

### Automation and tracking

| Table | Fields |
|---|---|
| agent_tasks | workspace_id (FK), repository_id (FK), requested_by (FK users), state, plan, result, created_at |
| test_runs | repository_id (FK), requested_by (FK users), agent_task_id (FK, nullable), status, runtime, output_summary, coverage_data |
| audit_logs | workspace_id (FK), actor_user_id (FK), action, resource, metadata, timestamp |
| usage_events | workspace_id (FK), user_id (FK), event_type, model, token_count, cost_estimate, timestamp |

### Relationships

- A user belongs to many workspaces through workspace_members.
- A workspace has many repositories.
- A repository has many files, conversations and pull requests.
- A file has many chunks; a review has many findings.

## 5. Security rules

- Check workspace and repository permission on every request and retrieval.
- Never commit or log secrets and tokens.
- Treat repository content as untrusted input.
- Run generated code only in a restricted container.
- Require human approval before any push, pull request or comment.

## 6. Team workflow

- One branch per feature; no direct commits to the main branch.
- Another member reviews every pull request.
- A feature is done when it is tested, documented and explained to the team.

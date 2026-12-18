# TaskFlow API

A small task-tracking REST API, built as the foundation of an end-to-end DevOps and Platform Engineering portfolio.

The application is intentionally simple. The focus of this project is everything **around** the code: containerization, CI/CD, infrastructure as code, Kubernetes, GitOps, observability and AI integration.

## Roadmap

| Phase | Focus | Status |
|---|---|---|
| 1 | API, tests, Docker, Docker Compose (Postgres), GitHub Actions CI | 🚧 In progress |
| 2 | Terraform on AWS (VPC, EC2, remote state) | ⏳ Planned |
| 3 | Kubernetes, Helm, ArgoCD (GitOps), Prometheus and Grafana | ⏳ Planned |
| 4 | LLM / RAG feature with LLMOps practices | ⏳ Planned |

## Tech stack

- **Language:** Python 3.12+
- **Framework:** FastAPI
- **Database:** SQLite (local dev), PostgreSQL (containers and cloud)
- **Testing:** pytest

## Endpoints

| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | Liveness check (is the process up?) |
| GET | `/ready` | Readiness check (can it reach the database?) |
| POST | `/tasks` | Create a task |
| GET | `/tasks` | List tasks |
| GET | `/tasks/{id}` | Get one task |
| PATCH | `/tasks/{id}` | Update a task |
| DELETE | `/tasks/{id}` | Delete a task |

Interactive API docs are available at `/docs` when the app is running.

## Run locally

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS / Linux:
source .venv/bin/activate

pip install -r requirements-dev.txt
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs

## Run tests

```bash
pytest -v
```

## Design decisions

- **Separate `/health` and `/ready` endpoints.** Liveness only proves the process is running; readiness proves dependencies work. Mixing them causes orchestrators to restart healthy apps when the database has a short outage.
- **Configuration through environment variables.** The same build runs in every environment; only `DATABASE_URL` and friends change (Twelve-Factor App).
- **Pinned dependency versions.** Builds are reproducible: the same commit produces the same result today and in six months.

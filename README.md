# LibraryCore

### Backend Engineering & AWS Cloud Platform

**LibraryCore** is a Python/FastAPI backend engineering project evolving from a single-user library API into a secure, PostgreSQL-backed, multi-user application. The emphasis is on relational integrity, authentication and authorization, automated testing, API reliability, reproducible containerized development, and AWS deployment.

> **Status:** In development — transitioning from the SQLite CRUD baseline to PostgreSQL and Alembic.  
> **Target:** LibraryCore v1 — January 10, 2027 (planned, not released).  
> **Cloud target:** AWS (not yet deployed).

## Project Goals

LibraryCore is intended to demonstrate practical backend engineering decisions rather than maximize the number of frameworks or infrastructure services used.

The v1 scope includes:

- PostgreSQL data modeling, constraints, transactions, and Alembic migrations.
- Secure registration, login, JWT access-token authentication, RBAC, and ownership enforcement.
- Validated API operations, pagination, filtering, and consistent error handling.
- Unit and PostgreSQL integration tests.
- Docker-based local development and GitHub Actions CI.
- An AWS deployment or a reproducible deployment walkthrough, with basic logging and health checks.

## Current Implementation

The current baseline uses **Python, FastAPI, SQLAlchemy, Pydantic, and SQLite**. It models **Authors** and **Books** with a one-to-many Author–Book relationship.

As of the latest recorded development checkpoint (December 14, 2026):

- Books and Authors CRUD functionality has been implemented in the repository.
- Seven tests were reported passing, covering core CRUD behavior, request validation, and the Author–Book relationship.
- PostgreSQL and Alembic are the next phase; cloud deployment, authentication, and multi-user ownership have **not** been verified as implemented.

The test count and feature status reflect the recorded checkpoint, not a fresh execution of the repository's code.

### Existing database model

| Entity | Fields in current SQLite model |
|---|---|
| Author | `id`, `name`, `country` |
| Book | `id`, `title`, `pages`, `published_year`, `author_id` |

```mermaid
erDiagram
    AUTHORS ||--o{ BOOKS : has
    AUTHORS {
        int id PK
        string name
        string country
    }
    BOOKS {
        int id PK
        string title
        int pages
        int published_year
        int author_id FK
    }
```

> The current schema above is different from the intended v1 schema. It documents what exists rather than depicting planned entities as already shipped.

## V1 Target Architecture

### Technology stack

| Area | Planned technology |
|---|---|
| API | Python, FastAPI, Pydantic |
| ORM | SQLAlchemy 2.0 |
| Database | PostgreSQL |
| Schema migrations | Alembic |
| Authentication | Password hashing and JWT access tokens |
| Authorization | Admin/user RBAC and per-user book ownership |
| Testing | Pytest; FastAPI TestClient / HTTPX |
| Local development | Docker, Docker Compose |
| CI | GitHub Actions |
| Container images | Amazon ECR |
| Hosting | Amazon ECS with AWS Fargate |
| Managed database | Amazon RDS for PostgreSQL |
| AWS permissions and secrets | IAM, AWS Secrets Manager where appropriate |
| Application logs and metrics | Amazon CloudWatch |

### Planned data model

V1 will use **three core entities**:

- **Users:** unique email, password hash, account status, and `admin`/`user` role.
- **Authors:** a shared catalogue, readable by authenticated users and mutable by admins.
- **Books:** author association and an `owner_id` referencing the user who owns the record.

```mermaid
erDiagram
    USERS ||--o{ BOOKS : owns
    AUTHORS ||--o{ BOOKS : has
    USERS {
        int id PK
        string email UK
        string password_hash
        string role
        boolean is_active
    }
    AUTHORS {
        int id PK
        string name
    }
    BOOKS {
        int id PK
        string title
        int author_id FK
        int owner_id FK
    }
```

The v1 schema is illustrative; exact column types, constraints, and migration history will be documented after implementation.

### Intended AWS deployment

```mermaid
flowchart LR
    Client[API Client] --> ECS[Amazon ECS / AWS Fargate\nFastAPI container]
    ECS --> RDS[(Amazon RDS\nPostgreSQL)]
    ECS --> CW[Amazon CloudWatch\nlogs and metrics]
    ECR[Amazon ECR\ncontainer image] --> ECS
    GH[GitHub Actions CI/CD] --> ECR
    IAM[AWS IAM / Secrets Manager] -. credentials and permissions .-> ECS
```

This is a **target architecture**, not a deployed environment. Production networking, public ingress, IAM permissions, secrets, migrations, and estimated costs must be defined and verified during deployment. Amazon ECS/Fargate and RDS may generate ongoing charges.

## V1 Roadmap

| Phase | Scope | Status |
|---|---|---|
| 1. Baseline API | Books/Authors CRUD, validation, relationship behavior, initial tests | Completed under the agreed baseline scope; seven tests reported passing |
| 2. PostgreSQL and Alembic | PostgreSQL setup, migrations, user model, book ownership column | Next / in progress |
| 3. Security | Registration, password hashing, JWT, RBAC, ownership tests | Planned |
| 4. API reliability | Pagination, filtering, error handling, transactions | Planned |
| 5. Quality and containers | PostgreSQL integration tests, Docker, Compose, health checks | Planned |
| 6. CI | GitHub Actions: lint, tests, migration validation, build | Planned |
| 7. AWS deployment | ECR, ECS/Fargate, RDS, IAM/secrets, CloudWatch | Planned |
| 8. Release | README, diagrams, smoke tests, limitations, optional benchmarks | Planned |

**Target v1 completion:** January 10, 2027. This date is an objective, not evidence of completion.

### Explicitly deferred until after v1

Redis caching, Redis-backed rate limiting, RQ/background workers, idempotency records, refresh-token rotation, advanced concurrency and locking experiments, extensive load testing, and autoscaling. These are not current project capabilities.

## Running Locally (Current SQLite Baseline)

### Prerequisites

- Python (use the version specified by `.python-version`).
- [`uv`](https://docs.astral.sh/uv/).

Clone this repository:

```bash
git clone https://github.com/Soumya98-dev/LibraryCore-Backend-Engineering-Cloud-Platform.git
cd LibraryCore-Backend-Engineering-Cloud-Platform
```

Install dependencies:

```bash
uv sync
```

Start the development API:

```bash
uv run uvicorn main:app --reload
```

API documentation is available locally at:

- Swagger UI: <http://127.0.0.1:8000/docs>
- ReDoc: <http://127.0.0.1:8000/redoc>

To run the baseline test suite:

```bash
uv run pytest
```

> These commands describe the current SQLite-oriented development setup. They should be reverified and revised when PostgreSQL, environment configuration, Alembic, and Docker Compose become the default workflow.

## Testing and Engineering Standards

Testing is introduced alongside features, with priority on:

1. API behavior, request validation, and database constraints.
2. Authentication, role restrictions, and prevention of cross-user data access.
3. Transaction rollback and migration correctness.
4. PostgreSQL-backed integration testing and deployment smoke tests.

Engineering decisions and limitations should be documented rather than hidden. Performance claims require measured results (environment, workload, throughput, latency, and error rate).

## Documentation and Project Process

- [`docs/PROJECT_PLAN.md`](docs/PROJECT_PLAN.md) — implementation roadmap and acceptance criteria.
- [`Agents.md`](Agents.md) — development and review rules for AI coding assistance.

**Note:** The existing project plan may still contain Azure-specific deployment steps. Those are superseded by the AWS direction stated here until the plan is updated consistently.

## Release Criteria

LibraryCore v1 can be marked released only after PostgreSQL and migrations, secure authentication, authorization/ownership, critical tests, containerization, CI, and deployment verification (or a clearly documented, reproducible deployment walkthrough) have been completed. Unimplemented or unverified features must remain labeled as planned.

**Current focus:** Set up the local PostgreSQL database `librarycore_dev` and verify the connection before moving to Alembic.

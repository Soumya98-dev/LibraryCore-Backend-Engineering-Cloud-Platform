# LibraryCore: Backend Engineering & AWS Cloud Platform

**Target completion:** January 10, 2027\
**Release:** LibraryCore v1\
**Job application start date:** January 15, 2027\
**Primary objective:** Build and deploy a secure, tested,
PostgreSQL-backed multi-user backend that demonstrates practical backend
and cloud engineering.

**Resume project title:** LibraryCore --- Multi-User Library Management
Backend

> **Schedule note:** This is a compressed release plan running from
> December 9, 2026 to January 10, 2027. The deadline is for a credible
> v1 release, not for implementing every advanced feature originally
> considered. Features explicitly marked post-v1 must not enter the
> critical path. Updated December 18, 2026 to reflect the December 14
> baseline checkpoint and the decision to target AWS.

------------------------------------------------------------------------

## Table of Contents

1.  [Project Objective](#1-project-objective)
2.  [Technology Stack and Scope](#2-technology-stack-and-scope)
3.  [Database Design](#3-database-design)
4.  [V1 Functional and Engineering
    Requirements](#4-v1-functional-and-engineering-requirements)
5.  [Docker and Local Development](#5-docker-and-local-development)
6.  [CI/CD](#6-cicd)
7.  [AWS Deployment](#7-aws-deployment)
8.  [Testing and Performance](#8-testing-and-performance)
9.  [Engineering Decisions to
    Demonstrate](#9-engineering-decisions-to-demonstrate)
10. [V1 Definition of Done](#10-v1-definition-of-done)
11. [Post-V1 Backlog](#11-post-v1-backlog)
12. [Codex Working Agreement](#12-codex-working-agreement)
13. [Portfolio and Interview Goals](#13-portfolio-and-interview-goals)
14. [Implementation Order](#14-implementation-order)
15. [Current Progress and Next Task](#15-current-progress-and-next-task)
16. [Timeline: December 18 -- January 10](#16-timeline-december-18--january-10)
17. [Release and Application
    Readiness](#17-release-and-application-readiness)
18. [Project Execution Rules](#18-project-execution-rules)

------------------------------------------------------------------------

## 1. Project Objective

Expand the existing FastAPI Personal Library API into **LibraryCore**, a
production-style, multi-user backend application.

The project should demonstrate that I can design, implement, test,
deploy and troubleshoot a backend service. The emphasis is on
engineering fundamentals rather than the number of technologies used.

The v1 project should demonstrate:

-   Relational database design and integrity.
-   SQLAlchemy 2.0 and PostgreSQL.
-   Schema evolution using Alembic.
-   Authentication and authorization.
-   User-specific resource ownership.
-   API validation, pagination and filtering.
-   Transaction boundaries and consistent error handling.
-   Automated testing.
-   Containerization and CI.
-   Cloud deployment and basic observability.

The project is not intended to be a tutorial CRUD application. I should
understand the design decisions, failure modes and trade-offs behind
each feature.

### 1.1 Success criteria

By January 10, 2027, the repository should contain a working, tested and
documented application that another developer can run locally and that I
can demonstrate through an AWS deployment or a reproducible deployment
walkthrough.

The project must be explainable in a technical interview. I must be able
to describe what I implemented, why I chose the approach, what
alternatives I considered, what tests I wrote and what limitations
remain.

------------------------------------------------------------------------

## 2. Technology Stack and Scope

### 2.1 V1 technology stack

| Area | Technology | V1 status |
|---|---|---|
| Language | Python | Required |
| API framework | FastAPI | Required |
| ORM | SQLAlchemy 2.0 | Required |
| Validation | Pydantic | Required |
| Database | PostgreSQL | Required |
| Migrations | Alembic | Required |
| Testing | Pytest, FastAPI TestClient / HTTPX as appropriate | Required |
| Containerization | Docker, Docker Compose | Required |
| CI | GitHub Actions | Required |
| Container registry | Amazon ECR | AWS deployment target |
| Application hosting | Amazon ECS with AWS Fargate | AWS deployment target |
| Managed database | Amazon RDS for PostgreSQL | AWS deployment target |
| Cloud permissions | AWS IAM, GitHub Actions OIDC for automated deployment | Required where applicable |
| Secrets | AWS Secrets Manager or secure equivalent | Required for deployment |
| Logging / monitoring | Structured application logs, Amazon CloudWatch | Basic level required |
| Performance testing | Locust | Optional |

Cloud services are planned deployment targets, not prerequisites for local
backend development. Automated deployment is desirable; a verified manual
deployment or reproducible deployment walkthrough is acceptable for v1.

### 2.2 Authentication and security

-   Password hashing using an established password-hashing library.
-   JWT access-token authentication.
-   Role-Based Access Control (RBAC).
-   Resource ownership checks.
-   Environment-based configuration.
-   No secrets committed to the repository.

Refresh-token persistence, rotation and revocation are explicitly deferred
until after v1. Document access-token expiry and the lack of server-side
revocation as a limitation.

### 2.3 Deferred technologies

The following are deliberately excluded from the v1 critical path:

-   Redis caching.
-   Redis-backed rate limiting.
-   RQ or another background-job system.
-   Managed Redis infrastructure (e.g., Amazon ElastiCache).
-   Refresh-token persistence, rotation and revocation.
-   Infrastructure as Code (Terraform or AWS CDK).
-   Advanced idempotency implementation.
-   Extensive distributed concurrency experiments.
-   Complex autoscaling and multi-environment deployment.

These may be implemented after v1. Do not add them merely to make the
technology stack appear larger.

### 2.4 Scope rule

When a feature threatens the January 10 release, prioritize in this
order:

1.  Correctness and security.
2.  PostgreSQL persistence and migrations.
3.  Authentication, authorization and ownership.
4.  Automated tests.
5.  Docker and CI.
6.  AWS deployment.
7.  Documentation and measured performance.
8.  Optional sophistication.

Do not sacrifice correctness or testing to add more features.

------------------------------------------------------------------------

## 3. Database Design

The initial v1 data model consists of three core entities: Users,
Authors and Books.

### 3.1 Users

Responsible for authentication, authorization and account ownership.

Suggested fields:

-   `id` --- primary key.
-   `email` --- unique, non-null.
-   `password_hash` --- non-null.
-   `role` --- initially `admin` or `user`.
-   `is_active` --- account status.
-   `created_at`.
-   `updated_at`.

Requirements:

-   Enforce email uniqueness in the database.
-   Never store plaintext passwords.
-   Validate account status during authentication.
-   Enforce role permissions at the API/service boundary.
-   Public registration always creates a regular user; bootstrap admin
    accounts through a documented trusted process, not a client-supplied role.
-   Do not rely on frontend or client-side checks for authorization.

A separate Roles table is unnecessary for the initial two-role system.

### 3.2 Authors

Represents the shared author catalogue.

Suggested fields:

-   `id` --- primary key.
-   `name` --- non-null.
-   `country` --- preserve the existing field unless a migration is justified.
-   `biography` --- optional; not required for v1.
-   `created_at`.
-   `updated_at`.

Requirements:

-   One-to-many relationship with Books.
-   Appropriate validation and database constraints.
-   Author creation, modification and deletion restricted to
    administrators.
-   Authenticated users can read author information.
-   Deletion behaviour must be explicit when books reference an author.

### 3.3 Books

Represents books owned by individual users.

Suggested fields:

-   `id` --- primary key.
-   `title` --- non-null.
-   `pages` --- preserve the existing field and its validation.
-   `published_year` --- preserve the existing field, with sensible validation.
-   `description` --- optional; not required for v1.
-   `author_id` --- foreign key referencing Authors.
-   `owner_id` --- foreign key referencing Users.
-   `created_at`.
-   `updated_at`.

Requirements:

-   Preserve the Author--Book relationship.
-   Each book record belongs to one user.
-   Derive ownership from the authenticated user on creation; do not
    trust a caller-supplied owner ID.
-   When adding non-null ownership, either recreate disposable local data
    or backfill owners through an explicit migration before enforcing NOT NULL.
-   Users can access and modify only their own books.
-   Administrators have explicitly defined administrative access.
-   A user must not gain access to another user's resource by changing
    an ID in the request.
-   Invalid author and owner references must be rejected by application
    validation and protected by database constraints.

The same author may be associated with books owned by different users.

### 3.4 Database design principles

-   Use primary keys, foreign keys, unique constraints and NOT NULL
    constraints appropriately.
-   Use Alembic for schema changes.
-   Keep transaction boundaries explicit.
-   Add indexes based on actual query patterns, not speculatively.
-   Use PostgreSQL as the primary development and integration-test
    database.
-   Decide how existing SQLite development data will be migrated or
    safely recreated.
-   Do not use ORM relationships as a substitute for database
    constraints.
-   Do not run schema creation automatically during application import
    or normal production startup.

------------------------------------------------------------------------

## 4. V1 Functional and Engineering Requirements

### 4.1 Existing API functionality

Complete and verify CRUD operations for Books and Authors.

-   Create, read, update and delete Books.
-   Create, read, update and delete Authors, subject to the defined
    deletion rules.
-   Validate request payloads.
-   Return appropriate HTTP status codes.
-   Handle missing records.
-   Reject invalid foreign-key references.
-   Define and test author deletion behaviour when books reference the
    author.
-   Avoid leaking internal exceptions or database details in API
    responses.

### 4.2 PostgreSQL and Alembic

-   Configure the database URL through environment-based settings.
-   Configure SQLAlchemy 2.0 database access.
-   Add PostgreSQL as the primary database.
-   Configure Alembic.
-   Create and apply the initial migration.
-   Include Users and the Books ownership relationship.
-   Verify migration upgrade behaviour.
-   Verify downgrade behaviour where safe and meaningful.
-   Ensure tests use an isolated test database.
-   Do not rely on `Base.metadata.create_all()` as the production
    schema-management mechanism.

### 4.3 Authentication

Required:

-   User registration.
-   Login.
-   Secure password hashing and verification.
-   JWT access-token creation.
-   JWT signature and expiry validation.
-   Authentication dependency for protected endpoints.
-   Appropriate handling of inactive accounts.
-   Tests for valid credentials, invalid credentials, missing tokens,
    invalid tokens and expired tokens.

Deferred until after v1: refresh-token rotation, persistence and
revocation, and logout backed by token revocation. Do not start these
features during v1.

### 4.4 Authorization and resource ownership

-   Define Admin and Regular User roles.
-   Restrict administrative author mutations to administrators.
-   Allow authenticated users to read the author catalogue.
-   Restrict book operations to the owning user unless the caller has an
    explicitly permitted administrative role.
-   Enforce ownership in server-side queries and service logic.
-   Test horizontal privilege escalation: User A must not read, update
    or delete User B's book by guessing its ID.
-   Test role restrictions independently from authentication.
-   Test that public registration cannot assign admin privileges, users
    cannot spoof ownership, and user-scoped list/filter endpoints do not
    expose another user’s books.

### 4.5 API design and reliability

-   Use consistent request and response schemas.
-   Use appropriate HTTP status codes.
-   Implement pagination for list endpoints.
-   Implement useful filtering, such as title or author filtering where
    appropriate.
-   Validate pagination bounds.
-   Define stable ordering for paginated results.
-   Return consistent error responses.
-   Keep database transaction boundaries clear.
-   Roll back failed database operations appropriately.
-   Avoid N+1 queries where they actually occur.
-   Add indexes only when supported by query patterns.
-   Keep configuration out of source code.

### 4.6 Logging and configuration

-   Use environment-based configuration.
-   Validate required configuration at startup.
-   Keep secrets out of Git.
-   Use structured or consistently formatted application logs.
-   Avoid logging passwords, access tokens or other secrets.
-   Include useful context when reporting application failures.
-   Provide a health endpoint suitable for deployment checks.

------------------------------------------------------------------------

## 5. Docker and Local Development

### 5.1 Docker

-   Create a production-oriented Dockerfile for the API.
-   Use Docker Compose for local development.
-   Run the API and PostgreSQL as separate services.
-   Configure environment variables without hardcoding credentials.
-   Configure persistent database storage for local development.
-   Add appropriate health checks.
-   Ensure the application waits for database readiness or handles
    initial database unavailability safely.
-   Run the application as a non-root user where practical.
-   Keep the image reasonably small without compromising
    maintainability.

### 5.2 Local developer experience

A developer should be able to:

1.  Clone the repository.
2.  Configure the documented environment variables.
3.  Start the required services using Docker Compose.
4.  Apply Alembic migrations.
5.  Run the API.
6.  Execute the automated test suite.
7.  Access the API documentation.

Document the exact commands in the README.

------------------------------------------------------------------------

## 6. CI/CD

### 6.1 GitHub Actions CI

The v1 CI pipeline must:

-   Install project dependencies reproducibly.
-   Run formatting and lint checks.
-   Run unit tests.
-   Run integration tests against PostgreSQL where configured.
-   Validate Alembic migration execution.
-   Fail the workflow when checks fail.

Use a PostgreSQL service container for CI integration tests if
practical.

### 6.2 Deployment workflow

AWS deployment automation is desirable within the deadline, but a
reliable documented deployment is more important than a fragile
pipeline.

Target sequence:

1.  Code is pushed to GitHub.
2.  CI checks and tests run.
3.  A Docker image is built.
4.  The tested image is published to Amazon ECR.
5.  Database migrations run as a controlled one-off ECS task using the
    release image and permitted database connectivity; stop deployment
    if migrations fail.
6.  The ECS service is updated to a task definition referencing the tested image.
7.  Health checks verify the new deployment.
8.  Deployment success or failure is visible.

Do not execute migrations independently from every API replica.

Use GitHub Actions OIDC to assume a narrowly scoped AWS deployment role
if automated deployment is implemented. Restrict the role trust policy to
the intended repository and deployment branch or environment. Never
commit cloud credentials. Manual deployment is acceptable for v1.

------------------------------------------------------------------------

## 7. AWS Deployment

### 7.1 Target architecture

Deploy the Dockerized FastAPI API using:

- Amazon ECR for storing tagged container images.
- Amazon ECS with AWS Fargate for the API service.
- Amazon RDS for PostgreSQL for persistent relational data.
- AWS IAM for least-privilege deployment, task execution and application permissions.
- AWS Secrets Manager (or an appropriately secured equivalent) for sensitive configuration.
- Amazon CloudWatch for application logs and basic diagnostics.

```mermaid
flowchart LR
    Client[API client] --> Ingress[HTTPS ingress]
    Ingress --> API[ECS service / Fargate]
    API --> DB[(RDS PostgreSQL)]
    API --> Logs[CloudWatch]
    CI[GitHub Actions] --> ECR[Amazon ECR]
    ECR --> API
    CI -. deployment role via OIDC .-> API
    Secrets[Secrets Manager] -. task configuration .-> API
    Migration[One-off migration task] --> DB
```

This is a logical target diagram, not proof of a deployed environment.
Choose and document the exact ingress and networking setup during
deployment based on security, cost and regional availability. Use HTTPS
for publicly accessible authenticated endpoints; keep the database
private, restrict its security group to the application/migration
security groups, and use encrypted database connectivity. Never expose
the database directly to the public internet.

### 7.2 Cost and security constraints

- Check current regional availability and estimate the full cost before provisioning.
- Include ECS/Fargate, RDS, ECR storage, CloudWatch logs, ingress/load balancing,
  public IPv4 and any NAT gateway or VPC endpoint costs as applicable.
- Configure AWS Budgets alerts before deploying; alerts do not automatically cap spending.
- Verify whether the AWS account has applicable credits or Free Tier benefits.
  The PwC certification voucher is not an infrastructure credit.
- Use the smallest suitable resources for a portfolio demonstration.
- Use least-privilege IAM roles; avoid permanent access keys and never commit secrets.
- Do not provision ElastiCache, background workers or autoscaling for v1.
- Delete or stop unneeded resources after verification, including separately
  billed networking and storage resources. Preserve only documentation or
  sanitized demonstration evidence where appropriate.

### 7.3 Deployment verification

Verify:

- The chosen infrastructure and permissions are documented.
- The deployed application starts and passes health checks.
- Secure database connectivity works and migrations have been applied once.
- Registration and login work over the intended secure ingress.
- Protected endpoints enforce authentication, roles and resource ownership.
- Logs are accessible in CloudWatch without exposing secrets.
- The exact image/version, smoke-test results, known limitations and
  cleanup steps are recorded.

If AWS deployment is blocked by cost, time or account permissions, provide
a reproducible deployment walkthrough (commands, configuration, networking,
permissions, migration steps, smoke tests and cleanup) and disclose which
steps were not executed. A walkthrough is not a verified deployment and
must never be represented as one.

------------------------------------------------------------------------

## 8. Testing and Performance

### 8.1 Testing strategy

Introduce tests alongside each feature.

Required test categories:

**CRUD and validation** - Successful creation, retrieval, update and
deletion. - Missing resources. - Invalid payloads. - Invalid author
references. - Author deletion with existing book references.

**Database** - Unique email constraint. - Foreign-key constraints. - NOT
NULL constraints. - Migration execution. - Transaction rollback for
relevant failure paths.

**Authentication** - Registration. - Duplicate email. - Correct and
incorrect passwords. - Missing, malformed, invalid and expired tokens. -
Inactive account behaviour.

**Authorization** - Admin-only operations. - Regular-user
restrictions. - Book ownership. - Attempts to access another user's
books. - Role and owner spoofing via request bodies. - Ownership-scoped
list and filter endpoints.

**API behaviour** - Pagination boundaries. - Filtering. - Consistent
error responses. - Appropriate HTTP status codes.

**Integration** - Run critical integration tests against PostgreSQL. -
Do not treat SQLite-only tests as proof that PostgreSQL behaviour is
correct.

### 8.2 Performance measurement

Run a small, repeatable Locust test if the core application and
deployment work is complete.

Measure:

-   Requests per second.
-   p50 latency.
-   p95 latency.
-   p99 latency where the sample size makes it meaningful.
-   Error rate.

Document:

-   Test environment.
-   Database and application configuration.
-   Dataset size.
-   Concurrent users.
-   Test duration.
-   Results and limitations.

Do not claim performance improvements without before-and-after
measurements. Performance testing must not delay core correctness,
security, deployment or documentation.

------------------------------------------------------------------------

## 9. Engineering Decisions to Demonstrate

The project should provide concrete examples of these engineering
decisions:

1.  **Relational integrity:** Why foreign keys and constraints are
    necessary in addition to application validation.
2.  **Schema evolution:** Why Alembic migrations are used instead of
    creating tables at application startup.
3.  **Authentication:** How password hashing and JWT validation work.
4.  **Authorization:** Why authentication does not automatically imply
    resource access.
5.  **Ownership:** How server-side ownership checks prevent horizontal
    privilege escalation.
6.  **Transactions:** Which operations need a transaction and what
    should happen when they fail.
7.  **Pagination:** Why unbounded list endpoints are problematic.
8.  **Query performance:** How to inspect and address an actual
    inefficient query.
9.  **Containerization:** How the API and database are configured and
    run independently.
10. **Deployment:** How ECR, ECS/Fargate, RDS, IAM, network access,
    controlled migrations, health checks and CloudWatch work together;
    explain costs and alternatives.

The goal is not to add artificial complexity. Each decision should be
supported by implementation, tests and an explanation.

------------------------------------------------------------------------

## 10. V1 Definition of Done

LibraryCore v1 is complete only when the applicable criteria below have
been verified.

### Application

-   [ ] Existing Books and Authors CRUD operations work.
-   [ ] Request and response schemas are consistent.
-   [ ] Invalid and missing resources are handled correctly.
-   [ ] Author deletion behaviour is explicit and tested.

### Database

-   [ ] PostgreSQL is the primary database.
-   [ ] SQLAlchemy 2.0 configuration works.
-   [ ] Alembic migrations work.
-   [ ] Users, Authors and Books are represented correctly.
-   [ ] Foreign keys and required constraints are enforced.
-   [ ] Books have user ownership.
-   [ ] Migration instructions are documented.

### Security

-   [ ] Password hashing works.
-   [ ] Registration and login work.
-   [ ] JWT access-token validation works.
-   [ ] Admin and Regular User permissions work.
-   [ ] User-specific book ownership is enforced.
-   [ ] Unauthorized cross-user access is tested.
-   [ ] Secrets are not committed or logged.

### API engineering

-   [ ] Pagination works.
-   [ ] Filtering works where specified.
-   [ ] Error responses are consistent.
-   [ ] Transaction handling is correct for implemented operations.
-   [ ] Configuration is environment-based.

### Quality

-   [ ] Unit tests pass.
-   [ ] PostgreSQL integration tests pass.
-   [ ] Authentication and authorization tests pass.
-   [ ] Critical failure paths are tested.
-   [ ] Lint and formatting checks pass.

### Delivery

-   [ ] Docker image builds.
-   [ ] Docker Compose starts the local application and database.
-   [ ] GitHub Actions CI passes.
-   [ ] AWS deployment is verified, or a reproducible deployment
    walkthrough is documented with unexecuted steps clearly identified.
-   [ ] Cost estimate, least-privilege access, secure networking and
    cleanup steps are documented for the AWS target.
-   [ ] Health checks work.
-   [ ] Application logs are accessible.

### Documentation

-   [ ] README contains setup instructions.
-   [ ] Architecture diagram is included.
-   [ ] Database ER diagram is included.
-   [ ] API usage is documented.
-   [ ] Environment variables are documented without exposing secrets.
-   [ ] Tests and migrations are documented.
-   [ ] Known limitations and deferred features are listed.
-   [ ] Performance results are documented if measured.

A checkbox must not be marked complete merely because code exists.
Verify behaviour through tests, execution or deployment evidence.

------------------------------------------------------------------------

## 11. Post-V1 Backlog

These features are useful learning opportunities but are not required
for the January 10 release.

### 11.1 Redis caching

-   Cache-aside pattern.
-   TTL configuration.
-   Cache invalidation after writes.
-   Stale-cache behaviour.
-   Graceful handling of Redis unavailability.

### 11.2 Rate limiting

-   Redis-backed rate limiting.
-   Per-user or per-IP limits.
-   Atomic updates under concurrent requests.
-   Defined behaviour when Redis is unavailable.

### 11.3 Background processing

-   Independent worker process.
-   RQ or an alternative queue.
-   CSV export or report-generation job.
-   Retry and failure handling.
-   Job status tracking.

### 11.4 Idempotency

-   Idempotency records.
-   Request hashing.
-   Repeated request behaviour.
-   Rejection of key reuse with a different payload.
-   Concurrent duplicate-request handling.
-   Expiry and cleanup.

### 11.5 Advanced database and distributed-systems work

-   Optimistic or pessimistic locking where justified.
-   More extensive concurrent request tests.
-   Deeper transaction-isolation experiments.
-   Advanced query optimization.
-   Failure injection.

### 11.6 Advanced cloud work

-   Advanced secrets rotation and IAM policies beyond v1 requirements.
-   More complete telemetry, metrics and alarms using CloudWatch.
-   Infrastructure as Code with Terraform or AWS CDK.
-   Autoscaling experiments.
-   Separate staging and production environments.
-   Advanced deployment rollback strategies.

### 11.7 Advanced authentication

-   Refresh-token persistence, rotation, revocation and associated tests.
-   Logout backed by token revocation.

Implement these after v1 only when they provide a clear learning or
portfolio benefit.

------------------------------------------------------------------------

## 12. Codex Working Agreement

Codex is used as an interactive engineering mentor and code reviewer. It
must not act as an autonomous implementation agent.

The repository-level behaviour is defined in the repository’s agent-instructions file (`Agents.md`). This section
records the project-specific expectations.

### 12.1 Before a task

Codex must:

1.  Read the relevant repository instructions.
2.  Inspect the existing implementation before suggesting changes.
3.  Consult the relevant sections of this plan.
4.  Identify the current state rather than assuming the roadmap is
    current.
5.  Explain the engineering problem and relevant trade-offs.
6.  Identify the files or components involved.
7.  Break the task into manageable steps.
8.  Define acceptance criteria and tests.

### 12.2 During implementation

-   Do not write the complete implementation unless I explicitly request
    it.
-   Do not modify files or implement features autonomously.
-   Give exactly one actionable implementation step at a time.
-   Give one hint at a time when I am stuck.
-   Use small illustrative snippets only when needed to explain a
    concept.
-   Wait for me to implement the changes.
-   Do not move to the next task before reviewing the current one.

### 12.3 During review

Review my actual code for:

-   Correctness.
-   Maintainability.
-   Security.
-   Database integrity.
-   Transaction boundaries.
-   Concurrency risks where relevant.
-   Performance.
-   Error handling.
-   Test coverage.

Explain the reason for each important issue. Prefer the smallest
necessary correction over an unnecessary rewrite.

### 12.4 Completion and progress

A task is complete only when:

-   Its acceptance criteria are satisfied.
-   Relevant tests have been run.
-   Failures have been understood and addressed.
-   The implementation has been reviewed.
-   Any remaining limitation is documented.

Distinguish between:

-   **Implemented:** Code exists.
-   **Tested:** Relevant tests or manual verification pass.
-   **Deployed:** The deployed environment has been verified.

Do not infer completion from the existence of files or code.

------------------------------------------------------------------------

## 13. Portfolio and Interview Goals

The repository should demonstrate:

-   A coherent backend architecture.
-   Secure authentication and authorization.
-   PostgreSQL schema design and migrations.
-   Correct ownership enforcement.
-   Automated testing.
-   Docker-based local development.
-   CI through GitHub Actions.
-   A working AWS deployment or reproducible deployment walkthrough.
-   Clear architecture and database documentation.
-   Honest performance measurements and known limitations.

The README should explain the problem, architecture, technology choices,
local setup, API usage, testing, deployment and limitations.

The resume should describe only features that are implemented and
verified. Do not list deferred technologies as implemented project
capabilities.

------------------------------------------------------------------------

## 14. Implementation Order

Follow this order. A phase must be implemented, tested and reviewed
before moving to the next phase. The exact next task must be chosen
after inspecting the repository's actual state.

### Phase 1 --- Stabilize the existing API

-   Inspect current application structure.
-   Review models, schemas, routes and database session management.
-   Complete and test Books and Authors CRUD.
-   Verify relationship and deletion behaviour.
-   Fix schema/database validation mismatches.
-   Identify hardcoded configuration and startup schema creation; address
    these as part of Phase 2 if not already corrected.
-   Update the existing README.

### Phase 2 --- PostgreSQL and Alembic

-   Configure PostgreSQL.
-   Configure environment-based database settings.
-   Verify SQLAlchemy 2.0 patterns.
-   Set up Alembic.
-   Create and apply migrations.
-   Introduce Users.
-   Add `owner_id` to Books.
-   Add and verify constraints.
-   Test migration execution against a clean database.

### Phase 3 --- Authentication and authorization

-   Implement registration.
-   Implement password hashing.
-   Implement login.
-   Implement JWT access tokens.
-   Add authentication dependencies.
-   Introduce Admin and Regular User roles.
-   Enforce role permissions.
-   Enforce book ownership.
-   Add authentication, authorization and cross-user access tests.

### Phase 4 --- API reliability

-   Implement pagination.
-   Implement filtering.
-   Standardize error responses.
-   Define transaction boundaries.
-   Verify rollback behaviour.
-   Add useful indexes based on actual queries.
-   Inspect and fix demonstrated N+1 queries.

### Phase 5 --- Testing and containerization

-   Complete unit tests.
-   Complete PostgreSQL integration tests.
-   Add authentication and ownership tests.
-   Create the production-oriented Dockerfile.
-   Configure Docker Compose.
-   Run the API and PostgreSQL locally.
-   Add health checks.
-   Verify a clean local setup using documented instructions.

### Phase 6 --- CI/CD

-   Add GitHub Actions.
-   Run lint and formatting checks.
-   Run automated tests.
-   Validate migrations.
-   Build the Docker image.
-   Confirm CI fails when a required check fails.

### Phase 7 --- AWS deployment

-   Estimate costs and confirm account permissions; configure AWS Budgets.
-   Define the minimum necessary network, HTTPS ingress and security groups.
-   Configure Amazon ECR and push a versioned application image.
-   Configure private Amazon RDS for PostgreSQL.
-   Configure ECS/Fargate task definition and service, IAM roles, and secrets.
-   Apply Alembic migrations as a controlled one-off task.
-   Deploy the API and verify application health, authentication, authorization
    and encrypted database access.
-   Confirm CloudWatch logs are accessible.
-   Document deployment evidence and resource cleanup; use a reproducible
    walkthrough if a safe deployment is not feasible.

### Phase 8 --- Release preparation

-   Run regression and smoke tests.
-   Run a small repeatable load test if time permits.
-   Complete architecture and ER diagrams.
-   Finish README and deployment instructions.
-   Document known limitations.
-   Verify the repository from a clean setup.
-   Tag the v1 release.

------------------------------------------------------------------------

## 15. Current Progress and Next Task

**Last recorded checkpoint:** December 14, 2026.

### 15.1 Recorded baseline

Phase 1 was considered complete under the agreed baseline scope:

- Python/FastAPI application using SQLAlchemy, Pydantic and SQLite.
- Authors and Books CRUD operations and one-to-many relationship.
- Seven tests reported passing for core CRUD, request validation and
  relationship behaviour.

This reflects the recorded checkpoint, not a fresh test run. Codex should
inspect the actual repository before advising on each new task. Do not
assume PostgreSQL, migrations, multi-user ownership, authentication or
AWS deployment have already been implemented.

Existing Author fields include `id`, `name`, `country`; Book fields include
`id`, `title`, `pages`, `published_year`, `author_id`. Preserve these
unless a change is justified, documented and migrated.

### 15.2 Remaining baseline issues

Move configuration cleanup, removal of import-time schema creation, and
PostgreSQL-specific constraint/deletion verification into Phase 2 if
they remain unresolved. Do not reopen Phase 1 simply to increase test
count; fix genuine correctness issues when encountered.

### 15.3 Immediate next task

**Set up local PostgreSQL and verify the `librarycore_dev` database.**

Acceptance criteria:

- PostgreSQL is installed/running locally and the intended development
  database exists.
- Connect successfully using the intended local database role.
- Execute `SELECT current_database();` and confirm it returns
  `librarycore_dev`.
- Do not commit credentials or modify application implementation until
  this database setup is confirmed.

Codex should review the result before assigning the next task:
environment-based SQLAlchemy connection configuration. Alembic, user
ownership migrations, and PostgreSQL integration tests follow in order.

------------------------------------------------------------------------

## 16. Timeline: December 18 -- January 10

The original December 9 schedule is superseded by this remaining-work
schedule as of December 18. The January 10 release target and January 15
job application start remain unchanged. The timeline is aggressive;
15–20 focused hours per week is a planning assumption, not a guarantee.

| Period | Target outcome |
|---|---|
| Dec 9–14 (recorded checkpoint) | Phase 1 baseline CRUD and seven reported passing tests |
| Dec 18–21 | PostgreSQL setup, environment-based SQLAlchemy configuration, Alembic, Users and book ownership schema |
| Dec 22–27 | Registration, password hashing, JWT access tokens, RBAC, ownership and critical security tests |
| Dec 28–30 | Pagination, filtering, error handling, transaction behaviour and justified indexes |
| Dec 31–Jan 3 | PostgreSQL integration tests, Docker, Docker Compose, GitHub Actions CI |
| Jan 4–7 | AWS deployment and verification, or reproducible deployment walkthrough if blocked |
| Jan 8–10 | Regression testing, documentation, architecture diagrams, release verification and v1 tag |

These dates are targets. Keep time for personal commitments and rest rather
than assuming every holiday is a full workday.

### 16.1 Schedule adjustment rules

- The dates are targets, not proof of completion.
- If a phase takes longer, cut optional work before compromising correctness
  or critical tests. Do not declare v1 complete when required criteria fail.
- Prefer documented manual AWS deployment to fragile automation; use the
  walkthrough fallback only when actual deployment cannot be safely verified.
- Defer optional load testing, advanced indexing experiments and additional
  cloud services before delaying the core release.
- Do not start Redis, background jobs, refresh tokens or other post-v1 work
  to compensate for schedule slippage.
- Fix release-blocking defects first and record known limitations.
- Keep AWS Developer Associate exam preparation separate from the critical path.
- Start job applications on January 15 using verified project achievements even
  if optional work or an actual live deployment is still outstanding.

------------------------------------------------------------------------

## 17. Release and Application Readiness

### 17.1 January 10 release target

By January 10, aim to have:

-   LibraryCore v1 implemented.
-   PostgreSQL and Alembic working.
-   Authentication and authorization working.
-   User-specific book ownership enforced.
-   Core API tests passing.
-   Docker-based local setup working.
-   GitHub Actions CI passing.
-   AWS deployment verified, or a reproducible deployment walkthrough
    with unexecuted steps explicitly identified.
-   README and architecture documentation complete.
-   Known limitations documented.

### 17.2 January 11--14 buffer

Reserve this period for:

-   Fixing release-blocking defects.
-   Verifying the repository from a clean setup.
-   Updating the resume and GitHub repository description.
-   Preparing to explain architecture and engineering decisions.
-   Final application preparation.

Do not use this buffer to introduce new v1 features.

### 17.3 AWS certification

AWS Certified Developer – Associate is a separate career-development
objective. Use the PwC voucher subject to its eligibility and expiry
conditions; confirm the current exam version and guide before studying.

LibraryCore reinforces hands-on AWS learning through:

- IAM permissions and temporary credentials.
- ECR container images and ECS/Fargate application deployment.
- Secrets management, RDS connectivity and application configuration.
- CI/CD, CloudWatch logs, health checks and troubleshooting.

The project does not cover the entire Developer Associate curriculum.
Study other exam topics (including serverless and event-driven services)
separately rather than adding them solely to satisfy the exam.

Certification preparation and the exam must not block the January 10
LibraryCore v1 target or January 15 job applications. Do not change the
backend architecture simply to collect AWS services.

------------------------------------------------------------------------

## 18. Project Execution Rules

1.  Work on exactly one implementation task at a time.
2.  Inspect before changing.
3.  Understand the problem before writing code.
4.  Prefer simple, explicit designs over unnecessary abstractions.
5.  Test each feature as it is implemented.
6.  Never claim unverified behaviour.
7.  Keep v1 scope frozen.
8.  Record meaningful engineering decisions.
9.  Document limitations honestly.
10. Prioritize independent understanding over code-generation speed.

**Final objective:** By January 10, 2027, deliver a coherent, secure,
tested and demonstrable backend system. The quality of the engineering
and my ability to explain it matter more than the number of technologies
included.

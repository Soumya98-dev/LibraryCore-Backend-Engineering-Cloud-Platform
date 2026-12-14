# LibraryCore: Backend Engineering & Cloud Platform

**Target completion:** January 10, 2027\
**Release:** LibraryCore v1\
**Application start date:** January 15, 2027\
**Primary objective:** Build and deploy a secure, tested,
PostgreSQL-backed multi-user backend that demonstrates practical backend
and cloud engineering.

**Resume project title:** LibraryCore --- Multi-User Library Management
Backend

> **Schedule note:** This is a compressed release plan running from
> December 9, 2026 to January 10, 2027. The deadline is for a credible
> v1 release, not for implementing every advanced feature originally
> considered. Features explicitly marked post-v1 must not enter the
> critical path.

------------------------------------------------------------------------

## Table of Contents

1.  [Project Objective](#1-project-objective)
2.  [Technology Stack and Scope](#2-technology-stack-and-scope)
3.  [Database Design](#3-database-design)
4.  [V1 Functional and Engineering
    Requirements](#4-v1-functional-and-engineering-requirements)
5.  [Docker and Local Development](#5-docker-and-local-development)
6.  [CI/CD](#6-cicd)
7.  [Azure Deployment](#7-azure-deployment)
8.  [Testing and Performance](#8-testing-and-performance)
9.  [Engineering Decisions to
    Demonstrate](#9-engineering-decisions-to-demonstrate)
10. [V1 Definition of Done](#10-v1-definition-of-done)
11. [Post-V1 Backlog](#11-post-v1-backlog)
12. [Codex Working Agreement](#12-codex-working-agreement)
13. [Portfolio and Interview Goals](#13-portfolio-and-interview-goals)
14. [Implementation Order](#14-implementation-order)
15. [Current Progress and Next Task](#15-current-progress-and-next-task)
16. [Timeline: December 9 -- January
    10](#16-timeline-december-9--january-10)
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
can demonstrate through an Azure deployment or a reproducible deployment
walkthrough.

The project must be explainable in a technical interview. I must be able
to describe what I implemented, why I chose the approach, what
alternatives I considered, what tests I wrote and what limitations
remain.

------------------------------------------------------------------------

## 2. Technology Stack and Scope

### 2.1 V1 technology stack

  -----------------------------------------------------------------------
  Area                    Technology              V1 status
  ----------------------- ----------------------- -----------------------
  Language                Python                  Required

  API framework           FastAPI                 Required

  ORM                     SQLAlchemy 2.0          Required

  Validation              Pydantic                Required

  Database                PostgreSQL              Required

  Migrations              Alembic                 Required

  Testing                 Pytest                  Required

  API testing             FastAPI TestClient /    Required
                          HTTPX as appropriate    

  Containerization        Docker, Docker Compose  Required

  CI                      GitHub Actions          Required

  Cloud container         Azure Container         Required for Azure
  registry                Registry                deployment

  Application hosting     Azure Container Apps    Target deployment

  Managed database        Azure Database for      Target deployment
                          PostgreSQL              

  Logging/monitoring      Structured application  Required at a basic
                          logs and basic Azure    level
                          telemetry               
  -----------------------------------------------------------------------

### 2.2 Authentication and security

-   Password hashing using an established password-hashing library.
-   JWT access-token authentication.
-   Role-Based Access Control (RBAC).
-   Resource ownership checks.
-   Environment-based configuration.
-   No secrets committed to the repository.

Refresh tokens are optional for v1. Implement them only after
registration, login, access-token validation and ownership enforcement
are working and tested.

### 2.3 Deferred technologies

The following are deliberately excluded from the v1 critical path:

-   Redis caching.
-   Redis-backed rate limiting.
-   RQ or another background-job system.
-   Azure Managed Redis.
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
6.  Azure deployment.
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
-   Do not rely on frontend or client-side checks for authorization.

A separate Roles table is unnecessary for the initial two-role system.

### 3.2 Authors

Represents the shared author catalogue.

Suggested fields:

-   `id` --- primary key.
-   `name` --- non-null.
-   `biography` --- nullable.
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
-   `description` --- nullable.
-   `publication_year` --- nullable, with sensible validation.
-   `author_id` --- foreign key referencing Authors.
-   `owner_id` --- foreign key referencing Users.
-   `created_at`.
-   `updated_at`.

Requirements:

-   Preserve the Author--Book relationship.
-   Each book record belongs to one user.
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

Optional for v1:

-   Refresh-token rotation.
-   Refresh-token persistence and revocation.
-   Logout backed by token revocation.

Do not implement refresh-token complexity before basic authentication is
correct.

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

Azure deployment automation is desirable within the deadline, but a
reliable documented deployment is more important than a fragile
pipeline.

Target sequence:

1.  Code is pushed to GitHub.
2.  CI checks and tests run.
3.  A Docker image is built.
4.  The image is published to Azure Container Registry.
5.  Database migrations run as a controlled release step.
6.  Azure Container Apps is updated.
7.  Health checks verify the new deployment.
8.  Deployment success or failure is visible.

Do not execute migrations independently from every API replica.

Use short-lived federated authentication such as GitHub Actions OIDC
where supported and practical. Never commit cloud credentials.

------------------------------------------------------------------------

## 7. Azure Deployment

### 7.1 Target architecture

Deploy the API using:

-   Azure Container Registry for image storage.
-   Azure Container Apps for application hosting.
-   Azure Database for PostgreSQL for persistent storage.
-   Azure logging and monitoring capabilities for basic diagnostics.

The API and database must communicate securely. Avoid exposing the
database publicly unless required and appropriately restricted.

### 7.2 Cost and security constraints

-   Check current regional availability and pricing before provisioning.
-   Set budgets or cost alerts where available.
-   Use the smallest suitable resources for a portfolio deployment.
-   Stop, scale down or delete resources when they are not needed.
-   Never assume a service is free.
-   Do not provision Azure Managed Redis for v1.
-   Do not leave expensive resources running merely to keep a demo
    online.

### 7.3 Deployment verification

Verify:

-   The deployed application starts successfully.
-   Database connectivity works.
-   Migrations have been applied.
-   Registration and login work.
-   Protected endpoints enforce authentication.
-   Resource ownership is enforced.
-   Health checks succeed.
-   Logs are accessible.
-   Secrets are not exposed in logs or repository files.

If a full Azure deployment cannot be completed safely within the
deadline, provide a reproducible deployment walkthrough and clearly
document what was and was not deployed. Do not describe an unverified
deployment as successful.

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
books.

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
10. **Deployment:** How configuration, migrations, health checks and
    application logs work in the deployed environment.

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
-   [ ] Azure deployment is verified, or a reproducible deployment
    walkthrough is documented.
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

-   Azure Key Vault integration.
-   Managed Identity integration.
-   More complete telemetry using Application Insights.
-   Autoscaling experiments.
-   Separate staging and production environments.
-   Advanced deployment rollback strategies.

Implement these after v1 only when they provide a clear learning or
portfolio benefit.

------------------------------------------------------------------------

## 12. Codex Working Agreement

Codex is used as an interactive engineering mentor and code reviewer. It
must not act as an autonomous implementation agent.

The repository-level behaviour is defined in `AGENTS.md`. This section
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
-   A working Azure deployment or reproducible deployment walkthrough.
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
-   Remove hardcoded configuration.
-   Avoid database creation at application import.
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

### Phase 7 --- Azure deployment

-   Check service availability and cost.
-   Provision the minimum required Azure resources.
-   Configure Azure Container Registry.
-   Deploy to Azure Container Apps.
-   Configure Azure Database for PostgreSQL.
-   Configure environment variables and secrets safely.
-   Apply migrations as a controlled step.
-   Verify application health, authentication and database access.
-   Confirm logs are accessible.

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

**Last recorded checkpoint:** December 9, 2026.

The following is based on the visible development checkpoint and must be
verified against the repository before being treated as the complete
current status.

### 15.1 Observed repository state

The visible repository includes:

-   FastAPI application (`main.py`).
-   SQLAlchemy models (`models.py`).
-   Database module (`database.py`).
-   Pydantic schemas (`schemas.py`).
-   Pytest test directory.
-   SQLite database file.
-   README.
-   `AGENTS.md`.
-   `docs/PROJECT_PLAN.md`.

The existing application has been described as containing:

-   FastAPI application.
-   SQLAlchemy models for Authors and Books.
-   One-to-many Author--Book relationship.
-   Create and Read operations.
-   SQLite database/session management.

At the latest visible checkpoint, three author-deletion tests had
passed. The next test discussed was rejection of a book referencing a
nonexistent author.

### 15.2 Status must be verified

Do not assume the following are complete without inspecting the
repository:

-   All Books CRUD operations.
-   All Authors CRUD operations.
-   Invalid foreign-key tests.
-   Full test suite.
-   Schema and database constraint alignment.
-   Configuration cleanup.
-   README accuracy.

### 15.3 Immediate next task

**Continue stabilizing and testing the existing API before introducing
PostgreSQL.**

First inspect the current repository and test suite. Confirm exactly
which CRUD operations and relationship behaviours are implemented and
tested.

Then identify the single highest-priority missing test or correction. Do
not start PostgreSQL integration until the existing API behaviour is
understood and the current phase is reviewed.

After Phase 1 is verified, proceed to PostgreSQL and Alembic.

------------------------------------------------------------------------

## 16. Timeline: December 9 -- January 10

The schedule assumes approximately 15--20 focused hours per week
alongside full-time work. It is an aggressive target. Reassess the
schedule based on actual progress rather than marking dates complete
automatically.

  -----------------------------------------------------------------------
  Period                              Target outcome
  ----------------------------------- -----------------------------------
  Dec 9--11                           Stabilize existing CRUD,
                                      relationships, validation, tests
                                      and configuration

  Dec 12--17                          PostgreSQL, SQLAlchemy
                                      configuration, Alembic, Users table
                                      and ownership schema

  Dec 18--24                          Registration, password hashing, JWT
                                      access tokens, RBAC and ownership
                                      tests

  Dec 25--28                          Pagination, filtering, error
                                      handling, transaction behaviour and
                                      indexes

  Dec 29--Jan 1                       Docker, Docker Compose, PostgreSQL
                                      integration tests and GitHub
                                      Actions CI

  Jan 2--6                            Azure Container Registry, Container
                                      Apps, PostgreSQL deployment and
                                      verification

  Jan 7--10                           Regression testing, documentation,
                                      architecture diagrams, final
                                      verification and v1 release
  -----------------------------------------------------------------------

### 16.1 Schedule adjustment rules

-   The dates are targets, not proof of completion.
-   If a phase takes longer, reduce optional scope rather than skipping
    tests.
-   Do not start Redis or background jobs to compensate for schedule
    slippage.
-   Keep a short list of known issues and resolve release-blocking
    issues first.
-   Do not expand the project after the v1 scope is frozen.
-   Keep AZ-900 preparation separate from the project implementation
    schedule.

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
-   Azure deployment verified, or a reproducible deployment walkthrough.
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

### 17.3 Certification

AZ-900 is a separate career-development objective. Its preparation and
exam date should be planned around the project workload and the
available PwC reimbursement/voucher conditions. Do not make the
LibraryCore release dependent on passing AZ-900.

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

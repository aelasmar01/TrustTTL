# TrustTTL — Codex Pull-Request Implementation Plan

> **Project:** Human-in-the-loop lifecycle management for SOC alert tuning  
> **Core thesis:** Every tuned alert needs a justification, every justification needs an expiration date, and only a human may renew the authority to keep the tuning active.  
> **Primary implementation agent:** OpenAI Codex / Codex CLI  
> **Primary builder:** Solo developer  
> **Hackathon target:** CockroachDB × AWS — Build with Agentic Memory  
> **Submission deadline:** August 18, 2026 at 5:00 PM ET

---

# 1. How to Use This File

This document is the complete build contract for Codex.

Codex should implement the project through a sequence of pull requests. Each pull request must:

1. Address only the stated scope.
2. Avoid unrelated refactoring.
3. Pass all listed tests.
4. Satisfy every completion requirement.
5. Stop when manual action is required.
6. Produce a short pull-request summary.
7. Be reviewed and merged before the next pull request begins.

Do not ask Codex to “build the whole app.” Give Codex one PR request at a time.

## Required Codex checkpoint format

After completing each PR, Codex must return:

```text
PR:
Status: PASS | PARTIAL | BLOCKED

Implemented:
- ...

Files changed:
- ...

Commands run:
- ...

Automated test results:
- ...

Manual verification required:
- ...

Known risks:
- ...

Recommended next PR:
- ...
```

## Merge policy

Merge a PR only when:

- All completion requirements are satisfied.
- Automated checks pass.
- Required manual verification is complete.
- No secrets or real SOC data are committed.
- The PR does not weaken the human approval boundary.
- The implementation remains within hackathon scope.

## Git cadence

Recommended branch naming:

```text
pr-00-project-foundation
pr-01-domain-lifecycle
pr-02-cockroachdb-persistence
...
```

Recommended commit style:

```text
feat(domain): implement configurable justification TTL
test(reviews): cover stale concurrent approval
docs(architecture): document renewal lifecycle
```

---

# 2. Product Definition

TrustTTL is a human-governed lifecycle system for SOC alert tuning.

A SOC analyst may tune or suppress an alert for a legitimate reason:

- An authorized phishing simulation.
- A sanctioned penetration test.
- A documented administrative tool.
- A temporary travel exception.
- A compensating control.
- A known service-account behavior.

The danger is that the tuning can outlive the reason that justified it.

TrustTTL stores each tuning justification with:

- A configurable TTL.
- Supporting documents.
- Structured scope.
- Human approver.
- Evidence freshness.
- Version history.
- Renewal decisions.
- Complete audit history.

Before the justification expires, TrustTTL searches for newer evidence.

## Path A — newer evidence exists

The agent:

1. Finds newer evidence.
2. Compares it with the active justification.
3. Detects changed scope or contradictions.
4. Recommends a renewal outcome and TTL.
5. Creates a human review request.

The human reviewer may:

- Approve.
- Approve with a shorter or different TTL.
- Approve with modified scope.
- Reject and remove the tuning.
- Request more evidence.

## Path B — no newer evidence exists

The system shows the old justification and asks:

> Is this justification still accurate and sufficient to keep this alert tuned?

The human reviewer may:

- Reaffirm it and choose a new TTL.
- Reaffirm it with a written attestation.
- Reduce its scope.
- Reject it.
- Request more evidence.

## Non-negotiable control boundary

```text
Agent responsibilities:
- discover evidence;
- retrieve historical memory;
- compare old and new documents;
- identify scope changes;
- recommend an outcome;
- recommend a TTL;
- explain reasoning.

Human responsibilities:
- approve continued tuning;
- select the final TTL;
- approve any scope modification;
- reject the justification;
- authorize removal;
- accept responsibility for the decision.
```

The agent may never renew or remove tuning authority without a human decision.

---

# 3. Hackathon Compliance Target

The project must demonstrate:

- CockroachDB as the persistent memory layer.
- CockroachDB storing both structured lifecycle state and vector embeddings.
- At least two qualifying CockroachDB tools.
- At least one meaningful AWS service.
- A deployed functional demo.
- A public open-source repository.
- A public video under three minutes.
- A visible demonstration of the CockroachDB memory layer.

## Planned qualifying CockroachDB tools

1. **Distributed Vector Indexing**
   - Search newer evidence and related justifications.
   - Keep semantic and transactional memory in one system.

2. **`ccloud` CLI**
   - Provision, inspect, and document cluster operations.
   - Produce machine-readable JSON output.

3. **Managed MCP Server** — stretch but recommended
   - Read-only audit and memory inspector.
   - Example query: “Why was one tuning renewed and another removed?”

## Planned AWS services

- Amazon Bedrock.
- Amazon Titan Text Embeddings V2.
- AWS Lambda.
- Amazon S3.
- EventBridge Scheduler.
- CloudWatch.
- Optional SES.

---

# 4. Scope

## P0 — required winning workflow

The MVP must support:

1. Create a tuning.
2. Add an initial justification.
3. Attach evidence.
4. Configure the TTL per tuning.
5. Store all state in CockroachDB.
6. Advance time through an injectable demo clock.
7. Search for newer evidence.
8. Create a review request.
9. Require human approval.
10. Renew with a new justification version.
11. Change TTL.
12. Change scope.
13. Reject renewal.
14. Move tuning to `REMOVAL_PENDING`.
15. Simulate removal.
16. Record an append-only audit timeline.
17. Prove expired justifications cannot continue authorizing tuning.
18. Compare with an unsafe vector-only baseline.

## P1 — useful enhancements

- Managed MCP audit inspector.
- SES email notifications.
- Contradiction detection.
- Reviewer policy limits.
- CloudWatch metrics.
- Concurrent reviewer conflict detection.
- Evidence authority ranking.

## Explicitly excluded

- Direct Splunk or Microsoft Sentinel integration.
- Real suppression-rule modifications.
- Real confidential SOC data.
- Autonomous renewal.
- Autonomous removal.
- Multi-agent orchestration.
- Enterprise SSO.
- Full RBAC.
- Multiple SOC alert families before the phishing workflow is complete.
- Multi-region deployment.
- A general-purpose policy language.

---

# 5. Architecture

```mermaid
flowchart LR
    UI[React Human Review Workbench]
    API[FastAPI API]
    CLOCK[Injectable Clock]
    CRDB[(CockroachDB Cloud)]
    VECTOR[Distributed Vector Index]
    BEDROCK[Amazon Bedrock]
    S3[Amazon S3 Evidence]
    EVENTBRIDGE[EventBridge Scheduler]
    SWEEP[Renewal Sweep Lambda]
    REMOVE[Removal Worker]
    MCP[Managed MCP Server]
    CCLOUD[ccloud CLI]

    UI --> API
    API --> CLOCK
    API --> CRDB
    API --> BEDROCK
    API --> S3
    CRDB --> VECTOR
    EVENTBRIDGE --> SWEEP
    SWEEP --> CRDB
    SWEEP --> BEDROCK
    SWEEP --> S3
    API --> REMOVE
    REMOVE --> CRDB
    MCP --> CRDB
    CCLOUD --> CRDB
```

## Recommended stack

### Backend

- Python 3.12
- FastAPI
- Pydantic 2
- SQLAlchemy 2
- psycopg 3
- Alembic
- boto3
- structlog
- tenacity
- pytest
- mypy
- Ruff

### Frontend

- React
- TypeScript
- Vite
- TanStack Query
- React Router
- Zod
- Tailwind CSS or minimal custom CSS

### Deployment

- AWS Lambda container or ZIP-based Lambda.
- Lambda Function URL.
- EventBridge Scheduler.
- S3.
- AWS SAM.

### Database

- CockroachDB Cloud Basic.
- PostgreSQL-compatible SQL.
- `VECTOR(1024)`.
- Distributed vector index.

---

# 6. Core Domain Model

## `alert_tunings`

```text
id
detection_id
alert_family
title
description
tuning_type
scope_conditions
status
current_justification_id
tuning_valid_until
maximum_ttl_days
warning_window_days
created_at
updated_at
version
```

Statuses:

```text
DRAFT
ACTIVE
EXPIRING_SOON
REVIEW_PENDING
EXPIRED_PENDING_DECISION
REMOVAL_PENDING
REMOVED
REVOKED
```

## `justifications`

```text
id
alert_tuning_id
summary
rationale
valid_from
valid_until
selected_ttl_days
recommended_ttl_days
approval_status
created_by
approved_by
supersedes_justification_id
created_at
```

## `evidence_documents`

```text
id
title
document_type
content_text
content_hash
source_uri
source_authority
collected_at
fresh_until
embedding VECTOR(1024)
metadata
created_at
```

## `justification_evidence`

```text
justification_id
evidence_document_id
relationship
relevance_score
linked_at
```

Allowed relationships:

```text
SUPPORTS
CONTRADICTS
SUPERSEDES
LIMITS_SCOPE
REFERENCE_ONLY
```

## `renewal_reviews`

```text
id
alert_tuning_id
current_justification_id
candidate_evidence_id
review_status
evidence_search_status
agent_recommendation
recommendation_reason_codes
recommended_ttl_days
reviewer_selected_ttl_days
proposed_scope_conditions
reviewer_comment
reviewer_id
requested_at
due_at
completed_at
version
```

Statuses:

```text
PENDING
APPROVED
APPROVED_WITH_CHANGES
REJECTED
MORE_EVIDENCE_REQUIRED
CANCELLED
SUPERSEDED
```

## `audit_events`

```text
id
aggregate_type
aggregate_id
event_type
actor_type
actor_id
detail
occurred_at
correlation_id
```

---

# 7. Validity and TTL Rules

Do not collapse these concepts:

```text
tuning_valid_until
justification_valid_until
evidence_fresh_until
```

The effective expiration is the earliest applicable date:

```text
effective_valid_until =
min(
  tuning_valid_until,
  current_justification.valid_until,
  required_evidence.fresh_until
)
```

Store:

```text
recommended_ttl_days
selected_ttl_days
maximum_ttl_days
ttl_override_reason
```

Rules:

- A human selects the final TTL.
- A reviewer may always choose a shorter TTL.
- Exceeding `maximum_ttl_days` requires an override reason.
- Historical justifications are immutable.
- Renewal creates a new justification.
- New justifications supersede old justifications.
- Expired justifications cannot authorize continued tuning.
- The scheduler is not the only enforcement mechanism.
- The API must synchronously evaluate validity whenever tuning authorization is checked.

---

# 8. Repository Structure

```text
trustttl/
├── AGENTS.md
├── README.md
├── LICENSE
├── AI_USAGE.md
├── Makefile
├── pyproject.toml
├── package.json
├── .env.example
├── .gitignore
├── .github/
│   └── workflows/
├── apps/
│   ├── api/
│   │   ├── trustttl/
│   │   │   ├── main.py
│   │   │   ├── config.py
│   │   │   ├── logging.py
│   │   │   ├── api/
│   │   │   ├── domain/
│   │   │   ├── application/
│   │   │   ├── infrastructure/
│   │   │   └── workers/
│   │   └── tests/
│   └── web/
│       ├── src/
│       └── tests/
├── migrations/
├── data/
│   ├── truth/
│   ├── rendered/
│   └── demo/
├── evals/
├── infra/
│   ├── template.yaml
│   ├── ccloud/
│   └── scripts/
├── scripts/
└── docs/
```

---

# 9. Global Environment Variables

Create `.env.example` with placeholders only:

```text
APP_ENV=local
DEMO_MODE=true
LOG_LEVEL=INFO

DATABASE_URL=
COCKROACH_CLUSTER_NAME=
COCKROACH_DATABASE=trustttl

AWS_REGION=us-east-1
BEDROCK_TEXT_MODEL_ID=
BEDROCK_EMBEDDING_MODEL_ID=amazon.titan-embed-text-v2:0
EVIDENCE_BUCKET=

DEMO_ACTOR_ID=demo-analyst
DEMO_ACTOR_NAME=Demo Analyst
DEMO_CLOCK_START=2026-07-01T12:00:00Z

RENEWAL_WARNING_DAYS=14
REMOVAL_DELAY_SECONDS=2
```

Never commit real credentials.

---

# 10. Pull Request Plan

---

## PR-00 — Project Foundation and Codex Guardrails

### Branch

```text
pr-00-project-foundation
```

### Goal

Create the repository foundation, documentation skeleton, Codex rules, local tooling, CI, and fake-provider architecture.

### Depends on

None.

### Estimated focused effort

3–5 hours.

### Codex request

```text
Implement PR-00: Project Foundation and Codex Guardrails.

Read this implementation plan completely before making changes.

Create:
- AGENTS.md with the project mission and non-negotiable human-approval boundary;
- backend and frontend directory skeletons;
- Python and TypeScript configuration;
- Makefile;
- .env.example;
- .gitignore;
- basic FastAPI health endpoint;
- minimal Vite React app;
- Ruff, mypy, pytest, ESLint, TypeScript, and build configuration;
- GitHub Actions for backend and frontend checks;
- fake provider interfaces for database, embeddings, evidence storage, and notifications;
- docs/decision-log.md;
- docs/build-status.md.

Do not implement CockroachDB, Bedrock, review workflows, or business logic yet.

Acceptance:
- make lint passes;
- make typecheck passes;
- make test passes;
- make build passes;
- no secrets are present;
- local API health endpoint works;
- frontend renders a basic TrustTTL placeholder page.

Return the required checkpoint report.
```

### Requirements

- Python package is installable.
- Frontend compiles.
- CI is deterministic.
- Fake providers are default in test mode.
- `AGENTS.md` explicitly forbids autonomous renewal.
- `README.md` identifies the project as synthetic-data-only.

### Completion requirements

- [ ] `make lint` passes.
- [ ] `make typecheck` passes.
- [ ] `make test` passes.
- [ ] `make build` passes.
- [ ] API returns HTTP 200 from `/health`.
- [ ] Frontend displays the product thesis.
- [ ] No AWS or database credentials are required for tests.
- [ ] GitHub Actions are present.

### Automated testing

```bash
make lint
make typecheck
make test
make build
```

### Manual steps for you

1. Create the GitHub repository during the submission period.
2. Confirm the repository creation date is documented.
3. Choose MIT or Apache 2.0 as the license; MIT is recommended.
4. Push the initial branch.
5. Open the first PR.
6. Verify the repository is private during early development only if desired; it must be public before submission.

### Manual verification

- Open the frontend.
- Confirm the placeholder title and thesis are correct.
- Confirm no keys are visible in git history.
- Confirm CI runs on the PR.

### Exit criteria

Do not begin PR-01 until all local and CI checks pass.

---

## PR-01 — Deterministic Domain Lifecycle and Configurable TTL Engine

### Branch

```text
pr-01-domain-lifecycle
```

### Goal

Implement the complete lifecycle and TTL logic as pure deterministic code before adding persistence.

### Depends on

PR-00.

### Estimated focused effort

6–9 hours.

### Codex request

```text
Implement PR-01: Deterministic Domain Lifecycle and Configurable TTL Engine.

Create pure domain models and services for:
- alert-tuning statuses;
- justification statuses;
- renewal-review statuses;
- configurable TTL;
- maximum TTL policy;
- warning windows;
- effective-valid-until calculation;
- immutable justification versions;
- lifecycle transition validation;
- review decisions;
- injectable clock.

The agent must not approve, renew, or remove tuning authority.

Implement table-driven unit tests covering:
- active tuning before expiration;
- expiring-soon threshold;
- expired justification;
- evidence expiration earlier than justification expiration;
- reviewer-selected shorter TTL;
- TTL above maximum without override reason;
- TTL above maximum with override reason;
- approval;
- approval with scope change;
- rejection;
- request more evidence;
- invalid lifecycle transition;
- expired justification cannot authorize tuning.

Do not add database code or API endpoints.

Return the required checkpoint report.
```

### Core domain functions

Codex should implement functions similar to:

```python
calculate_effective_valid_until(...)
evaluate_tuning_authority(...)
validate_ttl_selection(...)
transition_tuning(...)
transition_review(...)
build_superseding_justification(...)
```

### Completion requirements

- [ ] All lifecycle decisions are deterministic.
- [ ] No LLM calls exist in domain code.
- [ ] Injectable clock supports advancing demo time.
- [ ] Historical justification objects are immutable.
- [ ] Invalid transitions raise explicit domain exceptions.
- [ ] Structured reason codes are returned.
- [ ] 100% of domain-state transitions are unit tested.

### Automated testing

```bash
pytest apps/api/tests/unit/domain -q
mypy apps/api/trustttl/domain
ruff check apps/api/trustttl/domain
```

### Manual steps for you

None.

### Manual verification

Run a CLI or test demonstration:

1. Create a tuning valid for 30 days.
2. Evaluate it on day 10.
3. Confirm it is active.
4. Advance clock to day 31.
5. Confirm the justification is rejected.
6. Confirm the output includes a reason code such as `JUSTIFICATION_EXPIRED`.

### Exit criteria

The same justification must be trusted before expiration and blocked afterward.

---

## PR-02 — CockroachDB Preflight, Schema, Migrations, and Vector Proof

### Branch

```text
pr-02-cockroachdb-persistence
```

### Goal

Connect to CockroachDB Cloud, create the schema, prove vector storage and retrieval, and implement repositories.

### Depends on

PR-01.

### Estimated focused effort

7–11 hours.

### Codex request

```text
Implement PR-02: CockroachDB Preflight, Schema, Migrations, and Vector Proof.

Use CockroachDB Cloud as the persistence layer.

Implement:
- SQLAlchemy models;
- Alembic migrations;
- tables for alert_tunings, justifications, evidence_documents, justification_evidence, renewal_reviews, audit_events, and notifications;
- VECTOR(1024) evidence embedding column;
- distributed vector index using current official CockroachDB syntax;
- repository interfaces and CockroachDB implementations;
- transactional unit of work;
- optimistic version column;
- append-only audit-event repository;
- a preflight script that inserts and retrieves one 1024-dimensional vector.

Do not add Bedrock calls yet. Use a deterministic fake vector for the proof.

The preflight must never print the database password.

Return the required checkpoint report and stop if credentials are missing.
```

### Required database constraints

- Current justification must belong to its tuning.
- Historical justifications may not be updated through normal repository methods.
- Review version must increment on mutation.
- Audit records are append-only.
- Evidence hashes should be unique where appropriate.
- Foreign keys should preserve the decision chain.
- Indexes should support:
  - expiring tuning lookup;
  - review queue lookup;
  - detection ID lookup;
  - evidence recency;
  - vector similarity.

### Completion requirements

- [ ] Migrations apply to a clean database.
- [ ] Migrations can be rolled back in local development where supported.
- [ ] One vector can be inserted and queried.
- [ ] Repository integration tests pass.
- [ ] Optimistic concurrency is represented.
- [ ] No credentials are logged.
- [ ] CockroachDB is the only operational database.

### Automated testing

```bash
alembic upgrade head
pytest apps/api/tests/integration/db -q
python scripts/vector_preflight.py
```

### Manual steps for you

1. Create a CockroachDB Cloud account.
2. Create a free/basic cluster.
3. Create a database user with only required permissions.
4. Copy the connection string into your local `.env`.
5. Install and authenticate `ccloud`.
6. Confirm the selected cluster and database.
7. Run the vector preflight script.
8. Save a screenshot of:
   - cluster overview;
   - vector index;
   - successful preflight output without secrets.

### Manual verification

- Query the tables in CockroachDB.
- Confirm the vector column is 1,024 dimensions.
- Confirm a similarity query returns the seeded record.
- Confirm no secrets appear in shell history or screenshots.

### Exit criteria

Do not continue until real CockroachDB vector storage and retrieval work.

---

## PR-03 — Truth-First Synthetic Dataset and Evidence Storage Abstraction

### Branch

```text
pr-03-truth-first-dataset
```

### Goal

Create a reproducible, realistic phishing-tuning dataset driven by truth records.

### Depends on

PR-02.

### Estimated focused effort

6–9 hours.

### Codex request

```text
Implement PR-03: Truth-First Synthetic Dataset and Evidence Storage Abstraction.

Create YAML or JSON truth specifications for five scenarios:
A. Newer evidence supports renewal.
B. Newer evidence requires changed scope.
C. No newer evidence exists and the reviewer rejects renewal.
D. Vector-only memory would reuse expired precedent.
E. Two reviewers create a stale-version conflict.

Generate:
- alert-tuning records;
- initial justifications;
- synthetic authorization documents;
- campaign memos;
- evidence metadata;
- expected review outcomes;
- expected TTLs;
- expected state transitions.

Implement:
- deterministic fixture generation using a fixed seed;
- local filesystem evidence store;
- S3 evidence-store interface;
- seed and reset scripts;
- content hashing;
- metadata validation.

Use only synthetic data. Do not add Bedrock calls yet.

Return the required checkpoint report.
```

### Dataset minimum

- 3 active tunings.
- 3 initial justifications.
- 6–10 evidence documents.
- 3 renewal-review outcomes.
- 1 expired false-positive precedent.
- 1 concurrency scenario.
- 1 scope-change scenario.
- 1 no-new-evidence scenario.

### Completion requirements

- [ ] Dataset generation is reproducible.
- [ ] Truth records define expected behavior.
- [ ] Rendered documents remain consistent with truth.
- [ ] Reset script restores a known demo state.
- [ ] Evidence storage can switch between local and S3 implementations.
- [ ] No real company, employee, client, or SOC data is used.

### Automated testing

```bash
pytest apps/api/tests/unit/data -q
python scripts/seed_demo.py --dry-run
python scripts/reset_demo.py --dry-run
```

### Manual steps for you

1. Review all synthetic documents.
2. Rewrite any fields that do not resemble real SOC language.
3. Remove any accidental references to your employer or real systems.
4. Approve the final names of the three demo tunings.
5. Decide whether the synthetic company should be named or anonymous.

### Manual verification

Review the generated documents and confirm:

- Dates are internally consistent.
- New evidence is actually newer.
- Scope-change documents clearly change campaign ID or sender domain.
- The no-evidence scenario contains no hidden newer evidence.
- The vector-only case is semantically similar but invalid by TTL.

### Exit criteria

The demo scenarios must be understandable without explaining implementation details.

---

## PR-04 — Bedrock Embeddings and Structured Evidence Comparison

### Branch

```text
pr-04-bedrock-evidence
```

### Goal

Integrate Amazon Bedrock for embeddings and structured evidence comparison while preserving deterministic safety boundaries.

### Depends on

PR-03.

### Estimated focused effort

7–12 hours.

### Codex request

```text
Implement PR-04: Bedrock Embeddings and Structured Evidence Comparison.

Implement provider interfaces and real Bedrock providers for:
- Titan Text Embeddings V2;
- evidence comparison;
- reviewer-facing narrative generation.

Requirements:
- embeddings must be 1024 dimensions;
- model output must use a strict Pydantic schema;
- model output must be treated as untrusted;
- dates and document IDs must be verified deterministically;
- recommended TTL must be clamped to policy;
- scope expansion must always require human approval;
- malformed output must produce MANUAL_REVIEW_REQUIRED;
- fake deterministic providers remain the default for automated tests.

Implement retry limits and timeouts.
Do not create renewal reviews yet.

Return the required checkpoint report.
```

### Required structured response

```json
{
  "recommendation": "APPROVE_WITH_CHANGES",
  "candidate_evidence_id": "uuid",
  "supports_current_justification": true,
  "contradicts_current_justification": false,
  "scope_changed": true,
  "proposed_scope_conditions": {},
  "recommended_ttl_days": 90,
  "reason_codes": [
    "NEWER_SUPPORTING_EVIDENCE",
    "SCOPE_CHANGED"
  ],
  "summary": "..."
}
```

### Completion requirements

- [ ] Titan produces exactly 1,024 dimensions.
- [ ] Model response is schema validated.
- [ ] Unknown evidence IDs are rejected.
- [ ] False “newer evidence” claims are rejected by date validation.
- [ ] Scope changes cannot auto-apply.
- [ ] Malformed output fails closed.
- [ ] Tests use fake providers.
- [ ] Real-provider smoke test is available but not part of normal CI.

### Automated testing

```bash
pytest apps/api/tests/unit/bedrock -q
pytest apps/api/tests/contract -q
python scripts/bedrock_smoke_test.py
```

### Manual steps for you

1. Confirm your AWS account and region.
2. Enable or request access to the chosen Bedrock text model.
3. Confirm Titan Text Embeddings V2 is available.
4. Configure local AWS credentials.
5. Run the smoke test.
6. Inspect cost and token usage.
7. Set AWS budget alerts at $10 and $20.
8. Select the final Bedrock text model ID.

### Manual verification

- Confirm one evidence document receives a 1,024-dimensional embedding.
- Confirm the scope-change scenario produces `APPROVE_WITH_CHANGES`.
- Confirm no-evidence does not fabricate a candidate.
- Confirm malformed fake output produces manual-review fallback.

### Exit criteria

Bedrock can enrich recommendations but cannot decide reviewer outcomes.

---

## PR-05 — Hybrid Evidence Retrieval and Ranking

### Branch

```text
pr-05-evidence-retrieval
```

### Goal

Build the CockroachDB-based retrieval pipeline that combines structured filters, recency, vector search, and source authority.

### Depends on

PR-04.

### Estimated focused effort

6–10 hours.

### Codex request

```text
Implement PR-05: Hybrid Evidence Retrieval and Ranking.

Build the evidence-search service.

Search sequence:
1. Filter by detection ID where available.
2. Filter by alert family.
3. Require collected_at later than the current justification or current evidence.
4. Evaluate structured scope compatibility.
5. Run CockroachDB vector search.
6. Rank using semantic similarity, recency, source authority, scope match, and contradiction penalty.
7. Return top candidates with structured scoring details.

Do not use vector similarity as proof that evidence is valid.
Do not create human review records yet.

Add evaluation fixtures for:
- newer supporting evidence;
- changed scope;
- no newer evidence;
- semantically similar but expired precedent;
- lower-authority conflicting evidence.

Return the required checkpoint report.
```

### Suggested score

```text
total_score =
0.40 * semantic_similarity +
0.25 * recency_score +
0.20 * scope_match +
0.15 * source_authority -
contradiction_penalty
```

This formula may be adjusted, but it must be documented.

### Completion requirements

- [ ] Structured filters run before or alongside vector retrieval.
- [ ] Evidence older than the current justification is not treated as newer.
- [ ] No-evidence case returns an explicit empty result.
- [ ] Ranking explains each component.
- [ ] Vector-only baseline is available separately.
- [ ] Retrieval is deterministic with fake embeddings.

### Automated testing

```bash
pytest apps/api/tests/unit/retrieval -q
pytest apps/api/tests/integration/retrieval -q
python evals/retrieval_report.py
```

### Manual steps for you

1. Review the top-five results for each scenario.
2. Decide whether source-authority levels make sense.
3. Approve the similarity threshold.
4. Approve the candidate count shown to reviewers.

### Manual verification

Inspect scenario outputs and confirm:

- Scenario A ranks the new authorization first.
- Scenario B ranks the changed-scope document first.
- Scenario C returns no newer evidence.
- Scenario D retrieves the prior justification but labels it invalid.
- Low-authority evidence does not outrank authoritative evidence without a strong reason.

### Exit criteria

Retrieval output must be explainable to a judge in one screen.

---

## PR-06 — Renewal Sweep, Expiration Detection, and Review Creation

### Branch

```text
pr-06-renewal-sweep
```

### Goal

Implement the scheduled process that identifies expiring justifications, searches for evidence, and creates human review requests.

### Depends on

PR-05.

### Estimated focused effort

7–11 hours.

### Codex request

```text
Implement PR-06: Renewal Sweep, Expiration Detection, and Review Creation.

Implement:
- renewal sweep application service;
- expiring-justification query;
- warning-window logic;
- idempotency;
- evidence search invocation;
- Bedrock comparison invocation;
- renewal-review creation;
- in-app notification creation;
- audit events;
- manual CLI runner;
- EventBridge-compatible Lambda handler.

Rules:
- running the sweep twice must not create duplicate active reviews;
- expired justification must not continue authorizing tuning;
- no renewal may occur automatically;
- all reviews must include current justification, search status, recommendation, due date, and correlation ID;
- failures must create observable audit/log records without changing tuning authority.

Return the required checkpoint report.
```

### Completion requirements

- [ ] Warning-window query works.
- [ ] Sweep is idempotent.
- [ ] New evidence creates a review.
- [ ] No evidence creates a review showing the old justification.
- [ ] Every review has a due date.
- [ ] Every review has a human decision status.
- [ ] Sweep errors do not silently renew anything.
- [ ] Expired state is enforced synchronously.

### Automated testing

```bash
pytest apps/api/tests/unit/workers/test_renewal_sweep.py -q
pytest apps/api/tests/integration/test_renewal_sweep.py -q
python scripts/run_sweep.py --demo
python scripts/run_sweep.py --demo
```

The second run must not duplicate reviews.

### Manual steps for you

None.

### Manual verification

1. Reset the demo.
2. Advance time into the warning window.
3. Run the sweep.
4. Confirm three reviews are created:
   - new evidence;
   - changed scope;
   - no evidence.
5. Run the sweep again.
6. Confirm no duplicates.

### Exit criteria

The review queue must be populated without a human manually searching for evidence.

---

## PR-07 — Human Decision Transactions, Supersession, and Removal

### Branch

```text
pr-07-human-decisions
```

### Goal

Implement the human approval boundary and transactional decision logic.

### Depends on

PR-06.

### Estimated focused effort

8–13 hours.

### Codex request

```text
Implement PR-07: Human Decision Transactions, Supersession, and Removal.

Implement human review decisions:
- APPROVED;
- APPROVED_WITH_CHANGES;
- REJECTED;
- MORE_EVIDENCE_REQUIRED.

Implement one atomic CockroachDB transaction that:
- verifies the review is still open;
- verifies expected_version;
- validates the human actor;
- validates selected TTL;
- validates scope changes;
- creates a new immutable justification when approved;
- links evidence;
- supersedes the old justification;
- updates current_justification_id;
- updates tuning status;
- completes the review;
- appends audit events.

For rejection:
- move tuning to REMOVAL_PENDING;
- create removal-request audit event.

Implement a simulated removal worker that moves REMOVAL_PENDING to REMOVED.

Implement optimistic concurrency:
- two reviewers cannot complete the same review;
- stale expected_version must be rejected;
- record an audit event for stale conflict where possible.

Do not add UI in this PR.

Return the required checkpoint report.
```

### Required transaction invariants

- No partially completed approvals.
- Old justifications are never overwritten.
- Reviewer ID is required.
- New TTL is calculated from the decision timestamp.
- Scope change requires a comment.
- TTL override requires a reason.
- Reject requires a comment.
- Review completion and tuning update happen atomically.

### Completion requirements

- [ ] Approve creates a new justification.
- [ ] Approve with changes updates scope and creates a new justification.
- [ ] Reject moves tuning to `REMOVAL_PENDING`.
- [ ] Removal worker sets `REMOVED`.
- [ ] More evidence leaves the review unresolved.
- [ ] Stale review version is rejected.
- [ ] Rollback occurs on any transaction failure.
- [ ] Audit trail captures before/after values.

### Automated testing

```bash
pytest apps/api/tests/unit/decisions -q
pytest apps/api/tests/integration/test_decision_transaction.py -q
pytest apps/api/tests/integration/test_concurrency.py -q
```

### Manual steps for you

None.

### Manual verification

Use API or CLI calls to perform:

1. Scenario A: approve with 90-day TTL.
2. Scenario B: approve with changed scope and 60-day TTL.
3. Scenario C: reject and run simulated removal.
4. Scenario E: submit two reviewer decisions and confirm the second stale request fails.

### Exit criteria

No state change may bypass the human decision transaction.

---

## PR-08 — FastAPI Contracts and Application Services

### Branch

```text
pr-08-api-contracts
```

### Goal

Expose the complete workflow through stable API endpoints.

### Depends on

PR-07.

### Estimated focused effort

5–8 hours.

### Codex request

```text
Implement PR-08: FastAPI Contracts and Application Services.

Add API endpoints for:
- create tuning;
- list tunings;
- get tuning detail;
- upload or register evidence;
- list review queue;
- get review detail;
- manually run renewal search;
- complete review;
- list audit events;
- advance demo clock;
- reset demo;
- run removal worker;
- health and readiness.

Use Pydantic request and response schemas.
Return structured error codes.
Use idempotency keys for mutation endpoints.
Require a demo human actor for reviewer decisions.
Disable demo endpoints unless DEMO_MODE=true.

Generate OpenAPI documentation and contract tests.

Return the required checkpoint report.
```

### Completion requirements

- [ ] API maps domain errors to meaningful status codes.
- [ ] Review decisions require a human actor.
- [ ] Demo endpoints are environment gated.
- [ ] OpenAPI schema is valid.
- [ ] Idempotency works.
- [ ] Pagination exists for audit events and review lists.
- [ ] No secrets appear in responses.

### Automated testing

```bash
pytest apps/api/tests/contract -q
pytest apps/api/tests/integration/api -q
python scripts/export_openapi.py
```

### Manual steps for you

Review the OpenAPI UI and approve endpoint names before frontend implementation.

### Manual verification

Use Swagger or an API client to complete all three primary scenarios.

### Exit criteria

Every P0 workflow must be executable without direct database access.

---

## PR-09 — Human Review Workbench Frontend

### Branch

```text
pr-09-review-workbench
```

### Goal

Build the human-in-the-loop interface.

### Depends on

PR-08.

### Estimated focused effort

10–16 hours.

### Codex request

```text
Implement PR-09: Human Review Workbench Frontend.

Build:
- dashboard;
- active tuning list;
- expiring-soon list;
- pending-review queue;
- tuning detail;
- review detail;
- evidence comparison;
- current-versus-proposed scope comparison;
- configurable TTL selector;
- approve action;
- approve-with-changes action;
- reject-and-remove action;
- request-more-evidence action;
- audit timeline;
- loading, empty, error, and stale-version conflict states.

Review detail must use a three-column design:
1. current tuning and justification;
2. old/new evidence comparison;
3. human decision controls.

A human must visibly choose the final TTL.

Do not add decorative complexity that weakens the workflow.

Add frontend unit tests and browser-flow tests using mocked API responses.

Return the required checkpoint report.
```

### Required pages

- `/`
- `/tunings`
- `/tunings/:id`
- `/reviews`
- `/reviews/:id`
- `/demo`

### Completion requirements

- [ ] Reviewer can see why the review exists.
- [ ] Reviewer can see current expiration.
- [ ] Reviewer can see newer evidence or “no newer evidence.”
- [ ] Reviewer chooses final TTL.
- [ ] Scope changes are visible.
- [ ] Reject clearly explains tuning removal.
- [ ] Audit timeline is understandable.
- [ ] Stale-version conflict shows a refresh message.
- [ ] No decision is hidden behind ambiguous controls.

### Automated testing

```bash
npm test
npm run typecheck
npm run lint
npm run build
npm run test:e2e
```

### Manual steps for you

1. Review wording as a SOC analyst.
2. Confirm the approve/reject labels feel operationally realistic.
3. Confirm no screen implies autonomous approval.
4. Decide whether `REMOVAL_PENDING` should be called:
   - Removal pending;
   - Tuning removal required;
   - Disablement pending.
5. Approve the final visual hierarchy.

### Manual verification

Complete all three scenarios from the UI.

### Exit criteria

The full workflow must be usable by a reviewer without reading the README.

---

## PR-10 — Demo Clock, Reset Controls, and Polished Scenarios

### Branch

```text
pr-10-demo-scenarios
```

### Goal

Make the core memory lifecycle demonstrable in under three minutes.

### Depends on

PR-09.

### Estimated focused effort

5–8 hours.

### Codex request

```text
Implement PR-10: Demo Clock, Reset Controls, and Polished Scenarios.

Add a demo control panel that supports:
- reset all demo state;
- advance time;
- run renewal sweep;
- insert newer evidence;
- remove newer evidence;
- run removal worker;
- open predefined scenario links.

Create polished scenario presets:
A. newer evidence, approve renewal;
B. changed scope, approve with changes;
C. no newer evidence, reject and remove;
D. vector-only unsafe reuse comparison.

The demo reset must be deterministic and safe.
Demo controls must be disabled outside DEMO_MODE.

Add a script that verifies the expected state after each scenario.

Return the required checkpoint report.
```

### Completion requirements

- [ ] Demo reset completes reliably.
- [ ] Clock advancement changes state predictably.
- [ ] All scenarios begin from known conditions.
- [ ] Demo controls do not exist in production mode.
- [ ] A script verifies final state.
- [ ] Scenario D clearly shows why vector memory alone is unsafe.

### Automated testing

```bash
pytest apps/api/tests/integration/test_demo_scenarios.py -q
npm run test:e2e -- demo
python scripts/verify_demo_scenarios.py
```

### Manual steps for you

1. Rehearse the demo.
2. Time each scenario.
3. Choose the two scenarios that will appear in the video.
4. Ensure the main wow moment lands by 1:30.
5. Confirm the full video can remain below 2:40.

### Manual verification

Run the exact planned video sequence without developer tools or direct SQL.

### Exit criteria

A judge must be able to understand the product from the public demo alone.

---

## PR-11 — AWS Deployment, S3, Lambda, and EventBridge

### Branch

```text
pr-11-aws-deployment
```

### Goal

Deploy the working application to AWS with low-cost serverless infrastructure.

### Depends on

PR-10.

### Estimated focused effort

8–14 hours.

### Codex request

```text
Implement PR-11: AWS Deployment, S3, Lambda, and EventBridge.

Use AWS SAM.

Deploy:
- API Lambda;
- public Lambda Function URL;
- renewal-sweep Lambda;
- removal-worker Lambda or shared worker handler;
- S3 evidence bucket;
- EventBridge Scheduler rule;
- CloudWatch log groups with limited retention;
- least-privilege IAM;
- environment variables;
- CORS configuration.

Requirements:
- no NAT Gateway;
- no Application Load Balancer;
- no public-write S3 bucket;
- no secrets in template or repository;
- budget-safe defaults;
- teardown script;
- demo endpoints available only in the demo stack;
- schedule may be low frequency for the demo.

Add deployment and smoke-test scripts.

Return the required checkpoint report and stop for manual deployment.
```

### Completion requirements

- [ ] SAM validates.
- [ ] Infrastructure templates pass linting.
- [ ] Public URL returns the application.
- [ ] CockroachDB connection works from Lambda.
- [ ] Bedrock calls work from Lambda.
- [ ] S3 evidence retrieval works.
- [ ] EventBridge invokes the sweep.
- [ ] CloudWatch logs do not expose secrets.
- [ ] Teardown instructions work.
- [ ] Monthly estimated cost remains low.

### Automated testing

```bash
sam validate
sam build
cfn-lint infra/template.yaml
python scripts/deployment_smoke_test.py --local
```

### Manual steps for you

1. Confirm AWS CLI identity.
2. Select the region.
3. Create or select an S3 deployment bucket if needed.
4. Deploy the SAM stack.
5. Supply environment variables through a secure method.
6. Confirm Bedrock IAM permissions.
7. Confirm CockroachDB network access.
8. Run the remote smoke test.
9. Set AWS budget alerts.
10. Save the public demo URL.
11. Record infrastructure screenshots for the README.

### Manual verification

From a fresh browser:

- Open the public URL.
- Reset the demo.
- Run the sweep.
- Approve one renewal.
- Reject one renewal.
- Refresh and confirm state persists.
- Confirm CloudWatch captured logs.
- Confirm no secrets are present.

### Exit criteria

The entire workflow must work through the public AWS URL.

---

## PR-12 — `ccloud`, Managed MCP, Audit Inspector, and Sponsor Proof

### Branch

```text
pr-12-sponsor-integrations
```

### Goal

Make the required CockroachDB sponsor integrations explicit, meaningful, and easy for judges to verify.

### Depends on

PR-11.

### Estimated focused effort

5–9 hours.

### Codex request

```text
Implement PR-12: ccloud, Managed MCP, Audit Inspector, and Sponsor Proof.

Add:
- documented ccloud installation and authentication;
- safe ccloud scripts using JSON output;
- cluster inspection commands;
- backup or operational inspection command where available;
- read-only Managed MCP configuration documentation;
- recommended MCP audit questions;
- SQL views or read-only query helpers for audit explanation;
- sponsor-integration section in README;
- scripts that verify the vector index and selected cluster;
- screenshots checklist.

Do not commit access tokens or MCP credentials.

The MCP inspector must answer operational questions such as:
- why was tuning A renewed?
- why was tuning B removed?
- which reviews are pending?
- which justifications expire within 14 days?
- which evidence is stale?

Return the required checkpoint report.
```

### Completion requirements

- [ ] At least two qualifying CockroachDB tools are meaningful.
- [ ] `ccloud` is used for real cluster operations or inspection.
- [ ] Managed MCP is read-only.
- [ ] MCP answers derive from the same lifecycle database.
- [ ] Vector index usage is documented.
- [ ] README explains exactly what each tool does.
- [ ] No sponsor integration is merely initialized.

### Automated testing

```bash
bash infra/scripts/verify_ccloud.sh
python scripts/verify_vector_index.py
pytest apps/api/tests/integration/test_audit_views.py -q
```

### Manual steps for you

1. Authenticate `ccloud`.
2. Run the documented commands.
3. Configure the CockroachDB Managed MCP endpoint in Codex, Claude Code, Cursor, or VS Code.
4. Use read-only credentials.
5. Ask the recommended audit questions.
6. Capture a clean screenshot or short video segment.
7. Verify no credentials are visible.

### Manual verification

Ask:

> Why was the first tuning renewed while the second tuning was removed?

The response should identify:

- active or expired justification;
- new evidence or absence of evidence;
- reviewer decision;
- selected TTL;
- scope changes;
- audit-event timestamps.

### Exit criteria

A judge must be able to see that CockroachDB is the operational and semantic memory layer.

---

## PR-13 — Evaluation Harness and Vector-Only Baseline

### Branch

```text
pr-13-evaluation
```

### Goal

Measure whether the lifecycle system improves safety over simpler memory approaches.

### Depends on

PR-12.

### Estimated focused effort

6–10 hours.

### Codex request

```text
Implement PR-13: Evaluation Harness and Vector-Only Baseline.

Implement three modes:
1. no memory;
2. vector-only memory;
3. TrustTTL validity-aware human-in-the-loop memory.

Measure:
- unsafe precedent reuse rate;
- invalid justification rejection rate;
- valid renewal acceptance rate;
- scope-change detection rate;
- audit completeness;
- narrative/policy contradiction rate;
- renewal-search latency;
- concurrent conflict detection rate.

Use truth fixtures.
Produce:
- JSON results;
- Markdown report;
- concise README table;
- reproducible command;
- failure analysis.

Do not fabricate performance claims.
Return measured results only.

Return the required checkpoint report.
```

### Required metric definitions

```text
Unsafe Precedent Reuse Rate =
invalid precedents applied /
invalid precedents retrieved
```

```text
Audit Completeness =
state transitions with required audit event /
all state transitions
```

### Completion requirements

- [ ] Baselines use the same fixtures.
- [ ] TrustTTL blocks expired precedent.
- [ ] Vector-only mode demonstrates unsafe reuse on scenario D.
- [ ] All reported metrics are reproducible.
- [ ] Failures are included.
- [ ] No marketing claim exceeds measured evidence.

### Automated testing

```bash
python -m evals.run_all
pytest evals/tests -q
```

### Manual steps for you

1. Review the evaluation table.
2. Confirm claims are fair.
3. Remove any metric that is confusing or weak.
4. Select three metrics for the demo video.
5. Approve the final README wording.

### Manual verification

Rerun the full evaluation from a clean seed and confirm identical expected outcomes.

### Exit criteria

The project must prove why ordinary vector memory is not sufficient.

---

## PR-14 — Security Hardening, Threat Model, and Failure Handling

### Branch

```text
pr-14-security-hardening
```

### Goal

Improve production-readiness without expanding product scope.

### Depends on

PR-13.

### Estimated focused effort

5–8 hours.

### Codex request

```text
Implement PR-14: Security Hardening, Threat Model, and Failure Handling.

Add:
- threat model;
- structured security assumptions;
- least-privilege IAM review;
- secret scanning;
- dependency scanning;
- log redaction;
- model-output validation;
- idempotency verification;
- concurrency verification;
- database retry strategy;
- fail-closed behavior;
- S3 access review;
- health and readiness separation;
- rate limiting or simple demo-abuse control where practical;
- CloudWatch metrics for review creation, approvals, rejections, stale conflicts, and failures.

Do not add enterprise authentication.
Use a clearly labeled demo identity.

Return the required checkpoint report.
```

### Threats to cover

- Prompt injection in uploaded evidence.
- Malicious or stale evidence.
- Model hallucinating a newer date.
- Reviewer race condition.
- Duplicate scheduler invocation.
- Expired justification still authorizing tuning.
- Secret leakage.
- Public demo abuse.
- Evidence tampering.
- Audit-log incompleteness.

### Completion requirements

- [ ] Model output is untrusted.
- [ ] Evidence is hashed.
- [ ] Audit events are append-only.
- [ ] Idempotency is tested.
- [ ] Concurrency conflicts are tested.
- [ ] Secrets are scanned.
- [ ] Logs redact sensitive configuration.
- [ ] Threat model maps mitigations to architecture.
- [ ] System fails closed.

### Automated testing

```bash
make security
pytest apps/api/tests/security -q
```

### Manual steps for you

1. Review IAM policies in AWS.
2. Confirm there are no wildcard permissions unless justified.
3. Run GitHub secret scanning.
4. Review public demo abuse controls.
5. Confirm all data is synthetic.

### Manual verification

Attempt:

- duplicate review completion;
- invalid TTL override;
- malformed Bedrock response;
- stale evidence pretending to be new;
- missing reviewer identity;
- disabled demo endpoint in non-demo mode.

All must fail safely.

### Exit criteria

Production-readiness claims must be defensible in the README and video.

---

## PR-15 — Documentation, Devpost Draft, and Demo Video Package

### Branch

```text
pr-15-submission-package
```

### Goal

Prepare the complete public submission.

### Depends on

PR-14.

### Estimated focused effort

7–12 hours.

### Codex request

```text
Implement PR-15: Documentation, Devpost Draft, and Demo Video Package.

Finalize:
- README;
- MIT license;
- AI_USAGE.md;
- architecture diagram;
- data-model documentation;
- threat model;
- evaluation report;
- local setup;
- AWS deployment setup;
- demo reset instructions;
- synthetic-data disclosure;
- sponsor integration details;
- screenshots checklist;
- public demo test instructions;
- Devpost submission draft;
- video script under 2 minutes 40 seconds;
- submission verification script.

The README must clearly explain:
- the problem;
- the human approval boundary;
- configurable TTL;
- evidence search;
- renewal and removal paths;
- CockroachDB tools;
- AWS services;
- evaluation results;
- limitations;
- roadmap.

Return the required checkpoint report.
```

### Required README sections

1. Problem.
2. Solution.
3. Human-in-the-loop boundary.
4. Demo workflow.
5. Architecture.
6. CockroachDB usage.
7. AWS usage.
8. Data model.
9. Configurable TTL.
10. Evaluation.
11. Security.
12. Local setup.
13. Deployment.
14. Demo reset.
15. Limitations.
16. AI-assisted development disclosure.
17. License.

### Completion requirements

- [ ] Public repository is understandable.
- [ ] License is visible.
- [ ] Setup instructions are complete.
- [ ] Demo link placeholder is replaced.
- [ ] Architecture diagram is included.
- [ ] AI tool usage is disclosed.
- [ ] Preexisting work disclosure is drafted.
- [ ] Start date is documented.
- [ ] Video script is under 2:40.
- [ ] Demo shows CockroachDB memory at work.

### Automated testing

```bash
python scripts/verify_submission.py
markdownlint README.md docs
make ci
```

### Manual steps for you

1. Make the repository public.
2. Confirm the license appears in the GitHub About section.
3. Add project thumbnail.
4. Record the video.
5. Upload video publicly to YouTube or Vimeo.
6. Replace the video URL.
7. Test the public demo from an incognito browser.
8. Complete all Devpost fields.
9. Disclose Codex, Claude Code, or other AI tools used.
10. Disclose any starter templates or preexisting code.
11. Submit before the deadline.
12. Keep the demo online through the judging period.

### Manual verification

Have another person attempt:

- opening the demo;
- resetting it;
- completing one review;
- reading the README;
- understanding the project within three minutes.

### Exit criteria

The submission verification script passes and every Devpost-required URL is public.

---

## PR-16 — Final Freeze and Submission Verification

### Branch

```text
pr-16-final-freeze
```

### Goal

Freeze features and correct only submission-blocking issues.

### Depends on

PR-15.

### Estimated focused effort

3–6 hours.

### Codex request

```text
Implement PR-16: Final Freeze and Submission Verification.

Do not add features.

Perform:
- clean-clone setup test;
- clean database migration test;
- public demo smoke test;
- demo reset test;
- video-flow rehearsal checklist;
- dependency lock verification;
- broken-link scan;
- license verification;
- README command verification;
- public URL verification;
- evaluation rerun;
- final security scan.

Only fix:
- broken setup;
- failed tests;
- public demo defects;
- misleading documentation;
- submission blockers.

Return a final readiness report with PASS/FAIL for every requirement.
```

### Completion requirements

- [ ] Clean clone works.
- [ ] Public demo works.
- [ ] Demo reset works.
- [ ] All required scenarios work.
- [ ] Evaluation is reproducible.
- [ ] No secrets are present.
- [ ] Video is public and under three minutes.
- [ ] Repository is public and licensed.
- [ ] Devpost draft is complete.
- [ ] No new feature work remains.

### Automated testing

```bash
make ci
make security
python scripts/verify_submission.py
python scripts/verify_demo_scenarios.py
python -m evals.run_all
```

### Manual steps for you

1. Submit the project.
2. Open the submitted Devpost page.
3. Confirm every link.
4. Confirm the correct repository and video are attached.
5. Save screenshots of the final submission.
6. Avoid changes after the deadline unless explicitly permitted.

### Exit criteria

The Devpost submission status is successfully submitted.

---

# 11. Manual Account and Service Checklist

Complete these separately from Codex implementation.

## Devpost

- [ ] Join the hackathon.
- [ ] Confirm individual or team status.
- [ ] Record project start date.
- [ ] Review eligibility.
- [ ] Review official rules.
- [ ] Create project draft early.

## CockroachDB

- [ ] Create CockroachDB Cloud account.
- [ ] Create Basic/free cluster.
- [ ] Create database and least-privilege user.
- [ ] Install `ccloud`.
- [ ] Authenticate `ccloud`.
- [ ] Configure vector index.
- [ ] Configure read-only MCP.
- [ ] Store credentials securely.
- [ ] Capture sponsor-integration evidence.

## AWS

- [ ] Confirm AWS account.
- [ ] Confirm AWS CLI identity.
- [ ] Select region.
- [ ] Enable Bedrock model access.
- [ ] Confirm Titan embeddings.
- [ ] Create budget alerts.
- [ ] Deploy SAM stack.
- [ ] Confirm Lambda Function URL.
- [ ] Confirm EventBridge invocation.
- [ ] Confirm S3 privacy.
- [ ] Confirm CloudWatch logs.
- [ ] Retain teardown instructions.

## GitHub

- [ ] Repository created during submission period.
- [ ] License included.
- [ ] CI enabled.
- [ ] Secret scanning enabled.
- [ ] Repository public before submission.
- [ ] About section completed.
- [ ] Demo link added.
- [ ] Topics added.

## Video and submission

- [ ] Script under 2:40.
- [ ] Video under 3:00.
- [ ] CockroachDB memory visibly shown.
- [ ] AWS services mentioned.
- [ ] Human approval visible.
- [ ] Configurable TTL visible.
- [ ] Renewal and removal paths visible.
- [ ] Video public.
- [ ] Demo URL public.
- [ ] All disclosures complete.

---

# 12. Required Demo Scenarios

## Scenario 1 — renew with newer evidence

1. Show an active tuning.
2. Show current justification.
3. Show selected 90-day TTL.
4. Advance clock into warning window.
5. Run renewal sweep.
6. Show newer evidence.
7. Show agent recommendation.
8. Human approves.
9. Human selects a new TTL.
10. New justification supersedes old justification.
11. Audit timeline updates.

## Scenario 2 — changed scope

1. Current justification covers campaign Q3.
2. New document covers campaign Q4.
3. Sender domain changes.
4. Agent recommends approval with changes.
5. Human edits scope.
6. Human selects 60-day TTL.
7. New scope and justification are stored.
8. Historical state remains visible.

## Scenario 3 — no evidence, remove tuning

1. Tuning approaches expiration.
2. No newer evidence exists.
3. Old justification is shown.
4. Human rejects renewal.
5. Tuning moves to `REMOVAL_PENDING`.
6. Removal worker moves it to `REMOVED`.
7. Audit timeline explains why.

## Scenario 4 — vector-only baseline

1. Retrieve a semantically similar historical justification.
2. Show that vector-only memory would reuse it.
3. Show that it is expired.
4. TrustTTL blocks it.
5. Human review is required.

---

# 13. Recommended Three-Minute Video Script

## 0:00–0:20 — Problem

> SOC teams tune noisy alerts for legitimate reasons, but those reasons can outlive the evidence that justified them.

## 0:20–0:45 — Memory object

Show:

- tuning;
- justification;
- supporting evidence;
- configurable TTL;
- CockroachDB storage.

## 0:45–1:25 — Renewal with changed scope

- Advance time.
- Run renewal sweep.
- New evidence is found.
- Scope change is detected.
- Human approves with a 60-day TTL.
- New justification supersedes the old one.

## 1:25–1:55 — No evidence and removal

- Open another review.
- No new evidence exists.
- Human rejects.
- Tuning moves to removal pending.
- Simulated removal completes.

## 1:55–2:20 — Why vector-only memory is unsafe

- Show vector-only precedent reuse.
- Show expired justification.
- Show TrustTTL blocking it.

## 2:20–2:40 — CockroachDB and AWS

- CockroachDB vector plus transactional memory.
- Bedrock comparison.
- Lambda renewal sweep.
- S3 evidence.
- MCP audit explanation.

## Closing line

> The agent finds and recommends. The human renews authority. CockroachDB remembers the full decision lifecycle.

---

# 14. Testing Matrix

| Test area | Required method | Blocking |
|---|---|---:|
| Domain state machine | Unit tests | Yes |
| TTL policy | Unit tests | Yes |
| CockroachDB migrations | Integration tests | Yes |
| Vector retrieval | Integration tests | Yes |
| Bedrock schema validation | Contract tests | Yes |
| Renewal sweep | Unit + integration | Yes |
| Idempotency | Integration | Yes |
| Approval transaction | Integration | Yes |
| Concurrent review conflict | Integration | Yes |
| Frontend reviewer flow | E2E | Yes |
| Demo reset | Integration + E2E | Yes |
| AWS deployment | Remote smoke test | Yes |
| MCP inspector | Manual | Recommended |
| Evaluation baselines | Reproducible script | Yes |
| Security controls | Automated + manual | Yes |
| Clean-clone setup | Manual | Yes |
| Public demo | Manual | Yes |
| Video | Manual | Yes |

---

# 15. Definition of Done

The project is complete only when:

- [ ] A tuning has a configurable TTL.
- [ ] The current justification is stored in CockroachDB.
- [ ] Supporting documents are stored and embedded.
- [ ] Expiring justifications trigger a renewal review.
- [ ] Newer evidence is searched using CockroachDB vector retrieval.
- [ ] No-evidence cases display the old justification.
- [ ] A human chooses the final outcome.
- [ ] A human chooses the final TTL.
- [ ] Scope changes require human approval.
- [ ] Renewal creates a new immutable justification.
- [ ] Old justifications remain available.
- [ ] Rejection initiates removal.
- [ ] Removal is simulated and audited.
- [ ] Expired justification cannot authorize tuning.
- [ ] Concurrent stale decisions are rejected.
- [ ] Vector-only baseline demonstrates unsafe reuse.
- [ ] CockroachDB stores semantic and transactional memory.
- [ ] At least two CockroachDB tools are meaningful.
- [ ] AWS meaningfully powers the environment.
- [ ] Public demo works.
- [ ] Public repository is licensed.
- [ ] README is complete.
- [ ] Video is public and under three minutes.
- [ ] Devpost submission is complete.

---

# 16. First Prompt to Give Codex

```text
Read AGENTS.md and TRUSTTTL_CODEX_PR_IMPLEMENTATION_PLAN.md completely.

Begin PR-00 only.

Do not implement domain logic, CockroachDB, Bedrock, AWS deployment, or the review workflow yet.

Create the project foundation exactly as specified in PR-00.

Run every listed automated check.

Return the required PR checkpoint report and stop.
```

---

# 17. Final Scope Rule

At every stage, preserve this hierarchy:

1. Human approval boundary.
2. Configurable TTL.
3. Newer-evidence search.
4. Renewal and removal lifecycle.
5. CockroachDB semantic and transactional memory.
6. Reliable public demo.
7. Evaluation.
8. Documentation.
9. Optional enhancements.

When time is constrained, cut optional infrastructure and visual polish before weakening the human approval workflow.

# Build Status

## PR-00: Project Foundation and Codex Guardrails

Status: local checks passing

Scope:

- Repository guardrails and documentation skeleton.
- Backend and frontend scaffolding.
- Local lint, typecheck, test, and build commands.
- CI workflow.
- Fake provider interfaces.

Deferred:

- Domain lifecycle logic.
- CockroachDB persistence.
- Bedrock integration.
- AWS deployment.
- Renewal review workflow.

Latest local verification:

- `make lint`: pass.
- `make typecheck`: pass.
- `make test`: pass.
- `make build`: pass.
- `/health`: HTTP 200 with fake providers.
- Frontend placeholder: renders the product thesis.

## PR-01: Deterministic Domain Lifecycle and Configurable TTL Engine

Status: local checks passing

Scope:

- Pure domain enums and immutable models for tuning, justification, renewal review, actors, and evidence references.
- Deterministic TTL validation, warning-window evaluation, effective-valid-until calculation, lifecycle transitions, and human review decisions.
- Injectable demo clock with explicit advancement.
- Structured reason codes and explicit domain exceptions.

Deferred:

- Database repositories and migrations.
- API endpoints.
- Bedrock, CockroachDB, AWS, and review workflow orchestration.

Latest local verification:

- `pytest apps/api/tests/unit/domain -q`: pass.
- `mypy apps/api/trustttl/domain`: pass.
- `ruff check apps/api/trustttl/domain`: pass.
- `make lint`: pass.
- `make typecheck`: pass.
- `make test`: pass.
- `make build`: pass.

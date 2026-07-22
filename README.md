# TrustTTL

TrustTTL is a synthetic-data-only prototype for human-governed lifecycle management of SOC alert tuning.

Core thesis: every tuned alert needs a justification, every justification needs an expiration date, and only a human may renew the authority to keep the tuning active.

This repository is currently at PR-00: project foundation and guardrails. It includes a minimal FastAPI service, a minimal Vite React frontend, local tooling, CI, and fake provider interfaces. It does not yet implement domain lifecycle logic, CockroachDB persistence, Bedrock integration, AWS deployment, or the human review workflow.

## Human Approval Boundary

The system may eventually search for evidence and recommend renewal outcomes, but the agent must never renew or remove tuning authority without a human decision. A human reviewer must choose the final outcome and TTL.

## Synthetic Data Only

Do not add real SOC alerts, customer names, employee names, credentials, logs, or internal security data. Demo data must remain synthetic.

## Local Setup

Install Python and Node dependencies, then run the checks:

```bash
python3 -m pip install -e ".[dev]"
npm install
make ci
```

Run the API locally:

```bash
uvicorn trustttl.main:app --app-dir apps/api --reload
```

Run the frontend locally:

```bash
npm run dev
```

## Status

See `docs/build-status.md` for the current PR checkpoint status and `docs/decision-log.md` for project decisions.


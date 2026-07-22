# TrustTTL Codex Guardrails

## Mission

TrustTTL is a human-in-the-loop lifecycle system for SOC alert tuning. Every tuned alert must have a justification, every justification must have an expiration date, and only a human may renew the authority to keep tuning active.

## Non-Negotiable Boundary

Agent responsibilities:

- Discover evidence.
- Retrieve historical memory.
- Compare old and new documents.
- Identify scope changes.
- Recommend an outcome.
- Recommend a TTL.
- Explain reasoning.

Human responsibilities:

- Approve continued tuning.
- Select the final TTL.
- Approve scope modifications.
- Reject a justification.
- Authorize removal.
- Accept responsibility for the decision.

The agent must never autonomously renew, extend, approve, revoke, or remove tuning authority. Any implementation that bypasses this boundary is out of scope.

## Repository Rules

- Use synthetic data only.
- Never commit secrets, credentials, real SOC data, or customer-specific artifacts.
- Keep domain logic deterministic and isolated from LLM/provider calls.
- Keep fake providers as the default for automated tests.
- Do not implement CockroachDB, Bedrock, AWS deployment, or review workflows before their assigned PRs.
- Prefer small, scoped changes that match the active PR.


"""create CockroachDB memory schema

Revision ID: 202607220001
Revises:
Create Date: 2026-07-22 00:01:00.000000
"""

from collections.abc import Sequence

from alembic import op

revision: str = "202607220001"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS alert_tunings (
            id UUID PRIMARY KEY,
            detection_id STRING NOT NULL,
            alert_family STRING NOT NULL,
            title STRING NOT NULL,
            description STRING NOT NULL,
            tuning_type STRING NOT NULL,
            scope_conditions JSONB NOT NULL,
            status STRING NOT NULL,
            current_justification_id UUID NULL,
            tuning_valid_until TIMESTAMPTZ NOT NULL,
            maximum_ttl_days INT8 NOT NULL,
            warning_window_days INT8 NOT NULL,
            created_at TIMESTAMPTZ NOT NULL,
            updated_at TIMESTAMPTZ NOT NULL,
            version INT8 NOT NULL DEFAULT 1
        )
        """
    )
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS justifications (
            id UUID PRIMARY KEY,
            alert_tuning_id UUID NOT NULL REFERENCES alert_tunings (id) ON DELETE CASCADE,
            summary STRING NOT NULL,
            rationale STRING NOT NULL,
            valid_from TIMESTAMPTZ NOT NULL,
            valid_until TIMESTAMPTZ NOT NULL,
            selected_ttl_days INT8 NOT NULL,
            recommended_ttl_days INT8 NOT NULL,
            ttl_override_reason STRING NULL,
            approval_status STRING NOT NULL,
            created_by STRING NOT NULL,
            approved_by STRING NULL,
            supersedes_justification_id UUID NULL REFERENCES justifications (id),
            created_at TIMESTAMPTZ NOT NULL,
            CONSTRAINT uq_justifications_id_tuning UNIQUE (id, alert_tuning_id)
        )
        """
    )
    op.execute(
        """
        ALTER TABLE alert_tunings
        ADD CONSTRAINT IF NOT EXISTS fk_alert_tunings_current_justification
        FOREIGN KEY (current_justification_id, id)
        REFERENCES justifications (id, alert_tuning_id)
        """
    )
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS evidence_documents (
            id UUID PRIMARY KEY,
            title STRING NOT NULL,
            document_type STRING NOT NULL,
            content_text STRING NOT NULL,
            content_hash STRING NOT NULL UNIQUE,
            source_uri STRING NULL,
            source_authority STRING NOT NULL,
            collected_at TIMESTAMPTZ NOT NULL,
            fresh_until TIMESTAMPTZ NOT NULL,
            embedding VECTOR(1024) NOT NULL,
            metadata JSONB NOT NULL,
            created_at TIMESTAMPTZ NOT NULL
        )
        """
    )
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS justification_evidence (
            justification_id UUID NOT NULL REFERENCES justifications (id) ON DELETE CASCADE,
            evidence_document_id UUID NOT NULL REFERENCES evidence_documents (id) ON DELETE CASCADE,
            relationship STRING NOT NULL,
            relevance_score FLOAT8 NOT NULL,
            linked_at TIMESTAMPTZ NOT NULL,
            PRIMARY KEY (justification_id, evidence_document_id)
        )
        """
    )
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS renewal_reviews (
            id UUID PRIMARY KEY,
            alert_tuning_id UUID NOT NULL REFERENCES alert_tunings (id),
            current_justification_id UUID NOT NULL REFERENCES justifications (id),
            candidate_evidence_id UUID NULL REFERENCES evidence_documents (id),
            review_status STRING NOT NULL,
            evidence_search_status STRING NOT NULL,
            agent_recommendation JSONB NOT NULL,
            recommendation_reason_codes JSONB NOT NULL,
            recommended_ttl_days INT8 NULL,
            reviewer_selected_ttl_days INT8 NULL,
            proposed_scope_conditions JSONB NOT NULL,
            reviewer_comment STRING NULL,
            reviewer_id STRING NULL,
            requested_at TIMESTAMPTZ NOT NULL,
            due_at TIMESTAMPTZ NOT NULL,
            completed_at TIMESTAMPTZ NULL,
            version INT8 NOT NULL DEFAULT 1
        )
        """
    )
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS audit_events (
            id UUID PRIMARY KEY,
            aggregate_type STRING NOT NULL,
            aggregate_id UUID NOT NULL,
            event_type STRING NOT NULL,
            actor_type STRING NOT NULL,
            actor_id STRING NOT NULL,
            detail JSONB NOT NULL,
            occurred_at TIMESTAMPTZ NOT NULL,
            correlation_id STRING NOT NULL
        )
        """
    )
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS notifications (
            id UUID PRIMARY KEY,
            recipient STRING NOT NULL,
            subject STRING NOT NULL,
            body STRING NOT NULL,
            status STRING NOT NULL,
            created_at TIMESTAMPTZ NOT NULL
        )
        """
    )
    op.execute(
        "CREATE INDEX IF NOT EXISTS idx_alert_tunings_detection_id ON alert_tunings (detection_id)"
    )
    op.execute(
        "CREATE INDEX IF NOT EXISTS idx_alert_tunings_expiring ON alert_tunings (status, tuning_valid_until)"
    )
    op.execute(
        "CREATE INDEX IF NOT EXISTS idx_justifications_alert_tuning_id ON justifications (alert_tuning_id)"
    )
    op.execute(
        "CREATE INDEX IF NOT EXISTS idx_evidence_documents_collected_at ON evidence_documents (collected_at DESC)"
    )
    op.execute(
        "CREATE INDEX IF NOT EXISTS idx_evidence_documents_source_authority ON evidence_documents (source_authority)"
    )
    op.execute(
        "CREATE VECTOR INDEX IF NOT EXISTS idx_evidence_documents_embedding ON evidence_documents (embedding)"
    )
    op.execute(
        "CREATE INDEX IF NOT EXISTS idx_renewal_reviews_queue ON renewal_reviews (review_status, due_at)"
    )
    op.execute(
        "CREATE INDEX IF NOT EXISTS idx_renewal_reviews_alert_tuning_id ON renewal_reviews (alert_tuning_id)"
    )
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS idx_audit_events_aggregate
        ON audit_events (aggregate_type, aggregate_id, occurred_at)
        """
    )


def downgrade() -> None:
    op.execute("DROP TABLE IF EXISTS notifications")
    op.execute("DROP TABLE IF EXISTS audit_events")
    op.execute("DROP TABLE IF EXISTS renewal_reviews")
    op.execute("DROP TABLE IF EXISTS justification_evidence")
    op.execute("DROP TABLE IF EXISTS evidence_documents")
    op.execute("ALTER TABLE alert_tunings DROP CONSTRAINT IF EXISTS fk_alert_tunings_current_justification")
    op.execute("DROP TABLE IF EXISTS justifications")
    op.execute("DROP TABLE IF EXISTS alert_tunings")


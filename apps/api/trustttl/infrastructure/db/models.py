from datetime import datetime
from typing import Any
from uuid import UUID

from sqlalchemy import ForeignKey, ForeignKeyConstraint, Index, Integer, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

from trustttl.infrastructure.db.vector import VectorType


class Base(DeclarativeBase):
    pass


class AlertTuningRecord(Base):
    __tablename__ = "alert_tunings"

    id: Mapped[UUID] = mapped_column(primary_key=True)
    detection_id: Mapped[str] = mapped_column(nullable=False)
    alert_family: Mapped[str] = mapped_column(nullable=False)
    title: Mapped[str] = mapped_column(nullable=False)
    description: Mapped[str] = mapped_column(nullable=False)
    tuning_type: Mapped[str] = mapped_column(nullable=False)
    scope_conditions: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    status: Mapped[str] = mapped_column(nullable=False)
    current_justification_id: Mapped[UUID | None] = mapped_column(nullable=True)
    tuning_valid_until: Mapped[datetime] = mapped_column(nullable=False)
    maximum_ttl_days: Mapped[int] = mapped_column(Integer, nullable=False)
    warning_window_days: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(nullable=False)
    updated_at: Mapped[datetime] = mapped_column(nullable=False)
    version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)

    __mapper_args__ = {"version_id_col": version}
    __table_args__ = (
        ForeignKeyConstraint(
            ["current_justification_id", "id"],
            ["justifications.id", "justifications.alert_tuning_id"],
            name="fk_alert_tunings_current_justification",
        ),
        Index("idx_alert_tunings_detection_id", "detection_id"),
        Index("idx_alert_tunings_expiring", "status", "tuning_valid_until"),
    )


class JustificationRecord(Base):
    __tablename__ = "justifications"

    id: Mapped[UUID] = mapped_column(primary_key=True)
    alert_tuning_id: Mapped[UUID] = mapped_column(
        ForeignKey("alert_tunings.id", ondelete="CASCADE"),
        nullable=False,
    )
    summary: Mapped[str] = mapped_column(nullable=False)
    rationale: Mapped[str] = mapped_column(nullable=False)
    valid_from: Mapped[datetime] = mapped_column(nullable=False)
    valid_until: Mapped[datetime] = mapped_column(nullable=False)
    selected_ttl_days: Mapped[int] = mapped_column(Integer, nullable=False)
    recommended_ttl_days: Mapped[int] = mapped_column(Integer, nullable=False)
    ttl_override_reason: Mapped[str | None] = mapped_column(nullable=True)
    approval_status: Mapped[str] = mapped_column(nullable=False)
    created_by: Mapped[str] = mapped_column(nullable=False)
    approved_by: Mapped[str | None] = mapped_column(nullable=True)
    supersedes_justification_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("justifications.id"),
        nullable=True,
    )
    created_at: Mapped[datetime] = mapped_column(nullable=False)

    tuning: Mapped[AlertTuningRecord] = relationship(foreign_keys=[alert_tuning_id])

    __table_args__ = (
        UniqueConstraint("id", "alert_tuning_id", name="uq_justifications_id_tuning"),
        Index("idx_justifications_alert_tuning_id", "alert_tuning_id"),
    )


class EvidenceDocumentRecord(Base):
    __tablename__ = "evidence_documents"

    id: Mapped[UUID] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(nullable=False)
    document_type: Mapped[str] = mapped_column(nullable=False)
    content_text: Mapped[str] = mapped_column(nullable=False)
    content_hash: Mapped[str] = mapped_column(nullable=False, unique=True)
    source_uri: Mapped[str | None] = mapped_column(nullable=True)
    source_authority: Mapped[str] = mapped_column(nullable=False)
    collected_at: Mapped[datetime] = mapped_column(nullable=False)
    fresh_until: Mapped[datetime] = mapped_column(nullable=False)
    embedding: Mapped[list[float]] = mapped_column(VectorType(1024), nullable=False)
    metadata_: Mapped[dict[str, Any]] = mapped_column("metadata", JSONB, nullable=False)
    created_at: Mapped[datetime] = mapped_column(nullable=False)

    __table_args__ = (
        Index("idx_evidence_documents_collected_at", "collected_at"),
        Index("idx_evidence_documents_source_authority", "source_authority"),
    )


class JustificationEvidenceRecord(Base):
    __tablename__ = "justification_evidence"

    justification_id: Mapped[UUID] = mapped_column(
        ForeignKey("justifications.id", ondelete="CASCADE"),
        primary_key=True,
    )
    evidence_document_id: Mapped[UUID] = mapped_column(
        ForeignKey("evidence_documents.id", ondelete="CASCADE"),
        primary_key=True,
    )
    relationship: Mapped[str] = mapped_column(nullable=False)
    relevance_score: Mapped[float] = mapped_column(nullable=False)
    linked_at: Mapped[datetime] = mapped_column(nullable=False)


class RenewalReviewRecord(Base):
    __tablename__ = "renewal_reviews"

    id: Mapped[UUID] = mapped_column(primary_key=True)
    alert_tuning_id: Mapped[UUID] = mapped_column(ForeignKey("alert_tunings.id"), nullable=False)
    current_justification_id: Mapped[UUID] = mapped_column(
        ForeignKey("justifications.id"),
        nullable=False,
    )
    candidate_evidence_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("evidence_documents.id"),
        nullable=True,
    )
    review_status: Mapped[str] = mapped_column(nullable=False)
    evidence_search_status: Mapped[str] = mapped_column(nullable=False)
    agent_recommendation: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    recommendation_reason_codes: Mapped[list[str]] = mapped_column(JSONB, nullable=False)
    recommended_ttl_days: Mapped[int | None] = mapped_column(Integer, nullable=True)
    reviewer_selected_ttl_days: Mapped[int | None] = mapped_column(Integer, nullable=True)
    proposed_scope_conditions: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    reviewer_comment: Mapped[str | None] = mapped_column(nullable=True)
    reviewer_id: Mapped[str | None] = mapped_column(nullable=True)
    requested_at: Mapped[datetime] = mapped_column(nullable=False)
    due_at: Mapped[datetime] = mapped_column(nullable=False)
    completed_at: Mapped[datetime | None] = mapped_column(nullable=True)
    version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)

    __mapper_args__ = {"version_id_col": version}
    __table_args__ = (
        Index("idx_renewal_reviews_queue", "review_status", "due_at"),
        Index("idx_renewal_reviews_alert_tuning_id", "alert_tuning_id"),
    )


class AuditEventRecord(Base):
    __tablename__ = "audit_events"

    id: Mapped[UUID] = mapped_column(primary_key=True)
    aggregate_type: Mapped[str] = mapped_column(nullable=False)
    aggregate_id: Mapped[UUID] = mapped_column(nullable=False)
    event_type: Mapped[str] = mapped_column(nullable=False)
    actor_type: Mapped[str] = mapped_column(nullable=False)
    actor_id: Mapped[str] = mapped_column(nullable=False)
    detail: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    occurred_at: Mapped[datetime] = mapped_column(nullable=False)
    correlation_id: Mapped[str] = mapped_column(nullable=False)

    __table_args__ = (
        Index("idx_audit_events_aggregate", "aggregate_type", "aggregate_id", "occurred_at"),
    )


class NotificationRecord(Base):
    __tablename__ = "notifications"

    id: Mapped[UUID] = mapped_column(primary_key=True)
    recipient: Mapped[str] = mapped_column(nullable=False)
    subject: Mapped[str] = mapped_column(nullable=False)
    body: Mapped[str] = mapped_column(nullable=False)
    status: Mapped[str] = mapped_column(nullable=False)
    created_at: Mapped[datetime] = mapped_column(nullable=False)


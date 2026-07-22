from collections.abc import Iterable
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from trustttl.infrastructure.db.models import (
    AlertTuningRecord,
    AuditEventRecord,
    EvidenceDocumentRecord,
    JustificationRecord,
    RenewalReviewRecord,
)


class CockroachAlertTuningRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def add(self, record: AlertTuningRecord) -> None:
        self.session.add(record)

    def get(self, record_id: UUID) -> AlertTuningRecord | None:
        return self.session.get(AlertTuningRecord, record_id)

    def list_expiring(self) -> Iterable[AlertTuningRecord]:
        statement = select(AlertTuningRecord).order_by(AlertTuningRecord.tuning_valid_until)
        return self.session.scalars(statement).all()


class CockroachJustificationRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def add(self, record: JustificationRecord) -> None:
        self.session.add(record)

    def get(self, record_id: UUID) -> JustificationRecord | None:
        return self.session.get(JustificationRecord, record_id)


class CockroachEvidenceDocumentRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def add(self, record: EvidenceDocumentRecord) -> None:
        self.session.add(record)

    def get(self, record_id: UUID) -> EvidenceDocumentRecord | None:
        return self.session.get(EvidenceDocumentRecord, record_id)


class CockroachRenewalReviewRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def add(self, record: RenewalReviewRecord) -> None:
        self.session.add(record)

    def get(self, record_id: UUID) -> RenewalReviewRecord | None:
        return self.session.get(RenewalReviewRecord, record_id)


class CockroachAuditEventRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def append(self, record: AuditEventRecord) -> None:
        self.session.add(record)

    def list_for_aggregate(
        self,
        aggregate_type: str,
        aggregate_id: UUID,
    ) -> Iterable[AuditEventRecord]:
        statement = (
            select(AuditEventRecord)
            .where(AuditEventRecord.aggregate_type == aggregate_type)
            .where(AuditEventRecord.aggregate_id == aggregate_id)
            .order_by(AuditEventRecord.occurred_at)
        )
        return self.session.scalars(statement).all()


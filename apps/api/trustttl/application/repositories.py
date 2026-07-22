from collections.abc import Iterable
from typing import Protocol
from uuid import UUID

from trustttl.infrastructure.db.models import (
    AlertTuningRecord,
    AuditEventRecord,
    EvidenceDocumentRecord,
    JustificationRecord,
    RenewalReviewRecord,
)


class AlertTuningRepository(Protocol):
    def add(self, record: AlertTuningRecord) -> None: ...
    def get(self, record_id: UUID) -> AlertTuningRecord | None: ...
    def list_expiring(self) -> Iterable[AlertTuningRecord]: ...


class JustificationRepository(Protocol):
    def add(self, record: JustificationRecord) -> None: ...
    def get(self, record_id: UUID) -> JustificationRecord | None: ...


class EvidenceDocumentRepository(Protocol):
    def add(self, record: EvidenceDocumentRecord) -> None: ...
    def get(self, record_id: UUID) -> EvidenceDocumentRecord | None: ...


class RenewalReviewRepository(Protocol):
    def add(self, record: RenewalReviewRecord) -> None: ...
    def get(self, record_id: UUID) -> RenewalReviewRecord | None: ...


class AuditEventRepository(Protocol):
    def append(self, record: AuditEventRecord) -> None: ...
    def list_for_aggregate(
        self,
        aggregate_type: str,
        aggregate_id: UUID,
    ) -> Iterable[AuditEventRecord]: ...

from types import TracebackType

from sqlalchemy.orm import Session, sessionmaker

from trustttl.infrastructure.db.repositories import (
    CockroachAlertTuningRepository,
    CockroachAuditEventRepository,
    CockroachEvidenceDocumentRepository,
    CockroachJustificationRepository,
    CockroachRenewalReviewRepository,
)


class CockroachUnitOfWork:
    def __init__(self, session_factory: sessionmaker[Session]) -> None:
        self.session_factory = session_factory

    def __enter__(self) -> "CockroachUnitOfWork":
        self.session = self.session_factory()
        self.alert_tunings = CockroachAlertTuningRepository(self.session)
        self.justifications = CockroachJustificationRepository(self.session)
        self.evidence_documents = CockroachEvidenceDocumentRepository(self.session)
        self.renewal_reviews = CockroachRenewalReviewRepository(self.session)
        self.audit_events = CockroachAuditEventRepository(self.session)
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        if exc_type is None:
            self.session.commit()
        else:
            self.session.rollback()
        self.session.close()

    def commit(self) -> None:
        self.session.commit()

    def rollback(self) -> None:
        self.session.rollback()


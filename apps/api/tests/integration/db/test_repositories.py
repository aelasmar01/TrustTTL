from __future__ import annotations

from datetime import UTC, datetime, timedelta
from uuid import uuid4

from sqlalchemy.orm import sessionmaker
from trustttl.infrastructure.db.models import (
    AlertTuningRecord,
    AuditEventRecord,
    JustificationRecord,
)
from trustttl.infrastructure.db.unit_of_work import CockroachUnitOfWork


def test_unit_of_work_persists_tuning_justification_and_audit_event(
    db_engine,
    cleanup_records: list[object],
) -> None:
    tuning_id = uuid4()
    justification_id = uuid4()
    audit_id = uuid4()
    cleanup_records.extend([tuning_id, justification_id, audit_id])
    now = datetime.now(tz=UTC)
    session_factory = sessionmaker(bind=db_engine, expire_on_commit=False)

    with CockroachUnitOfWork(session_factory) as uow:
        tuning = AlertTuningRecord(
            id=tuning_id,
            detection_id="det-pr-02",
            alert_family="phishing",
            title="Synthetic PR-02 tuning",
            description="Synthetic integration test tuning.",
            tuning_type="SUPPRESSION",
            scope_conditions={"campaign": "PR-02"},
            status="ACTIVE",
            current_justification_id=None,
            tuning_valid_until=now + timedelta(days=30),
            maximum_ttl_days=90,
            warning_window_days=14,
            created_at=now,
            updated_at=now,
            version=1,
        )
        uow.alert_tunings.add(tuning)
        uow.session.flush()
        justification = JustificationRecord(
            id=justification_id,
            alert_tuning_id=tuning_id,
            summary="Synthetic justification",
            rationale="Synthetic rationale for PR-02 repository coverage.",
            valid_from=now,
            valid_until=now + timedelta(days=30),
            selected_ttl_days=30,
            recommended_ttl_days=30,
            ttl_override_reason=None,
            approval_status="APPROVED",
            created_by="demo-analyst",
            approved_by="human-reviewer",
            supersedes_justification_id=None,
            created_at=now,
        )
        uow.justifications.add(justification)
        uow.session.flush()
        tuning.current_justification_id = justification_id
        uow.audit_events.append(
            AuditEventRecord(
                id=audit_id,
                aggregate_type="alert_tuning",
                aggregate_id=tuning_id,
                event_type="TUNING_CREATED",
                actor_type="SYSTEM",
                actor_id="integration-test",
                detail={"synthetic": True},
                occurred_at=now,
                correlation_id="pr-02-integration",
            )
        )

    with CockroachUnitOfWork(session_factory) as uow:
        saved = uow.alert_tunings.get(tuning_id)
        audit_events = list(uow.audit_events.list_for_aggregate("alert_tuning", tuning_id))

    assert saved is not None
    assert saved.current_justification_id == justification_id
    assert saved.version >= 1
    assert len(audit_events) == 1
    assert audit_events[0].event_type == "TUNING_CREATED"


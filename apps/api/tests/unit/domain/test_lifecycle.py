from dataclasses import FrozenInstanceError
from datetime import UTC, datetime, timedelta

import pytest
from trustttl.domain import (
    Actor,
    ActorType,
    AlertTuning,
    AlertTuningStatus,
    DemoClock,
    EvidenceReference,
    HumanApprovalBoundaryError,
    Justification,
    JustificationStatus,
    LifecycleTransitionError,
    ReasonCode,
    RenewalReview,
    RenewalReviewStatus,
    ReviewDecision,
    TtlPolicyError,
    apply_review_decision,
    build_superseding_justification,
    calculate_effective_valid_until,
    evaluate_tuning_authority,
    transition_review,
    transition_tuning,
    validate_ttl_selection,
)
from trustttl.domain.lifecycle import REVIEW_TRANSITIONS, TUNING_TRANSITIONS

NOW = datetime(2026, 7, 1, 12, tzinfo=UTC)


def make_tuning(
    *,
    status: AlertTuningStatus = AlertTuningStatus.ACTIVE,
    valid_until: datetime = NOW + timedelta(days=30),
    maximum_ttl_days: int = 90,
    warning_window_days: int = 14,
) -> AlertTuning:
    return AlertTuning(
        id="tuning-1",
        detection_id="det-phishing",
        alert_family="phishing",
        title="Authorized phishing simulation",
        description="Synthetic SOC tuning for a sanctioned phishing drill.",
        tuning_type="SUPPRESSION",
        status=status,
        current_justification_id="justification-1",
        tuning_valid_until=valid_until,
        maximum_ttl_days=maximum_ttl_days,
        warning_window_days=warning_window_days,
        scope_conditions={"campaign": "Q3"},
    )


def make_justification(
    *,
    valid_until: datetime = NOW + timedelta(days=30),
    approval_status: JustificationStatus = JustificationStatus.APPROVED,
    evidence: tuple[EvidenceReference, ...] = (),
) -> Justification:
    return Justification(
        id="justification-1",
        alert_tuning_id="tuning-1",
        summary="Synthetic authorization",
        rationale="The phishing simulation was approved for this scope.",
        valid_from=NOW - timedelta(days=1),
        valid_until=valid_until,
        selected_ttl_days=30,
        recommended_ttl_days=30,
        approval_status=approval_status,
        created_by="demo-analyst",
        approved_by="human-reviewer",
        supersedes_justification_id=None,
        created_at=NOW - timedelta(days=1),
        evidence=evidence,
    )


def make_review(
    *,
    status: RenewalReviewStatus = RenewalReviewStatus.PENDING,
) -> RenewalReview:
    return RenewalReview(
        id="review-1",
        alert_tuning_id="tuning-1",
        current_justification_id="justification-1",
        review_status=status,
        evidence_search_status="COMPLETE",
        agent_recommendation="APPROVE",
        recommended_ttl_days=60,
        requested_at=NOW,
        due_at=NOW + timedelta(days=7),
        proposed_scope_conditions={"campaign": "Q4"},
    )


HUMAN = Actor(actor_id="human-reviewer", actor_type=ActorType.HUMAN)
AGENT = Actor(actor_id="agent", actor_type=ActorType.AGENT)


@pytest.mark.parametrize(
    ("case_name", "tuning", "justification", "now", "authorized", "status", "reason_codes"),
    [
        (
            "active tuning before expiration",
            make_tuning(),
            make_justification(),
            NOW + timedelta(days=10),
            True,
            AlertTuningStatus.ACTIVE,
            (ReasonCode.TUNING_ACTIVE,),
        ),
        (
            "expiring-soon threshold",
            make_tuning(valid_until=NOW + timedelta(days=13)),
            make_justification(valid_until=NOW + timedelta(days=13)),
            NOW,
            True,
            AlertTuningStatus.EXPIRING_SOON,
            (ReasonCode.EXPIRING_SOON,),
        ),
        (
            "expired justification",
            make_tuning(valid_until=NOW + timedelta(days=30)),
            make_justification(valid_until=NOW - timedelta(seconds=1)),
            NOW,
            False,
            AlertTuningStatus.EXPIRED_PENDING_DECISION,
            (ReasonCode.JUSTIFICATION_EXPIRED,),
        ),
        (
            "evidence expiration earlier than justification expiration",
            make_tuning(valid_until=NOW + timedelta(days=30)),
            make_justification(
                valid_until=NOW + timedelta(days=30),
                evidence=(
                    EvidenceReference(
                        evidence_id="evidence-1",
                        fresh_until=NOW - timedelta(seconds=1),
                    ),
                ),
            ),
            NOW,
            False,
            AlertTuningStatus.EXPIRED_PENDING_DECISION,
            (ReasonCode.EVIDENCE_EXPIRED,),
        ),
        (
            "expired justification cannot authorize tuning",
            make_tuning(valid_until=NOW + timedelta(days=30)),
            make_justification(valid_until=NOW),
            NOW,
            False,
            AlertTuningStatus.EXPIRED_PENDING_DECISION,
            (ReasonCode.JUSTIFICATION_EXPIRED,),
        ),
    ],
)
def test_evaluate_tuning_authority_table(
    case_name: str,
    tuning: AlertTuning,
    justification: Justification,
    now: datetime,
    authorized: bool,
    status: AlertTuningStatus,
    reason_codes: tuple[ReasonCode, ...],
) -> None:
    result = evaluate_tuning_authority(tuning, justification, now=now)

    assert result.authorized is authorized, case_name
    assert result.status is status
    assert result.reason_codes == reason_codes


def test_effective_valid_until_uses_earliest_evidence_freshness() -> None:
    tuning = make_tuning(valid_until=NOW + timedelta(days=90))
    justification = make_justification(valid_until=NOW + timedelta(days=60))
    evidence = (
        EvidenceReference(evidence_id="fresh", fresh_until=NOW + timedelta(days=50)),
        EvidenceReference(evidence_id="earlier", fresh_until=NOW + timedelta(days=20)),
    )

    assert calculate_effective_valid_until(tuning, justification, evidence) == NOW + timedelta(
        days=20
    )


@pytest.mark.parametrize(
    ("selected_ttl_days", "maximum_ttl_days", "override_reason", "reason_codes"),
    [
        (
            30,
            90,
            None,
            (ReasonCode.REVIEWER_SELECTED_SHORTER_TTL,),
        ),
        (
            90,
            90,
            None,
            (ReasonCode.TTL_WITHIN_POLICY,),
        ),
        (
            120,
            90,
            "Executive exception for synthetic incident response exercise.",
            (ReasonCode.TTL_OVERRIDE_ACCEPTED,),
        ),
    ],
)
def test_validate_ttl_selection_table(
    selected_ttl_days: int,
    maximum_ttl_days: int,
    override_reason: str | None,
    reason_codes: tuple[ReasonCode, ...],
) -> None:
    result = validate_ttl_selection(
        selected_ttl_days=selected_ttl_days,
        maximum_ttl_days=maximum_ttl_days,
        selected_at=NOW,
        override_reason=override_reason,
    )

    assert result.valid_until == NOW + timedelta(days=selected_ttl_days)
    assert result.reason_codes == reason_codes


def test_ttl_above_maximum_without_override_reason_is_rejected() -> None:
    with pytest.raises(TtlPolicyError) as error:
        validate_ttl_selection(
            selected_ttl_days=120,
            maximum_ttl_days=90,
            selected_at=NOW,
        )

    assert error.value.reason_codes == (ReasonCode.TTL_EXCEEDS_MAXIMUM,)


@pytest.mark.parametrize(
    ("decision", "selected_ttl", "scope", "next_review", "next_tuning", "reason_code"),
    [
        (
            ReviewDecision.APPROVE,
            60,
            None,
            RenewalReviewStatus.APPROVED,
            AlertTuningStatus.ACTIVE,
            ReasonCode.REVIEW_APPROVED,
        ),
        (
            ReviewDecision.APPROVE_WITH_CHANGES,
            60,
            {"campaign": "Q4", "sender_domain": "training.example"},
            RenewalReviewStatus.APPROVED_WITH_CHANGES,
            AlertTuningStatus.ACTIVE,
            ReasonCode.REVIEW_APPROVED_WITH_CHANGES,
        ),
        (
            ReviewDecision.REJECT,
            None,
            None,
            RenewalReviewStatus.REJECTED,
            AlertTuningStatus.REMOVAL_PENDING,
            ReasonCode.REVIEW_REJECTED_REMOVAL_PENDING,
        ),
        (
            ReviewDecision.REQUEST_MORE_EVIDENCE,
            None,
            None,
            RenewalReviewStatus.MORE_EVIDENCE_REQUIRED,
            AlertTuningStatus.REVIEW_PENDING,
            ReasonCode.MORE_EVIDENCE_REQUIRED,
        ),
    ],
)
def test_apply_review_decision_table(
    decision: ReviewDecision,
    selected_ttl: int | None,
    scope: dict[str, str] | None,
    next_review: RenewalReviewStatus,
    next_tuning: AlertTuningStatus,
    reason_code: ReasonCode,
) -> None:
    result = apply_review_decision(
        make_review(),
        decision=decision,
        actor=HUMAN,
        decided_at=NOW,
        selected_ttl_days=selected_ttl,
        maximum_ttl_days=90 if selected_ttl is not None else None,
        proposed_scope_conditions=scope,
        reviewer_comment="Human reviewer decision.",
    )

    assert result.review.review_status is next_review
    assert result.review.reviewer_id == HUMAN.actor_id
    assert result.review.completed_at == NOW
    assert result.review.version == 2
    assert result.next_tuning_status is next_tuning
    assert reason_code in result.reason_codes


def test_agent_cannot_complete_review_decision() -> None:
    with pytest.raises(HumanApprovalBoundaryError) as error:
        apply_review_decision(
            make_review(),
            decision=ReviewDecision.APPROVE,
            actor=AGENT,
            decided_at=NOW,
            selected_ttl_days=30,
            maximum_ttl_days=90,
        )

    assert error.value.reason_codes == (ReasonCode.HUMAN_REVIEWER_REQUIRED,)


def test_approval_with_changes_requires_scope() -> None:
    with pytest.raises(LifecycleTransitionError) as error:
        apply_review_decision(
            make_review(),
            decision=ReviewDecision.APPROVE_WITH_CHANGES,
            actor=HUMAN,
            decided_at=NOW,
            selected_ttl_days=60,
            maximum_ttl_days=90,
        )

    assert error.value.reason_codes == (ReasonCode.SCOPE_CHANGE_REQUIRES_HUMAN_APPROVAL,)


def test_build_superseding_justification_is_immutable_and_human_approved() -> None:
    current = make_justification()

    superseding = build_superseding_justification(
        current,
        new_id="justification-2",
        actor=HUMAN,
        decision_at=NOW,
        summary="Renewed synthetic authorization",
        rationale="Human reviewer reaffirmed the tuning with fresh evidence.",
        selected_ttl_days=60,
        recommended_ttl_days=90,
        maximum_ttl_days=90,
        created_by="demo-analyst",
    )

    assert superseding.id == "justification-2"
    assert superseding.supersedes_justification_id == current.id
    assert superseding.approved_by == HUMAN.actor_id
    assert superseding.valid_until == NOW + timedelta(days=60)
    assert current.supersedes_justification_id is None

    with pytest.raises(FrozenInstanceError):
        superseding.summary = "mutated"


def test_demo_clock_advances_deterministically() -> None:
    clock = DemoClock(NOW)

    assert clock.now() == NOW
    assert clock.advance(days=31) == NOW + timedelta(days=31)
    assert clock.now() == NOW + timedelta(days=31)


def test_invalid_tuning_transition_raises_explicit_domain_error() -> None:
    with pytest.raises(LifecycleTransitionError) as error:
        transition_tuning(AlertTuningStatus.REMOVED, AlertTuningStatus.ACTIVE)

    assert error.value.reason_codes == (ReasonCode.INVALID_TUNING_TRANSITION,)


def test_all_declared_tuning_transitions_are_accepted() -> None:
    for current_status, next_statuses in TUNING_TRANSITIONS.items():
        for next_status in next_statuses:
            assert transition_tuning(current_status, next_status) is next_status


def test_all_undeclared_tuning_transitions_are_rejected() -> None:
    for current_status, allowed_statuses in TUNING_TRANSITIONS.items():
        for next_status in AlertTuningStatus:
            if next_status in allowed_statuses:
                continue
            with pytest.raises(LifecycleTransitionError):
                transition_tuning(current_status, next_status)


def test_all_declared_review_transitions_are_accepted() -> None:
    for current_status, next_statuses in REVIEW_TRANSITIONS.items():
        for next_status in next_statuses:
            assert transition_review(current_status, next_status) is next_status


def test_all_undeclared_review_transitions_are_rejected() -> None:
    for current_status, allowed_statuses in REVIEW_TRANSITIONS.items():
        for next_status in RenewalReviewStatus:
            if next_status in allowed_statuses:
                continue
            with pytest.raises(LifecycleTransitionError):
                transition_review(current_status, next_status)


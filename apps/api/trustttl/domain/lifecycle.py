from dataclasses import dataclass, replace
from datetime import datetime, timedelta

from trustttl.domain.enums import (
    ActorType,
    AlertTuningStatus,
    JustificationStatus,
    ReasonCode,
    RenewalReviewStatus,
    ReviewDecision,
)
from trustttl.domain.exceptions import (
    HumanApprovalBoundaryError,
    LifecycleTransitionError,
    TtlPolicyError,
)
from trustttl.domain.models import (
    Actor,
    AlertTuning,
    EvidenceReference,
    Justification,
    RenewalReview,
    StringMap,
)

AUTHORIZING_TUNING_STATUSES = {
    AlertTuningStatus.ACTIVE,
    AlertTuningStatus.EXPIRING_SOON,
    AlertTuningStatus.REVIEW_PENDING,
}

TUNING_TRANSITIONS: dict[AlertTuningStatus, set[AlertTuningStatus]] = {
    AlertTuningStatus.DRAFT: {AlertTuningStatus.ACTIVE, AlertTuningStatus.REVOKED},
    AlertTuningStatus.ACTIVE: {
        AlertTuningStatus.EXPIRING_SOON,
        AlertTuningStatus.REVIEW_PENDING,
        AlertTuningStatus.EXPIRED_PENDING_DECISION,
        AlertTuningStatus.REVOKED,
    },
    AlertTuningStatus.EXPIRING_SOON: {
        AlertTuningStatus.ACTIVE,
        AlertTuningStatus.REVIEW_PENDING,
        AlertTuningStatus.EXPIRED_PENDING_DECISION,
        AlertTuningStatus.REVOKED,
    },
    AlertTuningStatus.REVIEW_PENDING: {
        AlertTuningStatus.ACTIVE,
        AlertTuningStatus.EXPIRED_PENDING_DECISION,
        AlertTuningStatus.REMOVAL_PENDING,
        AlertTuningStatus.REVOKED,
    },
    AlertTuningStatus.EXPIRED_PENDING_DECISION: {
        AlertTuningStatus.ACTIVE,
        AlertTuningStatus.REMOVAL_PENDING,
        AlertTuningStatus.REVOKED,
    },
    AlertTuningStatus.REMOVAL_PENDING: {AlertTuningStatus.REMOVED},
    AlertTuningStatus.REMOVED: set(),
    AlertTuningStatus.REVOKED: set(),
}

REVIEW_TRANSITIONS: dict[RenewalReviewStatus, set[RenewalReviewStatus]] = {
    RenewalReviewStatus.PENDING: {
        RenewalReviewStatus.APPROVED,
        RenewalReviewStatus.APPROVED_WITH_CHANGES,
        RenewalReviewStatus.REJECTED,
        RenewalReviewStatus.MORE_EVIDENCE_REQUIRED,
        RenewalReviewStatus.CANCELLED,
        RenewalReviewStatus.SUPERSEDED,
    },
    RenewalReviewStatus.MORE_EVIDENCE_REQUIRED: {
        RenewalReviewStatus.PENDING,
        RenewalReviewStatus.CANCELLED,
        RenewalReviewStatus.SUPERSEDED,
    },
    RenewalReviewStatus.APPROVED: set(),
    RenewalReviewStatus.APPROVED_WITH_CHANGES: set(),
    RenewalReviewStatus.REJECTED: set(),
    RenewalReviewStatus.CANCELLED: set(),
    RenewalReviewStatus.SUPERSEDED: set(),
}


@dataclass(frozen=True)
class AuthorityEvaluation:
    authorized: bool
    status: AlertTuningStatus
    effective_valid_until: datetime
    reason_codes: tuple[ReasonCode, ...]


@dataclass(frozen=True)
class TtlSelection:
    selected_ttl_days: int
    valid_from: datetime
    valid_until: datetime
    reason_codes: tuple[ReasonCode, ...]
    override_reason: str | None = None


@dataclass(frozen=True)
class ReviewDecisionResult:
    review: RenewalReview
    next_tuning_status: AlertTuningStatus
    reason_codes: tuple[ReasonCode, ...]
    ttl_selection: TtlSelection | None = None
    proposed_scope_conditions: StringMap | None = None


def calculate_effective_valid_until(
    tuning: AlertTuning,
    justification: Justification,
    evidence: tuple[EvidenceReference, ...] | None = None,
) -> datetime:
    evidence_items = justification.evidence if evidence is None else evidence
    expirations = [tuning.tuning_valid_until, justification.valid_until]
    expirations.extend(item.fresh_until for item in evidence_items if item.required)
    return min(expirations)


def evaluate_tuning_authority(
    tuning: AlertTuning,
    justification: Justification,
    *,
    now: datetime,
    evidence: tuple[EvidenceReference, ...] | None = None,
) -> AuthorityEvaluation:
    effective_valid_until = calculate_effective_valid_until(tuning, justification, evidence)
    reason_codes: list[ReasonCode] = []

    if tuning.status not in AUTHORIZING_TUNING_STATUSES:
        reason_codes.append(ReasonCode.TUNING_STATUS_NOT_AUTHORIZING)

    if justification.approval_status is not JustificationStatus.APPROVED:
        reason_codes.append(ReasonCode.JUSTIFICATION_NOT_APPROVED)

    if now >= tuning.tuning_valid_until:
        reason_codes.append(ReasonCode.TUNING_EXPIRED)

    if now >= justification.valid_until:
        reason_codes.append(ReasonCode.JUSTIFICATION_EXPIRED)

    evidence_items = justification.evidence if evidence is None else evidence
    if any(item.required and now >= item.fresh_until for item in evidence_items):
        reason_codes.append(ReasonCode.EVIDENCE_EXPIRED)

    if reason_codes:
        return AuthorityEvaluation(
            authorized=False,
            status=AlertTuningStatus.EXPIRED_PENDING_DECISION,
            effective_valid_until=effective_valid_until,
            reason_codes=tuple(reason_codes),
        )

    warning_threshold = now + timedelta(days=tuning.warning_window_days)
    if effective_valid_until <= warning_threshold:
        return AuthorityEvaluation(
            authorized=True,
            status=AlertTuningStatus.EXPIRING_SOON,
            effective_valid_until=effective_valid_until,
            reason_codes=(ReasonCode.EXPIRING_SOON,),
        )

    return AuthorityEvaluation(
        authorized=True,
        status=AlertTuningStatus.ACTIVE,
        effective_valid_until=effective_valid_until,
        reason_codes=(ReasonCode.TUNING_ACTIVE,),
    )


def validate_ttl_selection(
    *,
    selected_ttl_days: int,
    maximum_ttl_days: int,
    selected_at: datetime,
    override_reason: str | None = None,
) -> TtlSelection:
    if selected_ttl_days <= 0:
        raise TtlPolicyError("TTL must be greater than zero days", [ReasonCode.INVALID_TTL])

    reason_codes: list[ReasonCode] = []

    if selected_ttl_days > maximum_ttl_days:
        if not override_reason:
            raise TtlPolicyError(
                "TTL exceeds maximum policy and requires an override reason",
                [ReasonCode.TTL_EXCEEDS_MAXIMUM],
            )
        reason_codes.append(ReasonCode.TTL_OVERRIDE_ACCEPTED)
    elif selected_ttl_days < maximum_ttl_days:
        reason_codes.append(ReasonCode.REVIEWER_SELECTED_SHORTER_TTL)
    else:
        reason_codes.append(ReasonCode.TTL_WITHIN_POLICY)

    return TtlSelection(
        selected_ttl_days=selected_ttl_days,
        valid_from=selected_at,
        valid_until=selected_at + timedelta(days=selected_ttl_days),
        reason_codes=tuple(reason_codes),
        override_reason=override_reason,
    )


def transition_tuning(
    current_status: AlertTuningStatus,
    next_status: AlertTuningStatus,
) -> AlertTuningStatus:
    if next_status not in TUNING_TRANSITIONS[current_status]:
        raise LifecycleTransitionError(
            f"Invalid tuning transition from {current_status} to {next_status}",
            [ReasonCode.INVALID_TUNING_TRANSITION],
        )
    return next_status


def transition_review(
    current_status: RenewalReviewStatus,
    next_status: RenewalReviewStatus,
) -> RenewalReviewStatus:
    if next_status not in REVIEW_TRANSITIONS[current_status]:
        raise LifecycleTransitionError(
            f"Invalid review transition from {current_status} to {next_status}",
            [ReasonCode.INVALID_REVIEW_TRANSITION],
        )
    return next_status


def require_human_actor(actor: Actor) -> None:
    if actor.actor_type is not ActorType.HUMAN:
        raise HumanApprovalBoundaryError(
            "Only a human reviewer may make renewal decisions",
            [ReasonCode.HUMAN_REVIEWER_REQUIRED],
        )


def apply_review_decision(
    review: RenewalReview,
    *,
    decision: ReviewDecision,
    actor: Actor,
    decided_at: datetime,
    selected_ttl_days: int | None = None,
    maximum_ttl_days: int | None = None,
    override_reason: str | None = None,
    reviewer_comment: str | None = None,
    proposed_scope_conditions: StringMap | None = None,
) -> ReviewDecisionResult:
    require_human_actor(actor)
    current_status = review.review_status

    if decision is ReviewDecision.APPROVE:
        if selected_ttl_days is None or maximum_ttl_days is None:
            raise TtlPolicyError("Approval requires a selected TTL", [ReasonCode.INVALID_TTL])
        ttl_selection = validate_ttl_selection(
            selected_ttl_days=selected_ttl_days,
            maximum_ttl_days=maximum_ttl_days,
            selected_at=decided_at,
            override_reason=override_reason,
        )
        next_status = transition_review(current_status, RenewalReviewStatus.APPROVED)
        return ReviewDecisionResult(
            review=_complete_review(review, next_status, actor, decided_at, reviewer_comment),
            next_tuning_status=AlertTuningStatus.ACTIVE,
            ttl_selection=ttl_selection,
            reason_codes=(ReasonCode.REVIEW_APPROVED, *ttl_selection.reason_codes),
        )

    if decision is ReviewDecision.APPROVE_WITH_CHANGES:
        if selected_ttl_days is None or maximum_ttl_days is None:
            raise TtlPolicyError("Approval requires a selected TTL", [ReasonCode.INVALID_TTL])
        if not proposed_scope_conditions:
            raise LifecycleTransitionError(
                "Approval with changes requires proposed scope conditions",
                [ReasonCode.SCOPE_CHANGE_REQUIRES_HUMAN_APPROVAL],
            )
        ttl_selection = validate_ttl_selection(
            selected_ttl_days=selected_ttl_days,
            maximum_ttl_days=maximum_ttl_days,
            selected_at=decided_at,
            override_reason=override_reason,
        )
        next_status = transition_review(current_status, RenewalReviewStatus.APPROVED_WITH_CHANGES)
        return ReviewDecisionResult(
            review=_complete_review(review, next_status, actor, decided_at, reviewer_comment),
            next_tuning_status=AlertTuningStatus.ACTIVE,
            ttl_selection=ttl_selection,
            proposed_scope_conditions=proposed_scope_conditions,
            reason_codes=(
                ReasonCode.REVIEW_APPROVED_WITH_CHANGES,
                ReasonCode.SCOPE_CHANGE_REQUIRES_HUMAN_APPROVAL,
                *ttl_selection.reason_codes,
            ),
        )

    if decision is ReviewDecision.REJECT:
        next_status = transition_review(current_status, RenewalReviewStatus.REJECTED)
        return ReviewDecisionResult(
            review=_complete_review(review, next_status, actor, decided_at, reviewer_comment),
            next_tuning_status=AlertTuningStatus.REMOVAL_PENDING,
            reason_codes=(ReasonCode.REVIEW_REJECTED_REMOVAL_PENDING,),
        )

    if decision is ReviewDecision.REQUEST_MORE_EVIDENCE:
        next_status = transition_review(current_status, RenewalReviewStatus.MORE_EVIDENCE_REQUIRED)
        return ReviewDecisionResult(
            review=_complete_review(review, next_status, actor, decided_at, reviewer_comment),
            next_tuning_status=AlertTuningStatus.REVIEW_PENDING,
            reason_codes=(ReasonCode.MORE_EVIDENCE_REQUIRED,),
        )

    raise LifecycleTransitionError(
        f"Unsupported review decision {decision}",
        [ReasonCode.INVALID_REVIEW_TRANSITION],
    )


def build_superseding_justification(
    current: Justification,
    *,
    new_id: str,
    actor: Actor,
    decision_at: datetime,
    summary: str,
    rationale: str,
    selected_ttl_days: int,
    recommended_ttl_days: int,
    maximum_ttl_days: int,
    created_by: str,
    override_reason: str | None = None,
    evidence: tuple[EvidenceReference, ...] = (),
) -> Justification:
    require_human_actor(actor)
    ttl_selection = validate_ttl_selection(
        selected_ttl_days=selected_ttl_days,
        maximum_ttl_days=maximum_ttl_days,
        selected_at=decision_at,
        override_reason=override_reason,
    )
    return Justification(
        id=new_id,
        alert_tuning_id=current.alert_tuning_id,
        summary=summary,
        rationale=rationale,
        valid_from=ttl_selection.valid_from,
        valid_until=ttl_selection.valid_until,
        selected_ttl_days=selected_ttl_days,
        recommended_ttl_days=recommended_ttl_days,
        approval_status=JustificationStatus.APPROVED,
        created_by=created_by,
        approved_by=actor.actor_id,
        supersedes_justification_id=current.id,
        created_at=decision_at,
        evidence=evidence,
    )


def _complete_review(
    review: RenewalReview,
    next_status: RenewalReviewStatus,
    actor: Actor,
    completed_at: datetime,
    reviewer_comment: str | None,
) -> RenewalReview:
    return replace(
        review,
        review_status=next_status,
        reviewer_id=actor.actor_id,
        completed_at=completed_at,
        reviewer_comment=reviewer_comment,
        version=review.version + 1,
    )

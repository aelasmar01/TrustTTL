from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import datetime
from types import MappingProxyType

from trustttl.domain.enums import (
    ActorType,
    AlertTuningStatus,
    JustificationStatus,
    RenewalReviewStatus,
)

StringMap = Mapping[str, str]


def freeze_string_map(value: StringMap | None) -> StringMap:
    return MappingProxyType(dict(value or {}))


@dataclass(frozen=True)
class Actor:
    actor_id: str
    actor_type: ActorType


@dataclass(frozen=True)
class EvidenceReference:
    evidence_id: str
    fresh_until: datetime
    required: bool = True


@dataclass(frozen=True)
class AlertTuning:
    id: str
    detection_id: str
    alert_family: str
    title: str
    description: str
    tuning_type: str
    status: AlertTuningStatus
    current_justification_id: str | None
    tuning_valid_until: datetime
    maximum_ttl_days: int
    warning_window_days: int
    scope_conditions: StringMap = field(default_factory=dict)
    version: int = 1

    def __post_init__(self) -> None:
        object.__setattr__(self, "scope_conditions", freeze_string_map(self.scope_conditions))


@dataclass(frozen=True)
class Justification:
    id: str
    alert_tuning_id: str
    summary: str
    rationale: str
    valid_from: datetime
    valid_until: datetime
    selected_ttl_days: int
    recommended_ttl_days: int
    approval_status: JustificationStatus
    created_by: str
    approved_by: str | None
    supersedes_justification_id: str | None
    created_at: datetime
    evidence: tuple[EvidenceReference, ...] = ()


@dataclass(frozen=True)
class RenewalReview:
    id: str
    alert_tuning_id: str
    current_justification_id: str
    review_status: RenewalReviewStatus
    evidence_search_status: str
    agent_recommendation: str | None
    recommended_ttl_days: int | None
    requested_at: datetime
    due_at: datetime
    version: int = 1
    proposed_scope_conditions: StringMap = field(default_factory=dict)
    reviewer_comment: str | None = None
    reviewer_id: str | None = None
    completed_at: datetime | None = None

    def __post_init__(self) -> None:
        object.__setattr__(
            self,
            "proposed_scope_conditions",
            freeze_string_map(self.proposed_scope_conditions),
        )

from collections.abc import Iterable

from trustttl.domain.enums import ReasonCode


class DomainError(ValueError):
    def __init__(self, message: str, reason_codes: Iterable[ReasonCode]) -> None:
        self.reason_codes = tuple(reason_codes)
        super().__init__(message)


class LifecycleTransitionError(DomainError):
    pass


class TtlPolicyError(DomainError):
    pass


class HumanApprovalBoundaryError(DomainError):
    pass


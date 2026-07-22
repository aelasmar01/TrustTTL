from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Protocol


class Clock(Protocol):
    def now(self) -> datetime:
        """Return the current domain time."""


@dataclass
class DemoClock:
    current_time: datetime

    def __post_init__(self) -> None:
        if self.current_time.tzinfo is None:
            msg = "DemoClock requires a timezone-aware datetime"
            raise ValueError(msg)

    def now(self) -> datetime:
        return self.current_time

    def advance(
        self,
        *,
        days: int = 0,
        hours: int = 0,
        minutes: int = 0,
        seconds: int = 0,
    ) -> datetime:
        self.current_time += timedelta(
            days=days,
            hours=hours,
            minutes=minutes,
            seconds=seconds,
        )
        return self.current_time


class SystemClock:
    def now(self) -> datetime:
        return datetime.now(tz=UTC)

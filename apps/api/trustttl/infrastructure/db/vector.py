from collections.abc import Sequence
from hashlib import sha256
from typing import Any

from sqlalchemy.types import UserDefinedType


def deterministic_vector(seed: str, dimensions: int = 1024) -> list[float]:
    digest = sha256(seed.encode()).digest()
    return [float(digest[index % len(digest)]) / 255.0 for index in range(dimensions)]


def vector_literal(values: Sequence[float]) -> str:
    return "[" + ",".join(f"{value:.8f}" for value in values) + "]"


class VectorType(UserDefinedType[list[float]]):
    cache_ok = True

    def __init__(self, dimensions: int) -> None:
        self.dimensions = dimensions

    def get_col_spec(self, **kw: Any) -> str:
        return f"VECTOR({self.dimensions})"

    def bind_processor(self, dialect: Any) -> Any:
        def process(value: Sequence[float] | str | None) -> str | None:
            if value is None:
                return None
            if isinstance(value, str):
                return value
            if len(value) != self.dimensions:
                msg = f"Expected {self.dimensions} vector dimensions, got {len(value)}"
                raise ValueError(msg)
            return "[" + ",".join(str(float(item)) for item in value) + "]"

        return process

    def result_processor(self, dialect: Any, coltype: Any) -> Any:
        def process(value: str | Sequence[float] | None) -> list[float] | None:
            if value is None:
                return None
            if isinstance(value, str):
                return [float(item) for item in value.strip("[]").split(",") if item]
            return [float(item) for item in value]

        return process

from typing import Any

from src.spec_types import JsonValue
from .base import ABCSerialyzer


class PydanticSerialyzer(ABCSerialyzer):
    @classmethod
    def _to(cls, expected: type, data: JsonValue | None) -> Any:
        return expected(**data)

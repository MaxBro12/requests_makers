from typing import Any

from requests_makers.spec_types import JsonValue
from .abctract import ABCSerialyzer


class PydanticSerialyzer(ABCSerialyzer):
    @classmethod
    def _to(cls, expected: type, data: JsonValue | None) -> Any:
        return expected.model_validate(data)

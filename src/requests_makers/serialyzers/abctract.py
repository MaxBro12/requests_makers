from abc import ABC, abstractmethod
from typing import Any
from src.spec_types import JsonValue
from src.exceptions import RequestsMakersException


class SerialyzerException(RequestsMakersException): ...


class FieldNotExists(SerialyzerException):
    def __init__(self, expected, data, field) -> None:
        super().__init__(f"{expected}.{field} not in {data.keys()}")


class ABCSerialyzer(ABC):
    @classmethod
    @abstractmethod
    def _to(cls, expected: type, data: JsonValue | None) -> Any:...

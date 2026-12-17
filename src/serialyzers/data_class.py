from typing import Any, Mapping, get_type_hints, get_origin, get_args
from dataclasses import fields, is_dataclass
from typing_extensions import Sequence

from src.spec_types import JsonValue
from .base import ABCSerialyzer, SerialyzerException, FieldNotExists



class DataclassSerialyzerException(SerialyzerException):
    pass


class ExpectedIsNotDataclass(DataclassSerialyzerException):
    def __init__(self, expected) -> None:
        super().__init__(f'{type(expected)} is not dataclass')


class DataclassSerialyzer(ABCSerialyzer):
    @classmethod
    def __parse_value(cls, expected_type: Any, value: Any) -> Any:
        if value is None:
            return None

        origin = get_origin(expected_type)
        args = get_args(expected_type)
        # Вложенные списки
        if (origin is list or origin is tuple) and args:
            return [cls.__parse_value(args[0], i) for i in value]
        # Вложенный класс
        if is_dataclass(expected_type) and isinstance(value, dict):
            return cls._to(expected_type, value)
        return value

    @classmethod
    def _to(cls, expected: type, data: JsonValue | None) -> Any:
        hints = get_type_hints(expected)
        kwargs = {}
        for f in fields(expected):
            if f.name not in data:
                raise FieldNotExists(expected, data, f.name)
            kwargs[f.name] = cls.__parse_value(hints.get(f.name, f.type), data[f.name])
        return expected(**kwargs)

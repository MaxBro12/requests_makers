from typing import Any, get_type_hints, get_args, get_origin
from dataclasses import is_dataclass, fields

from .spec_types import JsonBase, JsonLike
from .exceptions import RequestsMakersException


class DataclassValidation(RequestsMakersException):
    pass


class ExpectedIsNotDataclass(DataclassValidation):
    def __init__(self, expected) -> None:
        super().__init__(f'{type(expected)} is not dataclass')


class FieldNotExists(ExpectedIsNotDataclass):
    def __init__(self, expected, data, field) -> None:
        super().__init__(f"{expected}.{field} not in {data.keys()}")


def __parse_value(expected_type: Any, value: Any) -> Any:
    if value is None:
        return None
    
    origin = get_origin(expected_type)
    args = get_args(expected_type)
    # Вложенные списки
    if (origin is list or origin is tuple) and args:
        return [__parse_value(args[0], i) for i in value]
    # Вложенный класс
    if is_dataclass(expected_type) and isinstance(value, dict):
        return from_dict_to_dc(expected_type, value)
    return value


def from_dict_to_dc(expected: type, data: JsonBase | None) -> Any:
    if data is None or not is_dataclass(expected):
        raise ExpectedIsNotDataclass(expected)
    
    hints = get_type_hints(expected)
    kwargs = {}
    for f in fields(expected):
        if f.name not in data:
            raise FieldNotExists(expected, data, f.name)
        kwargs[f.name] = __parse_value(hints.get(f.name, f.type), data[f.name])
    return expected(**kwargs)

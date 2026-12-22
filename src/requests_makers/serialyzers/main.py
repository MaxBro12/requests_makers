from typing import Any, Sequence, Mapping, get_args, get_origin
from dataclasses import is_dataclass, asdict

from pydantic import BaseModel

from src.requests_makers.spec_types import JsonValue, JsonLike
from src.requests_makers.response import ResponseModel
from src.requests_makers.exceptions import UnsupportedObject

from .data_class import DataclassSerialyzer
from .py_dantic import PydanticSerialyzer


class Serialyzer:
    @staticmethod
    def to_sequence(expected: Sequence, data: JsonValue) -> Any:
        # Беру 1 элемент за основу
        item = get_args(expected)[0] or Any
        # Если элемент это JsonPrimitive
        if item is Any or item in (int, str, float, bool):
            return tuple(data)
        # Если что-то сложнее рекурсивно обхожу далее
        return tuple(Serialyzer.to(item, i) for i in data)

    @staticmethod
    def to_mapping(expected: Mapping, data: JsonValue) -> Any:
        # Беру ключ - значение
        k_, v_ = get_args(expected)
        # простые ключ/значение — не валидируем
        if (k_ is Any or k_ in (int, str, float, bool)) and \
           (v_ is Any or v_ in (int, str, float, bool)):
            return data
        # Рекурсивных проход
        return {k: Serialyzer.to(v_, v) for k,v in data.items()}

    @staticmethod
    def to(expected: type[ResponseModel], data: JsonValue) -> ResponseModel | JsonValue | None:
        if not expected or data is None:
            return None
        origin = get_origin(expected)

        if is_dataclass(expected):
            return DataclassSerialyzer._to(expected, data)
        elif isinstance(expected, type) and issubclass(expected, BaseModel):
            return PydanticSerialyzer._to(expected, data)

        # Последовательности
        elif origin in (list, tuple, set, frozenset, Sequence):
            return Serialyzer.to_sequence(expected, data)
        # Mapping
        elif origin in (dict, Mapping) or expected in (dict,):
            return Serialyzer.to_mapping(expected, data)
        # Простые значения JsonPrimitive
        elif expected is Any or expected in (int, str, float, bool):
            return data
        raise UnsupportedObject(expected)

    @staticmethod
    def from_(model: JsonLike) -> JsonValue:
        """Конвертирует модель датакласса или pydantic в json"""
        if isinstance(model, (str | int | float | bool | None)):
            return model
        elif is_dataclass(model):
            return asdict(model)
        elif isinstance(model, BaseModel):
            return model.model_dump()
        elif isinstance(model, Sequence):
            return [Serialyzer.from_(m) for m in model]
        elif isinstance(model, Mapping):
            return {k: Serialyzer.from_(v) for k,v in model.items()}
        raise UnsupportedObject(model)

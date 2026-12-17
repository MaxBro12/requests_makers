from dataclasses import is_dataclass
from typing import Any

from pydantic import BaseModel

from src.spec_types import JsonValue
from src.response import ResponseModel
from src.exceptions import UnsupportedObject

from .data_class import DataclassSerialyzer
from .py_dantic import PydanticSerialyzer



def serialyze(expected: type[ResponseModel], data: JsonValue) -> Any:
    if not expected or data is None:
        return None
    elif is_dataclass(expected):
        return DataclassSerialyzer._to(expected, data)
    elif isinstance(expected, BaseModel):
        return PydanticSerialyzer._to(expected, data)
    raise UnsupportedObject(expected)


__all__ = (
    'serialyze',
)

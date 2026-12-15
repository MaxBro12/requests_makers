from __future__ import annotations
from collections.abc import Sequence, Mapping
from typing import Any, ClassVar, Protocol, Literal
from uuid import UUID
from enum import Enum
from decimal import Decimal
from datetime import datetime, date
from pydantic import BaseModel


class DataclassInstance(Protocol):
    __dataclass_fields__: ClassVar[dict[str, Any]]


# Полезные типы
type RHeaders = Mapping[str, str]
type ParamsPrimitive = str | int | float | bool | None
type RParams = Mapping[str, ParamsPrimitive]

# Json подобные объекты
type JsonPrimitive = str | int | float | bool | None
type JsonExtended = datetime | date | UUID | Decimal | Enum
type JsonBase = Mapping[str, JsonPrimitive | JsonPrimitive | JsonBase] | Sequence[JsonPrimitive | JsonPrimitive | JsonBase]
type JsonBaseS = Mapping[str, JsonPrimitive | JsonPrimitive | JsonBase]
type JsonLike = JsonPrimitive | JsonExtended | type | DataclassInstance | BaseModel | Mapping[str, JsonLike] | Sequence[JsonLike]

# Модели для преобразования
type ResponseModel = type | DataclassInstance | BaseModel
type ResponseModels = dict[int, ResponseModel] | None


Method = Literal['GET', 'POST', 'PUT', 'DELETE', 'HEAD', 'PATCH', 'OPTIONS']

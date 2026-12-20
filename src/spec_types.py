from __future__ import annotations
from collections.abc import Sequence, Mapping, Iterator
from typing import Any, ClassVar, Protocol, Literal, runtime_checkable
from types import GenericAlias
from pydantic import BaseModel


class DataclassInstance(Protocol):
    __dataclass_fields__: ClassVar[dict[str, Any]]


class RedisClient(Protocol):
    async def get_json(self, key: str, spec_app_prefix: str) -> JsonValue: ...


# Полезные типы
type RHeaders = Mapping[str, str]
type ParamsPrimitive = str | int | float | bool | None
type RParams = Mapping[str, ParamsPrimitive]

# Json подобные объекты
class DictConvertible(Protocol):
    def __iter__(self) -> Iterator[tuple[str, Any]]: ...

@runtime_checkable
class DictSerializable(Protocol):
    def to_dict(self) -> dict[str, Any]: ...

type JsonPrimitive = str | int | float | bool | None
type JsonValue = Mapping[str, JsonValue] | Sequence[JsonValue] | JsonPrimitive
type JsonLike = JsonValue | DataclassInstance | BaseModel | Mapping[str, JsonLike] | Sequence[JsonLike]
#type JsonExtended = datetime | date | UUID | Decimal | Enum
#type JsonBase = Mapping[str, JsonPrimitive | JsonPrimitive | JsonBase] | Sequence[JsonPrimitive | JsonPrimitive | JsonBase]
#type JsonBaseS = Mapping[str, JsonPrimitive | JsonPrimitive | JsonBase]
#type JsonBaseC = JsonPrimitive | JsonExtended | Mapping[str, JsonBaseC] | Sequence[JsonBaseC]

# Модели для преобразования без ResponseData
type ResponseModelNoRes = DataclassInstance | BaseModel | GenericAlias #\ type
type ResponseModelsNoRes = Mapping[int, type[ResponseModelNoRes]] | Sequence[type[ResponseModelNoRes]] | JsonValue


Method = Literal['GET', 'POST', 'PUT', 'DELETE', 'HEAD', 'PATCH', 'OPTIONS']

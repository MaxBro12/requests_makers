from __future__ import annotations
from collections.abc import Sequence, Mapping
from dataclasses import dataclass
from datetime import datetime
from multidict import CIMultiDictProxy
from time import time
from typing import Any
from .spec_types import JsonValue, ResponseModelNoRes, ResponseModelsNoRes
from .exceptions import ResponseStatusError, ResponseValueTypeError


@dataclass(frozen=True, slots=True)
class ResponseData:
    """
    Класс ответа на запрос:
        - url: URL запроса
        - status: статус код ответа
        - headers: заголовки ответа
        - json: данные ответа в формате json
        - date: дата и время когда пришел ответ: datetime
        - time: время ответа в формате timestamp

        Дополнительные методы:
        - date: время ответа в формате datetime
        - raise_for_status: вызов исключения если код ответа плохой
        - __getitem__: поддерживаются обращения к объектам в json
    """

    url: str
    status: int
    headers: CIMultiDictProxy[str]
    json: JsonValue
    time: float = time()

    @property
    def date(self) -> datetime:
        """
        Возвращает дату и время как объект datetime
        """
        return datetime.fromtimestamp(self.time)

    def raise_for_status(self, not_trigger_codes: list[int] | tuple[int, ...] | None = None) -> None:
        """
        Проверка статуса ответа, если он не 200, 204 вызывается ResponseStatusError
        Можно добавить коды на которые ошибка не будет райзиться.
        """
        if not_trigger_codes is None:
            not_trigger_codes = ()
        if self.status not in {200,204, *not_trigger_codes}:
            raise ResponseStatusError(self.status, self.headers, self.json)

    def __getitem__(self, key: str | int) -> JsonValue:
        if isinstance(self.json, Mapping) or (isinstance(self.json, Sequence) and type(key) is int):
            return self.json[key]
        raise ResponseValueTypeError(key, type(self.json))

    def __str__(self) -> str:
        return f'Response {self.url} > {self.status}'

    def __repr__(self) -> str:
        return f'ResponseData(url={self.url}, status={self.status}, headers={self.headers}, json={self.json}, time={self.time})'


type ResponseModel = ResponseModelNoRes | ResponseData | Sequence[ResponseModel]
type ResponseModels = Mapping[int, Any] #| Sequence[Any] | Any #ResponseModelsNoRes | Mapping[int, type[ResponseModel]] | Sequence[type[ResponseModel]]

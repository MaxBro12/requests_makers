import asyncio
from collections.abc import Coroutine, Sequence
from dataclasses import asdict, is_dataclass
import logging
from typing import Callable, Any, Mapping, Sequence
import json

import aiohttp
from pydantic import BaseModel

from .serialyzers import serialyze
from .response import ResponseData, ResponseModel, ResponseModels
from .spec_types import Method, JsonLike, JsonValue, RHeaders, RParams
from .exceptions import (
    RequestMethodNotFound,
    UnsupportedObject,
    ResponseValidationError, ResponseKeyError
)


logger = logging.getLogger(__name__)


class HttpMakerAsyncBase:
    """
    Базовый класс для асинхронного HTTPMakera.
    """
    _base_url: str
    _headers: RHeaders
    _params: RParams
    _timeout: int

    def __init__(
        self,
        base_url: str = '',
        base_headers: RHeaders | None = None,
        base_params: RParams | None = None,
        timeout_in_sec: int = 10,
    ):
        """
        Инициализация базового класса:
        - base_url: базовый url например http://127.0.0.1:8000
        - base_headers: заголовки которые будут отправляться с каждым запросом (например api-ключи)
        - base_params: редко используется особенно для старых api где api-ключ в параметрах
        - timeout_in_sec: базовый таймоут сессии
        """
        self._base_url = base_url.rstrip('/')
        self._headers = base_headers or {}
        self._params = base_params or {}
        self._timeout = timeout_in_sec

    def _full_path(self, path: str) -> str:
        """
        Возвращает полный путь для запроса, объединяя базовый URL и переданный путь.
        - path - Путь для запроса.
        return: Полный путь.
        """
        return self._base_url if path == '' else f'{self._base_url}/{path.lstrip('/')}'

    @staticmethod
    async def _get_response_data(
        response: aiohttp.ClientResponse,
    ) -> ResponseData:
        text = await response.text()
        if not text.strip():
            data = {}
        else:
            try:
                data = json.loads(text)
            except ValueError as e:
                logging.warning(f'_get_response_data > invalid json: {e}')
                data = {'data': text}
        return ResponseData(
            url=str(response.url),
            status=response.status,
            headers=response.headers,
            json=data,
        )

    def _full_haeders(self, adt_headers: RHeaders | None) -> RHeaders:
        """Совмещает заголовки с базовыми"""
        return {**self._headers, **adt_headers} if adt_headers else dict(self._headers)

    def _full_params(self, adt_params: RParams | None) -> RParams:
        """Совмещает параметры с базовыми"""
        return self._prepare_params({**self._params, **adt_params}) if adt_params \
        else self._prepare_params(self._params)

    @staticmethod
    def _prepare_params(params: RParams) -> RParams:
        """Подготовка параметров к адекватной передачи в aiohttp"""
        ans = {}
        for k, v in params.items():
            if type(v) is bool:
                ans[k] = "true" if v else "false"
                continue
            elif v is None:
                continue
            ans[k] = v
        return ans

    @classmethod
    def _model_to_json(cls, model: JsonLike) -> JsonValue | None:
        """Конвертирует словарь, модель датакласса или pydantic в json"""
        if model is None or isinstance(model, (str | int | float | bool | None)):
            return model
        elif is_dataclass(model):
            return asdict(model)
        elif isinstance(model, BaseModel):
            return model.model_dump()
        elif isinstance(model, Sequence):
            return [cls._model_to_json(m) for m in model]
        elif isinstance(model, Mapping):
            return {k: cls._model_to_json(v) for k,v in model.items()}
        raise UnsupportedObject(model)

    @staticmethod
    def _json_to_model(response: ResponseData, response_models: ResponseModels) -> ResponseModel | None:
        if response_models and response_models[response.status] not in (ResponseData, None):
            try:
                if isinstance(response_models[response.status], Sequence):
                    return tuple([serialyze(response_models[response.status], i) for i in response.json])
                return serialyze(response_models[response.status], response.json)
            except (ValueError, TypeError):
                raise ResponseValidationError(response.status, response_models[response.status])
            except KeyError:
                raise ResponseKeyError(response.url, response.status)
        return response

    @staticmethod
    def _extract_method(method: Method, session: aiohttp.ClientSession) -> Callable:
        """Возвращает метод сессии"""
        try:
            return {
                'GET': session.get,
                'POST': session.post,
                'PUT': session.put,
                'PATCH': session.patch,
                'DELETE': session.delete,
                'HEAD': session.head,
                'OPTIONS': session.options,
            }[method.upper()]
        except KeyError:
            logging.critical(
                f"{HttpMakerAsyncBase.__name__} > method not found > {method}"
            )
            raise RequestMethodNotFound(method)

    @staticmethod
    async def multi_call(*calls: Coroutine[Any, Any, Any]) -> tuple[ResponseData, ...]:
        """Вызов нескольких запросов параллельно через TaskGroup."""
        tasks: list[asyncio.Task[Any]] = []
        async with asyncio.TaskGroup() as tg:
            for coro in calls:
                tasks.append(tg.create_task(coro))
        return tuple(t.result() for t in tasks)

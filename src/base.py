import asyncio
import logging
import json
from collections.abc import Coroutine
from typing import Callable, Any, Mapping

import aiohttp

from .serialyzers import Serialyzer
from .response import ResponseData, ResponseModel, ResponseModels
from .spec_types import (
    Method, JsonLike, JsonValue,
    RHeaders, RParams, NoModelStrategy
)
from .exceptions import RequestMethodNotFound, ResponseKeyError


logger = logging.getLogger(__name__)



class HttpMakerAsyncBase:
    """
    Базовый класс для асинхронного HTTPMakera.
    """
    _base_url: str
    _headers: RHeaders
    _params: RParams
    _timeout: int
    _models: ResponseModels
    _response_validation_strategy: NoModelStrategy

    def __init__(
        self,
        base_url: str = '',
        base_headers: RHeaders | None = None,
        base_params: RParams | None = None,
        timeout_in_sec: int = 10,
        base_response_models: ResponseModels | None = None,
        response_validation_strategy: NoModelStrategy = NoModelStrategy.RAISE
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
        self._models = base_response_models or {}
        self._response_validation_strategy = response_validation_strategy

    @staticmethod
    def _response_from_cache(
        data: JsonValue, url: str | None = None,
        status: int | None = None,
        headers: Mapping[str, str] | None = None,
    ) -> ResponseData:
        """Получает кэш в формате json и переносит в ResponseData. \
        Замените в наследуемом классе если ваш кэш работает по другому"""
        return ResponseData(
            url=url or 'cached',
            status=status or 200,
            headers=headers or {'__cached__': 'true'},
            json=data
        )

    def _full_path(self, path: str) -> str:
        """
        Возвращает полный путь для запроса, объединяя базовый URL и переданный путь.
        - path - Путь для запроса.
        return: Полный путь.
        """
        return self._base_url if path == '' else f'{self._base_url}/{path.lstrip('/')}'

    @staticmethod
    async def _get_simple_response(
        response: aiohttp.ClientResponse,
    ) -> ResponseData:
        """Преобразует ответ aiohttp.ClientResponse в ResponseData.\
        Если не удалось преобразовать тип в json подобный ответ \
        поле ResponseData.json={'data': response.text()}"""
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

    def _full_models(self, adt_models: ResponseModels | None) -> ResponseModels | None:
        """Совмещает модели ответа с базовыми"""
        return {**self._models, **adt_models} if adt_models else self._models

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
        return Serialyzer.from_(model)

    def _json_to_model(
        self, response: ResponseData, response_models: ResponseModels | None,
        strategy: NoModelStrategy | None = None
    ) -> ResponseModel | JsonValue:
        """Преобразует ответ ResponseData в модели переданные в response_models, \
        совмещая статус ответа с указанной моделью Pydantic или Dataclass"""
        if response_models and response_models[response.status] not in (ResponseData, None):
            try:
                return Serialyzer.to(response_models[response.status], response.json)
            #except (ValueError, TypeError):
            #    raise ResponseValidationError(response.status, response_models[response.status])
            except KeyError:
                match strategy or self._response_validation_strategy:
                    case NoModelStrategy.RAISE:
                        raise ResponseKeyError(response.url, response.status)
                    case NoModelStrategy.RESPONSE:
                        return response
                    case NoModelStrategy.NONE:
                        return None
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

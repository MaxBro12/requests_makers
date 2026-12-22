import asyncio
import logging
from typing import Callable, Awaitable

import aiohttp

from .main_pre_class import HttpMakerAsyncBaseMiddle
from .session import HttpMakerSessionControl
from .response import ResponseData, ResponseModels, ResponseModel
from .exceptions import OutOfTries
from .spec_types import (
    RHeaders, RParams,
    JsonLike, JsonValue,
    NoModelStrategy, RedisClient, Method
)


logger = logging.getLogger(__name__)


class HttpMakerAsyncLong(HttpMakerAsyncBaseMiddle, HttpMakerSessionControl):
    """
    Асинхронный HTTP-клиент с улучшенной обработкой json ответа и контролем сессии.
    """
    def __init__(
        self,
        base_url: str = '',
        base_headers: RHeaders | None = None,
        base_params: RParams | None = None,
        tries_to_reconnect: int = 3,
        timeout_in_sec: int = 10,
        response_validation_strategy: NoModelStrategy = NoModelStrategy.RAISE,
        base_response_models: ResponseModels | None = None,
        parse_method: Callable[[aiohttp.ClientResponse], Awaitable[ResponseData]] | None = None,
        redis_prefix: str | None = None,
        session: aiohttp.ClientSession | None = None,
        connector: aiohttp.BaseConnector | None = None,
        auto_create_session: bool = True,
    ):
        """
        Инициализация асинхронного HTTP-клиента.

        - base_url: Базовый URL для всех запросов.
        - base_headers: Базовые заголовки для всех запросов.
        - base_params: Базовые параметры для всех запросов.
        - tries_to_reconnect: Количество попыток переподключения в случае ошибки.
        - timeout_in_sec: Тайм-аут в секундах для каждого запроса.
        - parse_method: Метод парсинга ответа.
        """
        HttpMakerAsyncBaseMiddle.__init__(self,
            base_url=base_url,
            base_headers=base_headers,
            base_params=base_params,
            tries_to_reconnect=tries_to_reconnect,
            response_validation_strategy=response_validation_strategy,
            base_response_models=base_response_models,
            timeout_in_sec=timeout_in_sec,
            parse_method=parse_method,
            redis_prefix=redis_prefix
        )
        HttpMakerSessionControl.__init__(self,
            timeout_in_sec=timeout_in_sec,
            session=session,
            connector=connector,
            auto_create_session=auto_create_session,
        )

    async def __execute(
        self,
        path: str,
        method: Method,
        data: dict | str | None = None,
        json: JsonLike = None,
        params: RParams | None = None,
        headers: RHeaders | None = None,
        try_wait_if_error: bool = True,
        request_timeout: float | None = None,
    ) -> ResponseData:
        """
        Выполняет HTTP-запрос с заданными параметрами.

        - path: Путь для запроса.
        - method: HTTP-метод.
        - data: Данные для отправки.
        - json: JSON-данные для отправки.
        - params: Параметры запроса.
        - headers: Заголовки запроса.
        - try_wait_if_error: Флаг, указывающий на необходимость ожидания перед повторной попыткой.
        return: Объект ResponseData с данными ответа.
        """
        for _ in range(self._tries_to_reconnect):
            try:
                async with self._extract_method(method, await self._ensure_session())(
                    url=self._full_path(path),
                    headers=self._full_haeders(headers),
                    params=self._full_params(params),
                    json=self._model_to_json(json),
                    data=data,
                    timeout=aiohttp.ClientTimeout(total=request_timeout or self._timeout)
                ) as res:
                    return await self._get_response_data(res)
            except aiohttp.ClientConnectorError as e:
                logging.error(f'{self.__class__.__name__} > Client connection error {e}')
                if try_wait_if_error:
                    await asyncio.sleep(10)
                    continue
                break
            except aiohttp.ConnectionTimeoutError as e:
                logging.error(f'{self.__class__.__name__} > Connection error: {e}')
                if try_wait_if_error:
                    await asyncio.sleep(10)
                    continue
                break
            except aiohttp.ClientError as e:
                logging.critical(f'{self.__class__.__name__} > Client error: {e}')
                if try_wait_if_error:
                    await asyncio.sleep(30)
                    continue
                break
        # Если все попытки исчерпаны, выбрасываем исключение OutOfTries.
        logging.critical(f'{self.__class__.__name__} > Tries out but no return')
        raise OutOfTries(path)

    async def _make(
        self,
        path: str = '',
        method: Method = 'GET',
        data: dict | str | None = None,
        json: JsonLike = None,
        params: RParams | None = None,
        headers: RHeaders | None = None,
        try_wait_if_error: bool = True,
        redis: RedisClient | None = None,
        key: str | None = None,
        request_timeout: float | None = None,
        response_models: ResponseModels | None = None,
        no_model_strategy: NoModelStrategy | None = None
    ) -> ResponseData | JsonValue | ResponseModel:
        """
        Выполняет HTTP-запрос с заданными параметрами.
        - path: URL для запроса.
        - method: HTTP-метод.
        - data: Данные для отправки.
        - json: JSON-данные для отправки.
        - params: Параметры запроса.
        - headers: Заголовки запроса.
        - try_wait_if_error: Подождать и попробовать снова при ошибке или вернуть ошибку.
        - redis: Клиент Redis для кэширования.
        - key: Ключ для кэширования.
        - request_timeout: float | None = None,
        - response_models: ResponseModels | None = None,
        - no_model_strategy: NoModelStrategy | None = None
        return: Объект ResponseData с данными ответа.
        """
        logging.debug(f'{self.__class__.__name__} > make -> {self._full_path(path)}')
        models = self._full_models(response_models)
        if redis is not None \
        and key is not None \
        and self._redis_prefix is not None:
            cached_data = await self._cache(key, redis)
            if cached_data:
                return self._json_to_model(
                    self._response_from_cache(cached_data),
                    models, no_model_strategy
                )
        return self._json_to_model(await self.__execute(
            path=path,
            method=method,
            data=data,
            json=json,
            params=params,
            headers=headers,
            try_wait_if_error=try_wait_if_error,
            request_timeout=request_timeout,
        ), models, no_model_strategy)

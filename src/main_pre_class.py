import logging
from typing import Callable, Awaitable

import aiohttp

from .base import HttpMakerAsyncBase
from .response import ResponseData, ResponseModels, ResponseModel
from .exceptions import UnableToParse
from .spec_types import (
    RHeaders, RParams,
    JsonLike, JsonValue,
    NoModelStrategy, RedisClient, Method
)


class HttpMakerAsyncBaseMiddle(HttpMakerAsyncBase):
    """
    Класс прослойка между базой и HttpMakerAsync с доп методами
    """

    _tries_to_reconnect: int
    _parse_method: Callable
    _redis_prefix: str | None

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
    ):
        super().__init__(
            base_url=base_url,
            base_headers=base_headers,
            base_params=base_params,
            timeout_in_sec=timeout_in_sec,
            base_response_models=base_response_models,
            response_validation_strategy=response_validation_strategy
        )

        if parse_method is None: # Если не передан метод парсинга, используем простой метод
            parse_method = self._get_simple_response

        self._parse_method = parse_method
        self._redis_prefix = redis_prefix
        self._tries_to_reconnect = tries_to_reconnect

    async def _cache(self, key: str, redis: RedisClient | None) -> JsonValue:
        """
        Возвращает кэш от редиса при наличии клиента redis (тут или через __init__)
        """
        if redis and self._redis_prefix:
            return await redis.get_json(
                key=key,
                spec_app_prefix=self._redis_prefix,
            )
        return None

    @staticmethod
    async def _get_response_by_content_type(
        response: aiohttp.ClientResponse,
    ) -> ResponseData:
        """
        Получает данные из ответа на основе типа контента.
        """
        content_type = 'empty'
        # Получаем тип контента (проверяем оба варианта регистра)
        try:
            content_type = (
                response.headers.get('Content-Type') or
                {name.lower(): val for name, val in response.headers}.get('content-type')
            )
        except ValueError:
            content_type = None

        if not content_type:
            logging.warning(f'{HttpMakerAsyncBaseMiddle.__name__} > no content-type header, set empty')
            content_type = 'empty'

        try:
            match content_type.split(';')[0].strip().lower():
                case 'application/json' | 'text/html':
                    data = await response.json(content_type=None if 'html' in content_type else 'json')
                    if type(data) is not dict:
                        data = {'data': data}
                case 'empty': # Попытка распарсить ответ если поля контента нет
                    data = await response.json(content_type='json')
                case _:
                    logging.warning(f'{HttpMakerAsyncBaseMiddle.__name__} > unreadable content type: {content_type}')
                    raise UnableToParse(str(response.url))
            return ResponseData(
                url=str(response.url),
                status=response.status,
                headers=response.headers,
                json=data,
            )
        except aiohttp.ContentTypeError as e:
            logging.error(e)
            raise UnableToParse(str(response.url))

    async def _get_response_data(
        self,
        response: aiohttp.ClientResponse,
    ) -> ResponseData:
        return await self._parse_method(response)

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
        raise NotImplementedError("Наследуемый класс должен реализовать этот метод")

    async def get(
        self,
        path: str = '',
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
        return await self._make(
            path=path, method='GET',
            data=data, json=json, params=params, headers=headers,
            try_wait_if_error=try_wait_if_error,
            redis=redis, key=key, request_timeout=request_timeout,
            response_models=response_models, no_model_strategy=no_model_strategy
        )

    async def post(
        self,
        path: str = '',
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
        return await self._make(
            path=path,
            method='POST',
            data=data,
            json=json,
            params=params,
            headers=headers,
            try_wait_if_error=try_wait_if_error,
            redis=redis,
            key=key,
            request_timeout=request_timeout,
            response_models=response_models,
            no_model_strategy=no_model_strategy
        )

    async def put(
        self,
        path: str = '',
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
        return await self._make(
            path=path,
            method='PUT',
            data=data,
            json=json,
            params=params,
            headers=headers,
            try_wait_if_error=try_wait_if_error,
            redis=redis,
            key=key,
            request_timeout=request_timeout,
            response_models=response_models,
            no_model_strategy=no_model_strategy
        )

    async def delete(
        self,
        path: str = '',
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
        return await self._make(
            path=path,
            method='DELETE',
            data=data,
            json=json,
            params=params,
            headers=headers,
            try_wait_if_error=try_wait_if_error,
            redis=redis,
            key=key,
            request_timeout=request_timeout,
            response_models=response_models,
            no_model_strategy=no_model_strategy
        )

    async def patch(
        self,
        path: str = '',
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
        return await self._make(
            path=path,
            method='PATCH',
            data=data,
            json=json,
            params=params,
            headers=headers,
            try_wait_if_error=try_wait_if_error,
            redis=redis,
            key=key,
            request_timeout=request_timeout,
            response_models=response_models,
            no_model_strategy=no_model_strategy
        )

    async def head(
        self,
        path: str = '',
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
        return await self._make(
            path=path,
            method='HEAD',
            data=data,
            json=json,
            params=params,
            headers=headers,
            try_wait_if_error=try_wait_if_error,
            redis=redis,
            key=key,
            request_timeout=request_timeout,
            response_models=response_models,
            no_model_strategy=no_model_strategy
        )

    async def options(
        self,
        path: str = '',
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
        return await self._make(
            path=path,
            method='OPTIONS',
            data=data,
            json=json,
            params=params,
            headers=headers,
            try_wait_if_error=try_wait_if_error,
            redis=redis,
            key=key,
            request_timeout=request_timeout,
            response_models=response_models,
            no_model_strategy=no_model_strategy
        )

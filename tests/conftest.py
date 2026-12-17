import pytest
import time
from typing import AsyncGenerator
from unittest.mock import AsyncMock, MagicMock, patch

from httpx import AsyncClient, ASGITransport


#@pytest.fixture
#def mock_redis():
#    """Создает мок для Redis"""
#    mock = AsyncMock(spec=redis_a.Redis)
#    mock_data = {}
#    mock_expires = {}
#
#    async def mock_get(key):
#        return mock_data.get(key)
#
#    async def mock_set(key: str, value: str, ex: int):
#        mock_data[key] = value
#        mock_expires[key] = time.time() + ex
#        return None
#
#    async def mock_delete(key: str):
#        mock_data.pop(key, None)
#        mock_expires.pop(key, None)
#        return None
#
#    async def mock_scan_iter(key: str):
#        for k in list(mock_data.keys()):
#            if key[:-1] in k:
#                yield k
#
#    async def mock_unlink(key: str):
#        return mock_delete(key)
#
#    mock.get.side_effect = mock_get
#    mock.set.side_effect = mock_set
#    mock.delete.side_effect = mock_delete
#    mock.unlink.side_effect = mock_unlink
#    mock.scan_iter.side_effect = mock_scan_iter
#    return mock
#
#
#@pytest.fixture
#def mock_redis_pool():
#    """Мок пула соединений"""
#    return MagicMock(spec=redis_a.ConnectionPool)


@pytest.fixture
async def redis_client(mock_redis, mock_redis_pool):
    """Создает экземпляр RedisClient с замоканным Redis"""
    with patch('redis.asyncio.Redis', return_value=mock_redis):
        #client = RedisClient(mock_redis_pool, "test_prefix", expire=3600)
        ## Заменяем приватный клиент на наш мок
        #client._RedisClient__client = mock_redis
        #return client
        raise NotImplementedError()


@pytest.fixture
def mock_http_session():
    session = MagicMock()
    session.closed = False
    session.get = MagicMock()
    session.post = MagicMock()
    session.put = MagicMock()
    session.delete = MagicMock()
    session.patch = MagicMock()

    return session

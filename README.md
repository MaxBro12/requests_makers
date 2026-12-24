# Requests Makers

[english version](https://github.com/MaxBro12/Requests-Makers/blob/main/README_EN.md)

По прозьбам вынес из [core](https://github.com/MaxBro12/core.git) в отдельный репозиторий.

Библиотека для удобной работы с API запросами. Из коробки вы получаете кэширование redis, сериализацию ответа и ответа в python объекты (Dataclass и pydantic), лимитирование и контроль сессий. Доступны разные классы как для полной универсальности, так и для микросервисного взаимодействия.

# ! ИСПОЛЬЗОВАНИЕ С CORE !

Сейчас [core](https://github.com/MaxBro12/core.git) использует старую версию библиотеки до ниже перечисленных измений. Установка одновременно `core<0.2.0` и этой библиотеки может привести к ошибкам. Дождитесь выхода core 2й версии.

# Изменения 0.2.0

#### ResponseData

- `headers` теперь использует встроенный `CIMultiDictProxy`
- `date` -> `time` мы часто в коде используем сравнение с timestamp так зачем нагружать цп и память? Теперь мы храним float запроса а не дату. Никаких внешних изменений делать не нужно тк `date` теперь свойство `ResponseData`
- Добавленна поддержка json lists теперь можно обращаться в `__getitem__` не только как к словарю но и списку.

### Валидация json <-> Model

- Все классы научились упаковывать модели `pydantic` и `dataclasses` в json и обратно. Поддержка обычных классов python будет добавлена позднее. Подробнее далее

# Возможности

## Упаковка запросов

Вам не нужно устанавливать сессии, дублировать заголовки, отслеживать лимиты, валидировать ответы. Создамим класс-сервис для работы с микросервисом

```python
from requests_makers import HttpMakerMicroAsyncLong

class TestService(HttpMakerMicroAsyncLong):
    def __init__(self):
        super().__init__(
            base_url='http://localhost:8000', # базовый путь до эндпойнтов
            base_headers={ # Базовые заголовки будут в каждом запросе, например 'Accept': 'application/json'
                'Access-Code': 'test_code',
            },
            redis_prefix=settings.SERVICE_REDIS_PREFIX, # если подключен редис можно указать префикс приложения
        )
        
    async def users(self) -> ResponseData:
        return await self.get( # get запрос
            '/users', # первый аргумент это относительный путь от base_url
            params={'skip': 10} # параметры запроса
        )

test_service = TestService() # создадим инстанс
```

Отправится запрос на `http://localhost:8000/users?skip=10` с заголовками `{'Access-Code': 'test_code'}`.
Теперь в любой точке приложения вызываем `res = await test_service.users()`
В ответ на users вернется ResponseData если не установлена валидация ответа.

## Валидация ответа

Любой ответ, при указании `response_models`, можно валидировать в переданный формат. Если указанный код ответа не найден в моделях произойдет то что вы указали в `no_model_strategy`.

```python
res = await self.get('/test', response_models={
    200: TestModel,
    401: dict[str, str]
}, no_model_strategy=NoModelStrategy.NONE)
```

В данном примере, если статус ответ от ручки будет 200, res будем моделью TestModel (если это dataclass или pydantic). Если ответ 401, то res это словарь. А если код 500 то res = None. Так же базовые модели модели и стратегию можно указать при инициализации класса.

```python
class TestService(HttpMakerMicroAsyncLong):
    def __init__(self):
        super().__init__(
            base_url='http://localhost:8000',
            response_validation_strategy=NoModelStrategy.RESPONSE, # Вернуть ResponseData, по умолчанию стоит RAISE - вызвать исключение
            base_response_models={
                404: dict[str, str],
                500: dict[str, str],
            }
        )
```

## Кэширование

Используя [RedisClient](https://github.com/MaxBro12/RedisClient), передаем клиент в функцию запроса (или любой класс реализующий `get_json`):

```python
async def users(self, redis: RedisClient) -> ResponseData:
    return await self.get( # get запрос
        '/users', # первый аргумент это относительный путь от base_url
        params={'skip': 10}, # параметры запроса
        redis=redis,
        key='users' # Не обязательный аргумент 
    )
```

Key это не обязательный аргумент, используейте если у вас сложная структура сохранения кэша, базово используется префикс приложения + path.
Метод попробует взять кэш и проволидировать его. Если вы кэшируете по свойму переопределите метод `_response_from_cache`.

## Лимиты

Защищаем сервисы от частыйх запросов запросов

```python
from requests_makers.limiter import CallsPerSecondLimiter, WindowRateLimiter
```

# Установка

```sh
uv add git+https://github.com/MaxBro12/redis_client.git
pip install git+https://github.com/MaxBro12/redis_client.git
```

```python
from redis_client import RedisClient
```

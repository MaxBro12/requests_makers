__version__ = '0.2.0'


import logging

from .main import HttpMakerAsync
from .main_long import HttpMakerAsyncLong
from .micro import HttpMakerMicroAsync
from .micro_long import HttpMakerMicroAsyncLong
from .response import ResponseData
from .spec_types import NoModelStrategy


__all__ = (
    'HttpMakerAsync',
    'HttpMakerAsyncLong',
    'HttpMakerMicroAsync',
    'HttpMakerMicroAsyncLong',
    'ResponseData',
    'NoModelStrategy',
)


# Настройка корневого логгера библиотеки
logger = logging.getLogger("requests_makers")
logger.addHandler(logging.NullHandler())

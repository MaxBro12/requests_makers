__version__ = '0.2.0'


import logging

#from .main import HttpMakerAsync
#from .long import HttpMakerAsyncLong
#from .micro import HttpMakerMicroAsync
#from .micro_long import HttpMakerMicroAsyncLong
#from .response import ResponseData
#
#
#__all__ = (
#    'HttpMakerAsync',
#    'HttpMakerAsyncLong',
#    'HttpMakerMicroAsync',
#    'HttpMakerMicroAsyncLong',
#    'ResponseData',
#)


# Настройка корневого логгера библиотеки
logger = logging.getLogger("requests_makers")
logger.addHandler(logging.NullHandler())

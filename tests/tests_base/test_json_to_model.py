import pytest
from src.base import HttpMakerAsyncBase
from src.response import ResponseData


from tests.blob import *


b = HttpMakerAsyncBase('')


def test_response():
    ans = b._json_to_model(json_to_model_abc, {200: ResponseData})
    assert type(ans) is ResponseData
    assert ans is json_to_model_abc


# ======== Dataclasses =========
def test_dataclass():
    ans = b._json_to_model(json_to_model_abc, {200: DataFrozenSlots})
    assert type(ans) is DataFrozenSlots
    assert ans.a == True
    assert ans.a2 == False
    assert ans.b == '123456789qwertyuiopasdfghjklzxcvbnm,.<>/;:\'"[]{}'
    assert ans.c == 1.123456


def test_dataclass_inner():
    ans = b._json_to_model(json_to_model_inner, {200: DataWithInner})
    assert type(ans) is DataWithInner
    assert ans.a == 123456
    assert ans.inner.b == 'qwerty'


def test_dataclass_sequance():
    ans = b._json_to_model(json_to_models_abc, {200: tuple[DataFrozenSlots]})
    assert type(ans) is tuple
    assert len(ans) == 3
    assert type(ans[0]) is DataFrozenSlots


# ============== Pydantic ==============
def test_pydantic():
    ans = b._json_to_model(json_to_model_abc, {200: PydanticBase})
    assert type(ans) is PydanticBase
    assert ans.a == True
    assert ans.a2 == False
    assert ans.b == '123456789qwertyuiopasdfghjklzxcvbnm,.<>/;:\'"[]{}'
    assert ans.c == 1.123456


def test_pydantic_inner():
    ans = b._json_to_model(json_to_model_inner, {200: PydanticWithInner})
    assert type(ans) is PydanticWithInner
    assert ans.a == 123456
    assert ans.inner.b == 'qwerty'


def test_pydantic_sequance():
    ans = b._json_to_model(json_to_models_abc, {200: tuple[PydanticBase]})
    assert type(ans) is tuple
    assert len(ans) == 3
    assert type(ans[0]) is PydanticBase

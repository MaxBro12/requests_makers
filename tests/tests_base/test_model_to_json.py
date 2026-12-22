import pytest
from pydantic import BaseModel
from dataclasses import dataclass

from src.requests_makers.base import HttpMakerAsyncBase
from src.requests_makers.exceptions import UnsupportedObject

from tests.blob import *


b = HttpMakerAsyncBase('')


def test_dict_is_dict():
    """Обычный словарь передается корректно"""
    t = {'a': 10, 1: 100,  1.2: '100'}
    assert t == b._model_to_json(t)


# ======= Тесты с dataclasses ======
def test_dataclass():
    """Объекты должны валидно пересоздаваться"""
    t1 = DataBase()
    t2 = DataFrozenSlots()
    t3 = DataSlots()
    t4 = DataFrozen()

    t1_a = b._model_to_json(t1)
    t2_a = b._model_to_json(t2)
    t3_a = b._model_to_json(t3)
    t4_a = b._model_to_json(t4)

    t1_b = DataBase(**t1_a)
    t2_b = DataFrozenSlots(**t2_a)
    t3_b = DataSlots(**t3_a)
    t4_b = DataFrozen(**t4_a)

    assert t1 == t1_b
    assert t2 == t2_b
    assert t3 == t3_b
    assert t4 == t4_b


def test_dataclass_inners():
    a = DataWithInner(10, DataInner('qwerty'))
    ans = b._model_to_json(a)
    assert type(ans) is dict
    assert ans['a'] == 10
    assert ans['inner']['b'] == 'qwerty'


# ======= Тесты с pydantic ======
def test_pydantic():
    t = PydanticBase()
    t_a = b._model_to_json(t)
    t_b = PydanticBase(**t_a)
    assert t == t_b


def test_pydantic_inners():
    a = PydanticWithInner(a=10, inner=PydanticInner(b='qwerty'))
    ans = b._model_to_json(a)
    assert type(ans) is dict
    assert ans['a'] == 10
    assert ans['inner']['b'] == 'qwerty'


def test_list():
    """Прогон разных списков"""
    a1 = [1,2,3,4,5,6]
    assert a1 == b._model_to_json(a1)
    a2 = ['q', 'w', 'e', 'r', 't', 'y']
    assert a2 == b._model_to_json(a2)
    a3 = [{'a': 1}, {'b': 2}, {'c': 3}]
    assert a3 == b._model_to_json(a3)
    a4 = None
    assert a4 == b._model_to_json(a4)

    class A5(BaseModel):
        a: int
    a5 = (A5(a=1), A5(a=2), A5(a=3))
    assert [{'a': 1}, {'a': 2}, {'a': 3}] == b._model_to_json(a5)

    @dataclass
    class A6:
        a: int
    a5 = (A6(a=1), A6(a=2), A6(a=3))
    assert [{'a': 1}, {'a': 2}, {'a': 3}] == b._model_to_json(a5)


async def test_incorrect():
    """Передаю обычный класс который пока не поддерживается"""
    class Model:
        a: bool = True
        a2: bool = False
        b: str = '123456789qwertyuiopasdfghjklzxcvbnm,.<>/;:\'"[]{}'
        c: float = 1.123456

    with pytest.raises(UnsupportedObject):
        b._model_to_json(Model())

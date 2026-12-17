from dataclasses import dataclass
from pydantic import BaseModel


@dataclass
class DataBase:
    a: bool = True
    a2: bool = False
    b: str = '123456789qwertyuiopasdfghjklzxcvbnm,.<>/;:\'"[]{}'
    c: float = 1.123456


@dataclass(frozen=True, slots=True)
class DataFrozenSlots:
    a: bool = True
    a2: bool = False
    b: str = '123456789qwertyuiopasdfghjklzxcvbnm,.<>/;:\'"[]{}'
    c: float = 1.123456


@dataclass(slots=True)
class DataSlots:
    a: bool = True
    a2: bool = False
    b: str = '123456789qwertyuiopasdfghjklzxcvbnm,.<>/;:\'"[]{}'
    c: float = 1.123456


@dataclass(frozen=True)
class DataFrozen:
    a: bool = True
    a2: bool = False
    b: str = '123456789qwertyuiopasdfghjklzxcvbnm,.<>/;:\'"[]{}'
    c: float = 1.123456


class PydanticBase(BaseModel):
    a: bool = True
    a2: bool = False
    b: str = '123456789qwertyuiopasdfghjklzxcvbnm,.<>/;:\'"[]{}'
    c: float = 1.123456


@dataclass
class DataInner:
    b: str


@dataclass
class DataWithInner:
    a: int
    inner: DataInner


class PydanticInner(BaseModel):
    b: str


class PydanticWithInner(BaseModel):
    a: int
    inner: PydanticInner

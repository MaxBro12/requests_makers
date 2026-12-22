import pytest
from src.requests_makers.exceptions import ResponseStatusError

from tests.blob import simple_status_200, simple_status_404, simple_status_405, simple_json_list


def test_response_no_raise_status():
    try:
        simple_status_200.raise_for_status()
        assert True
    except ResponseStatusError:
        assert False


def test_response_raise():
    with pytest.raises(ResponseStatusError):
        simple_status_404.raise_for_status()


def test_response_raise_with_extra():
    with pytest.raises(ResponseStatusError):
        simple_status_405.raise_for_status((404,))


def test_response_no_raise_extra():
    try:
        simple_status_404.raise_for_status((404,))
        assert True
    except ResponseStatusError:
        assert False


def test_get_correct():
    assert simple_status_200['ids'] == [1, 2, 3, 4, 5]
    assert simple_json_list[2] == 3

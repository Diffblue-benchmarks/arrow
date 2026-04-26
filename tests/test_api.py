import pytest
import arrow
from arrow import api
from arrow.factory import ArrowFactory
from arrow.arrow import Arrow


def test_get_returns_arrow():
    result = api.get("2023-01-01")
    assert isinstance(result, Arrow)


def test_get_with_no_args_returns_arrow():
    result = api.get()
    assert isinstance(result, Arrow)


def test_utcnow_returns_arrow():
    result = api.utcnow()
    assert isinstance(result, Arrow)


def test_utcnow_is_utc():
    result = api.utcnow()
    assert result.tzname() == "UTC"


def test_now_returns_arrow():
    result = api.now()
    assert isinstance(result, Arrow)


def test_now_with_tz_returns_arrow():
    result = api.now("US/Eastern")
    assert isinstance(result, Arrow)


def test_factory_returns_arrow_factory():
    result = api.factory(Arrow)
    assert isinstance(result, ArrowFactory)


def test_factory_with_custom_type():
    class CustomArrow(Arrow):
        pass

    result = api.factory(CustomArrow)
    assert isinstance(result, ArrowFactory)
    custom = result.utcnow()
    assert isinstance(custom, CustomArrow)

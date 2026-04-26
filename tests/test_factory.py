"""Unit tests for arrow.factory.ArrowFactory."""

import calendar
from datetime import date, datetime, timezone
from decimal import Decimal
from time import struct_time

import pytest
import pytz

from arrow.arrow import Arrow
from arrow.factory import ArrowFactory


@pytest.fixture
def factory():
    return ArrowFactory()


# ArrowFactory.__init__

def test_init_default_type():
    f = ArrowFactory()
    assert f.type is Arrow


def test_init_custom_type():
    class MyArrow(Arrow):
        pass
    f = ArrowFactory(type=MyArrow)
    assert f.type is MyArrow


# ArrowFactory.utcnow

def test_utcnow_returns_arrow(factory):
    result = factory.utcnow()
    assert isinstance(result, Arrow)


def test_utcnow_is_utc(factory):
    result = factory.utcnow()
    assert result.utcoffset().total_seconds() == 0


# ArrowFactory.now

def test_now_no_arg_returns_arrow(factory):
    result = factory.now()
    assert isinstance(result, Arrow)


def test_now_with_string_tz(factory):
    result = factory.now("US/Eastern")
    assert isinstance(result, Arrow)
    assert result.tzname() in ("EST", "EDT")


def test_now_with_tzinfo(factory):
    tz = pytz.timezone("US/Pacific")
    result = factory.now(tz)
    assert isinstance(result, Arrow)


def test_now_with_offset_string(factory):
    result = factory.now("+02:00")
    assert isinstance(result, Arrow)
    assert result.utcoffset().total_seconds() == 7200


# ArrowFactory.get — no args

def test_get_no_args_returns_utcnow(factory):
    result = factory.get()
    assert isinstance(result, Arrow)
    assert result.utcoffset().total_seconds() == 0


def test_get_no_args_tzinfo_string(factory):
    result = factory.get(tzinfo="US/Eastern")
    assert isinstance(result, Arrow)


def test_get_no_args_tzinfo_object(factory):
    result = factory.get(tzinfo=pytz.utc)
    assert isinstance(result, Arrow)


# ArrowFactory.get — one arg: int/float timestamp

def test_get_int_timestamp(factory):
    result = factory.get(0)
    assert isinstance(result, Arrow)
    assert result.year == 1970


def test_get_float_timestamp(factory):
    result = factory.get(1367992474.293378)
    assert isinstance(result, Arrow)


def test_get_decimal_timestamp(factory):
    result = factory.get(Decimal("1367992474"))
    assert isinstance(result, Arrow)


def test_get_timestamp_with_tzinfo(factory):
    result = factory.get(0, tzinfo=pytz.timezone("US/Eastern"))
    assert isinstance(result, Arrow)


# ArrowFactory.get — one arg: None raises TypeError

def test_get_none_raises(factory):
    with pytest.raises(TypeError, match="Cannot parse argument of type None"):
        factory.get(None)


# ArrowFactory.get — one arg: Arrow

def test_get_arrow_object(factory):
    arw = Arrow(2020, 1, 1, tzinfo=timezone.utc)
    result = factory.get(arw)
    assert isinstance(result, Arrow)
    assert result.year == 2020


# ArrowFactory.get — one arg: datetime

def test_get_naive_datetime(factory):
    dt = datetime(2020, 6, 15, 12, 0, 0)
    result = factory.get(dt)
    assert isinstance(result, Arrow)
    assert result.year == 2020 and result.month == 6


def test_get_aware_datetime(factory):
    dt = datetime(2020, 6, 15, 12, 0, 0, tzinfo=timezone.utc)
    result = factory.get(dt)
    assert isinstance(result, Arrow)


# ArrowFactory.get — one arg: date

def test_get_date_object(factory):
    d = date(2020, 3, 15)
    result = factory.get(d)
    assert isinstance(result, Arrow)
    assert result.year == 2020 and result.month == 3 and result.day == 15


# ArrowFactory.get — one arg: tzinfo

def test_get_tzinfo_object(factory):
    tz = pytz.timezone("US/Eastern")
    result = factory.get(tz)
    assert isinstance(result, Arrow)


# ArrowFactory.get — one arg: str (ISO)

def test_get_iso_string(factory):
    result = factory.get("2013-09-29T01:26:43.830580")
    assert isinstance(result, Arrow)
    assert result.year == 2013 and result.month == 9 and result.day == 29


def test_get_iso_string_with_tz(factory):
    result = factory.get("2013-09-29T01:26:43+05:00")
    assert isinstance(result, Arrow)


# ArrowFactory.get — one arg: struct_time

def test_get_struct_time(factory):
    st = datetime(1970, 1, 1, 0, 0, 0).timetuple()
    result = factory.get(struct_time(st))
    assert isinstance(result, Arrow)


# ArrowFactory.get — one arg: iso calendar tuple

def test_get_iso_calendar_tuple(factory):
    result = factory.get((2013, 18, 7))
    assert isinstance(result, Arrow)
    assert result.year == 2013


# ArrowFactory.get — one arg: unsupported type raises

def test_get_unsupported_type_raises(factory):
    with pytest.raises(TypeError, match="Cannot parse single argument"):
        factory.get([2020, 1, 1])


# ArrowFactory.get — two args: datetime + tzinfo/str

def test_get_datetime_and_tz_string(factory):
    dt = datetime(2013, 5, 5)
    result = factory.get(dt, "US/Pacific")
    assert isinstance(result, Arrow)


def test_get_datetime_and_tzinfo(factory):
    dt = datetime(2013, 5, 5)
    result = factory.get(dt, pytz.utc)
    assert isinstance(result, Arrow)


def test_get_datetime_invalid_second_arg_raises(factory):
    with pytest.raises(TypeError, match="Cannot parse two arguments"):
        factory.get(datetime(2013, 5, 5), 42)


# ArrowFactory.get — two args: date + tzinfo/str

def test_get_date_and_tz_string(factory):
    d = date(2013, 5, 5)
    result = factory.get(d, "US/Pacific")
    assert isinstance(result, Arrow)


def test_get_date_and_tzinfo(factory):
    d = date(2013, 5, 5)
    result = factory.get(d, pytz.utc)
    assert isinstance(result, Arrow)


def test_get_date_invalid_second_arg_raises(factory):
    with pytest.raises(TypeError, match="Cannot parse two arguments"):
        factory.get(date(2013, 5, 5), 42)


# ArrowFactory.get — two args: str + format

def test_get_str_and_format(factory):
    result = factory.get("2013-05-05 12:30:45", "YYYY-MM-DD HH:mm:ss")
    assert isinstance(result, Arrow)
    assert result.year == 2013 and result.month == 5 and result.day == 5


def test_get_str_and_list_of_formats(factory):
    result = factory.get("2013-05-05 12:30:45", ["MM/DD/YYYY", "YYYY-MM-DD HH:mm:ss"])
    assert isinstance(result, Arrow)


# ArrowFactory.get — two args: unsupported combination

def test_get_two_unsupported_args_raises(factory):
    with pytest.raises(TypeError, match="Cannot parse two arguments"):
        factory.get(42, 42)


# ArrowFactory.get — 3+ args (datetime constructor)

def test_get_three_args(factory):
    result = factory.get(2013, 5, 5)
    assert isinstance(result, Arrow)
    assert result.year == 2013 and result.month == 5 and result.day == 5


def test_get_six_args(factory):
    result = factory.get(2013, 5, 5, 12, 30, 45)
    assert isinstance(result, Arrow)
    assert result.hour == 12 and result.minute == 30


# ArrowFactory.get — kwargs edge cases

def test_get_with_extra_kwargs_treated_as_constructor(factory):
    result = factory.get(2020, 1, 1, tzinfo=timezone.utc)
    assert isinstance(result, Arrow)


def test_get_normalize_whitespace(factory):
    result = factory.get("  2013-09-29T01:26:43  ", normalize_whitespace=True)
    assert isinstance(result, Arrow)
    assert result.year == 2013

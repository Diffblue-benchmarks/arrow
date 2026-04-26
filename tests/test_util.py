"""Unit tests for arrow/util.py."""

import datetime

import pytest

from arrow.util import (
    is_timestamp,
    iso_to_gregorian,
    next_weekday,
    normalize_timestamp,
    validate_bounds,
    validate_ordinal,
)
from arrow.constants import MAX_ORDINAL, MAX_TIMESTAMP, MAX_TIMESTAMP_MS, MAX_TIMESTAMP_US, MIN_ORDINAL


class TestNextWeekday:
    def test_next_weekday_monday_after_epoch(self):
        result = next_weekday(datetime.datetime(1970, 1, 1), 0)
        assert result == datetime.datetime(1970, 1, 5)

    def test_next_weekday_same_day(self):
        # Thursday is weekday 3; epoch is Thursday
        result = next_weekday(datetime.datetime(1970, 1, 1), 3)
        assert result == datetime.datetime(1970, 1, 1)

    def test_next_weekday_sunday_after_epoch(self):
        result = next_weekday(datetime.datetime(1970, 1, 1), 6)
        assert result == datetime.datetime(1970, 1, 4)

    def test_next_weekday_invalid_negative(self):
        with pytest.raises(ValueError):
            next_weekday(datetime.datetime(2020, 1, 1), -1)

    def test_next_weekday_invalid_too_large(self):
        with pytest.raises(ValueError):
            next_weekday(datetime.datetime(2020, 1, 1), 7)


class TestIsTimestamp:
    def test_is_timestamp_bool_returns_false(self):
        assert is_timestamp(True) is False
        assert is_timestamp(False) is False

    def test_is_timestamp_int(self):
        assert is_timestamp(0) is True
        assert is_timestamp(1609459200) is True

    def test_is_timestamp_float(self):
        assert is_timestamp(1609459200.5) is True

    def test_is_timestamp_numeric_string(self):
        assert is_timestamp("1609459200") is True
        assert is_timestamp("1609459200.5") is True

    def test_is_timestamp_non_numeric_string(self):
        assert is_timestamp("not-a-timestamp") is False

    def test_is_timestamp_list_returns_false(self):
        assert is_timestamp([1, 2, 3]) is False

    def test_is_timestamp_none_returns_false(self):
        assert is_timestamp(None) is False


class TestValidateOrdinal:
    def test_validate_ordinal_valid(self):
        validate_ordinal(1)
        validate_ordinal(MAX_ORDINAL)

    def test_validate_ordinal_bool_raises_type_error(self):
        with pytest.raises(TypeError):
            validate_ordinal(True)

    def test_validate_ordinal_float_raises_type_error(self):
        with pytest.raises(TypeError):
            validate_ordinal(1.5)

    def test_validate_ordinal_string_raises_type_error(self):
        with pytest.raises(TypeError):
            validate_ordinal("1")

    def test_validate_ordinal_too_small_raises_value_error(self):
        with pytest.raises(ValueError):
            validate_ordinal(MIN_ORDINAL - 1)

    def test_validate_ordinal_too_large_raises_value_error(self):
        with pytest.raises(ValueError):
            validate_ordinal(MAX_ORDINAL + 1)


class TestNormalizeTimestamp:
    def test_normalize_timestamp_normal(self):
        ts = MAX_TIMESTAMP - 1
        assert normalize_timestamp(ts) == ts

    def test_normalize_timestamp_milliseconds(self):
        ms_ts = MAX_TIMESTAMP + 1
        result = normalize_timestamp(ms_ts)
        assert result == ms_ts / 1000

    def test_normalize_timestamp_microseconds(self):
        us_ts = MAX_TIMESTAMP_MS + 1
        result = normalize_timestamp(us_ts)
        assert result == us_ts / 1_000_000

    def test_normalize_timestamp_too_large_raises(self):
        with pytest.raises(ValueError):
            normalize_timestamp(MAX_TIMESTAMP_US + 1)


class TestIsoToGregorian:
    def test_iso_to_gregorian_valid(self):
        result = iso_to_gregorian(2020, 1, 1)
        assert result == datetime.date(2019, 12, 30)

    def test_iso_to_gregorian_week_1_day_4(self):
        # 4th Jan is always in ISO week 1
        result = iso_to_gregorian(2020, 1, 4)
        assert result == datetime.date(2020, 1, 2)

    def test_iso_to_gregorian_invalid_week_zero(self):
        with pytest.raises(ValueError):
            iso_to_gregorian(2020, 0, 1)

    def test_iso_to_gregorian_invalid_week_54(self):
        with pytest.raises(ValueError):
            iso_to_gregorian(2020, 54, 1)

    def test_iso_to_gregorian_invalid_day_zero(self):
        with pytest.raises(ValueError):
            iso_to_gregorian(2020, 1, 0)

    def test_iso_to_gregorian_invalid_day_eight(self):
        with pytest.raises(ValueError):
            iso_to_gregorian(2020, 1, 8)

    def test_iso_to_gregorian_week_53(self):
        # 2015 has 53 ISO weeks
        result = iso_to_gregorian(2015, 53, 1)
        assert result == datetime.date(2015, 12, 28)


class TestValidateBounds:
    def test_validate_bounds_open(self):
        validate_bounds("()")

    def test_validate_bounds_open_closed(self):
        validate_bounds("(]")

    def test_validate_bounds_closed_open(self):
        validate_bounds("[)")

    def test_validate_bounds_closed(self):
        validate_bounds("[]")

    def test_validate_bounds_invalid(self):
        with pytest.raises(ValueError):
            validate_bounds("invalid")

    def test_validate_bounds_empty_raises(self):
        with pytest.raises(ValueError):
            validate_bounds("")

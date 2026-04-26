"""Unit tests for Arrow.span_range with exact=True (lines 713-722)."""

import datetime

import pytest
from dateutil.relativedelta import relativedelta

from arrow.arrow import Arrow


def test_span_range_exact_basic_yields_tuples():
    start = datetime.datetime(2013, 5, 5, 12, 30)
    end = datetime.datetime(2013, 5, 5, 14, 15)
    result = list(Arrow.span_range("hour", start, end, exact=True))
    assert len(result) > 0
    for floor, ceil in result:
        assert isinstance(floor, Arrow)
        assert isinstance(ceil, Arrow)


def test_span_range_exact_first_floor_is_exact_start():
    start = datetime.datetime(2013, 5, 5, 12, 30)
    end = datetime.datetime(2013, 5, 5, 14, 15)
    result = list(Arrow.span_range("hour", start, end, exact=True))
    floor, _ = result[0]
    assert floor.minute == 30


def test_span_range_exact_last_ceil_truncated_to_end():
    start = datetime.datetime(2013, 5, 5, 12, 30)
    end = datetime.datetime(2013, 5, 5, 13, 45)
    result = list(Arrow.span_range("hour", start, end, exact=True))
    assert len(result) > 0
    _, last_ceil = result[-1]
    end_arrow = Arrow.fromdatetime(end)
    assert last_ceil <= end_arrow + relativedelta(microseconds=1)


def test_span_range_exact_ceil_truncated_with_open_bound():
    start = datetime.datetime(2013, 5, 5, 12, 0)
    end = datetime.datetime(2013, 5, 5, 13, 45)
    result = list(Arrow.span_range("hour", start, end, bounds="[)", exact=True))
    assert len(result) > 0
    _, last_ceil = result[-1]
    end_arrow = Arrow.fromdatetime(end)
    assert last_ceil < end_arrow


def test_span_range_exact_ceil_truncated_with_closed_bound():
    start = datetime.datetime(2013, 5, 5, 12, 0)
    end = datetime.datetime(2013, 5, 5, 13, 45)
    result = list(Arrow.span_range("hour", start, end, bounds="[]", exact=True))
    assert len(result) > 0
    _, last_ceil = result[-1]
    end_arrow = Arrow.fromdatetime(end)
    assert last_ceil == end_arrow


def test_span_range_exact_single_span():
    start = datetime.datetime(2013, 5, 5, 12, 15)
    end = datetime.datetime(2013, 5, 5, 12, 45)
    result = list(Arrow.span_range("hour", start, end, exact=True))
    assert len(result) == 1
    floor, ceil = result[0]
    assert floor.minute == 15
    end_arrow = Arrow.fromdatetime(end)
    assert ceil <= end_arrow


def test_span_range_exact_floor_equals_end_breaks():
    # When floor == end the loop should break with no yield
    start = datetime.datetime(2013, 5, 5, 12, 0)
    end = Arrow(2013, 5, 5, 12, 0)
    result = list(Arrow.span_range("hour", start, end, exact=True))
    assert result == []


def test_span_range_exact_multiple_hours():
    start = datetime.datetime(2013, 5, 5, 10, 0)
    end = datetime.datetime(2013, 5, 5, 12, 0)
    result = list(Arrow.span_range("hour", start, end, exact=True))
    assert len(result) >= 2
    for floor, ceil in result:
        assert floor <= ceil


def test_span_range_exact_with_limit():
    start = datetime.datetime(2013, 5, 5, 10, 0)
    end = datetime.datetime(2013, 5, 5, 15, 0)
    result = list(Arrow.span_range("hour", start, end, limit=2, exact=True))
    assert len(result) <= 2


def test_span_range_exact_day_frame():
    start = datetime.datetime(2013, 5, 1, 6, 0)
    end = datetime.datetime(2013, 5, 3, 18, 0)
    result = list(Arrow.span_range("day", start, end, exact=True))
    assert len(result) > 0
    for floor, ceil in result:
        assert isinstance(floor, Arrow)
        assert isinstance(ceil, Arrow)

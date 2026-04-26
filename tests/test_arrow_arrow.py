"""Unit tests for arrow.arrow.Arrow class."""

import datetime
from datetime import timezone, timedelta

import pytest
from dateutil import tz as dateutil_tz
from dateutil.relativedelta import relativedelta

from arrow.arrow import Arrow


# ── Fixtures ────────────────────────────────────────────────────────────────

@pytest.fixture
def utc_arrow():
    return Arrow(2023, 6, 15, 12, 30, 45, 123456)


@pytest.fixture
def aware_arrow():
    return Arrow(2023, 6, 15, 12, 30, 45, 0, "US/Eastern")


# ── Arrow.__init__ ───────────────────────────────────────────────────────────

def test_init_defaults_to_utc():
    a = Arrow(2023, 1, 1)
    assert a.tzinfo == timezone.utc


def test_init_with_string_tzinfo():
    a = Arrow(2023, 1, 1, tzinfo="US/Pacific")
    assert a.utcoffset() is not None


def test_init_with_tzinfo_object():
    tz = dateutil_tz.gettz("Europe/Berlin")
    a = Arrow(2023, 6, 15, 12, tzinfo=tz)
    assert a.tzinfo == tz


def test_init_with_fold_kwarg():
    a = Arrow(2023, 1, 1, fold=1)
    assert a.fold == 1


def test_init_all_fields():
    a = Arrow(2023, 6, 15, 12, 30, 45, 999)
    assert a.year == 2023
    assert a.month == 6
    assert a.day == 15
    assert a.hour == 12
    assert a.minute == 30
    assert a.second == 45
    assert a.microsecond == 999


# ── Arrow.now ────────────────────────────────────────────────────────────────

def test_now_returns_arrow():
    a = Arrow.now()
    assert isinstance(a, Arrow)


def test_now_with_timezone():
    tz = dateutil_tz.gettz("US/Eastern")
    a = Arrow.now(tz)
    assert a.tzinfo == tz


def test_now_no_arg_has_tzinfo():
    a = Arrow.now()
    assert a.tzinfo is not None


# ── Arrow.utcnow ─────────────────────────────────────────────────────────────

def test_utcnow_returns_arrow():
    a = Arrow.utcnow()
    assert isinstance(a, Arrow)


def test_utcnow_is_utc():
    a = Arrow.utcnow()
    assert a.utcoffset() == timedelta(0)


# ── Arrow.fromtimestamp ──────────────────────────────────────────────────────

def test_fromtimestamp_int():
    ts = 1686825045
    a = Arrow.fromtimestamp(ts, timezone.utc)
    assert a.timestamp() == pytest.approx(ts, abs=1)


def test_fromtimestamp_float():
    ts = 1686825045.5
    a = Arrow.fromtimestamp(ts, timezone.utc)
    assert isinstance(a, Arrow)


def test_fromtimestamp_str():
    a = Arrow.fromtimestamp("1686825045", timezone.utc)
    assert isinstance(a, Arrow)


def test_fromtimestamp_string_tz():
    a = Arrow.fromtimestamp(1686825045, "US/Eastern")
    assert isinstance(a, Arrow)


def test_fromtimestamp_invalid_raises():
    with pytest.raises(ValueError):
        Arrow.fromtimestamp("not_a_timestamp", timezone.utc)


def test_fromtimestamp_no_tz_defaults_local():
    a = Arrow.fromtimestamp(1686825045)
    assert a.tzinfo is not None


# ── Arrow.utcfromtimestamp ───────────────────────────────────────────────────

def test_utcfromtimestamp_int():
    a = Arrow.utcfromtimestamp(0)
    assert a.year == 1970
    assert a.utcoffset() == timedelta(0)


def test_utcfromtimestamp_float():
    a = Arrow.utcfromtimestamp(1686825045.5)
    assert isinstance(a, Arrow)


def test_utcfromtimestamp_str():
    a = Arrow.utcfromtimestamp("1686825045")
    assert isinstance(a, Arrow)


def test_utcfromtimestamp_invalid_raises():
    with pytest.raises(ValueError):
        Arrow.utcfromtimestamp("nope")


# ── Arrow.fromdatetime ───────────────────────────────────────────────────────

def test_fromdatetime_aware():
    dt = datetime.datetime(2023, 6, 15, 12, 0, 0, tzinfo=timezone.utc)
    a = Arrow.fromdatetime(dt)
    assert a.year == 2023


def test_fromdatetime_naive_defaults_utc():
    dt = datetime.datetime(2023, 6, 15)
    a = Arrow.fromdatetime(dt)
    assert a.tzinfo == timezone.utc


def test_fromdatetime_with_replacement_tz():
    dt = datetime.datetime(2023, 6, 15, tzinfo=timezone.utc)
    tz = dateutil_tz.gettz("US/Eastern")
    a = Arrow.fromdatetime(dt, tzinfo=tz)
    assert a.tzinfo == tz


def test_fromdatetime_with_string_tz():
    dt = datetime.datetime(2023, 6, 15)
    a = Arrow.fromdatetime(dt, tzinfo="US/Pacific")
    assert isinstance(a, Arrow)


# ── Arrow.fromdate ───────────────────────────────────────────────────────────

def test_fromdate_defaults_utc():
    d = datetime.date(2023, 6, 15)
    a = Arrow.fromdate(d)
    assert a.hour == 0
    assert a.tzinfo == timezone.utc


def test_fromdate_with_tz():
    d = datetime.date(2023, 6, 15)
    tz = dateutil_tz.gettz("US/Eastern")
    a = Arrow.fromdate(d, tzinfo=tz)
    assert a.tzinfo == tz


# ── Arrow.strptime ───────────────────────────────────────────────────────────

def test_strptime_basic():
    a = Arrow.strptime("2023-06-15", "%Y-%m-%d")
    assert a.year == 2023
    assert a.month == 6
    assert a.day == 15


def test_strptime_with_tzinfo():
    a = Arrow.strptime("2023-06-15", "%Y-%m-%d", tzinfo=timezone.utc)
    assert a.tzinfo == timezone.utc


def test_strptime_no_tzinfo_from_format():
    a = Arrow.strptime("2023-06-15 12:30:00", "%Y-%m-%d %H:%M:%S")
    assert isinstance(a, Arrow)


# ── Arrow.fromordinal ────────────────────────────────────────────────────────

def test_fromordinal_basic():
    a = Arrow.fromordinal(737741)
    assert isinstance(a, Arrow)
    assert a.year == 2020


def test_fromordinal_epoch():
    # ordinal 1 = 0001-01-01
    a = Arrow.fromordinal(1)
    assert a.year == 1
    assert a.month == 1
    assert a.day == 1


# ── Arrow.range ──────────────────────────────────────────────────────────────

def test_range_basic_hour():
    start = Arrow(2023, 6, 15, 10, 0, 0)
    end = Arrow(2023, 6, 15, 12, 0, 0)
    result = list(Arrow.range("hour", start, end))
    assert len(result) == 3
    assert result[0].hour == 10
    assert result[2].hour == 12


def test_range_with_limit():
    start = Arrow(2023, 6, 15, 0, 0, 0)
    result = list(Arrow.range("hour", start, limit=3))
    assert len(result) == 3


def test_range_day():
    start = Arrow(2023, 6, 1)
    end = Arrow(2023, 6, 3)
    result = list(Arrow.range("day", start, end))
    assert len(result) == 3


def test_range_no_end_no_limit_raises():
    start = Arrow(2023, 6, 15)
    with pytest.raises(ValueError):
        list(Arrow.range("day", start))


def test_range_with_tz():
    start = Arrow(2023, 6, 1, 0, 0, 0)
    end = Arrow(2023, 6, 3, 0, 0, 0)
    result = list(Arrow.range("day", start, end, tz="US/Eastern"))
    assert len(result) == 3


def test_range_month_clip():
    start = Arrow(2023, 1, 31)
    end = Arrow(2023, 3, 31)
    result = list(Arrow.range("month", start, end))
    assert len(result) == 3


# ── Arrow.span ───────────────────────────────────────────────────────────────

def test_span_hour():
    a = Arrow(2023, 6, 15, 12, 30, 45)
    floor, ceil = a.span("hour")
    assert floor.hour == 12
    assert floor.minute == 0
    assert ceil.hour == 12
    assert ceil.minute == 59


def test_span_day():
    a = Arrow(2023, 6, 15, 12, 30, 45)
    floor, ceil = a.span("day")
    assert floor.hour == 0
    assert ceil.hour == 23


def test_span_week():
    a = Arrow(2023, 6, 15)
    floor, ceil = a.span("week")
    assert isinstance(floor, Arrow)
    assert isinstance(ceil, Arrow)


def test_span_month():
    a = Arrow(2023, 6, 15)
    floor, ceil = a.span("month")
    assert floor.day == 1
    assert ceil.month == 6


def test_span_quarter():
    a = Arrow(2023, 6, 15)
    floor, ceil = a.span("quarter")
    assert isinstance(floor, Arrow)
    assert isinstance(ceil, Arrow)


def test_span_count():
    a = Arrow(2023, 6, 15)
    floor, ceil = a.span("day", count=2)
    assert isinstance(floor, Arrow)
    assert isinstance(ceil, Arrow)


def test_span_bounds_inclusive():
    a = Arrow(2023, 6, 15, 12, 30)
    floor, ceil = a.span("hour", bounds="[]")
    # With [] the floor and ceil microseconds differ from default
    assert isinstance(floor, Arrow)


def test_span_exact():
    a = Arrow(2023, 6, 15, 12, 30)
    floor, ceil = a.span("hour", exact=True)
    assert floor.minute == 30


def test_span_week_start():
    a = Arrow(2023, 6, 15)
    floor, ceil = a.span("week", week_start=7)  # Sunday
    assert isinstance(floor, Arrow)


def test_span_invalid_week_start():
    a = Arrow(2023, 6, 15)
    with pytest.raises(ValueError):
        a.span("week", week_start=8)


# ── Arrow.floor ──────────────────────────────────────────────────────────────

def test_floor_hour():
    a = Arrow(2023, 6, 15, 12, 30, 45)
    f = a.floor("hour")
    assert f.hour == 12
    assert f.minute == 0
    assert f.second == 0


def test_floor_day():
    a = Arrow(2023, 6, 15, 12, 30, 45)
    f = a.floor("day")
    assert f.hour == 0


# ── Arrow.ceil ───────────────────────────────────────────────────────────────

def test_ceil_hour():
    a = Arrow(2023, 6, 15, 12, 30, 45)
    c = a.ceil("hour")
    assert c.hour == 12
    assert c.minute == 59
    assert c.second == 59


def test_ceil_day():
    a = Arrow(2023, 6, 15, 12, 30, 45)
    c = a.ceil("day")
    assert c.hour == 23


# ── Arrow.span_range ─────────────────────────────────────────────────────────

def test_span_range_hour():
    start = datetime.datetime(2023, 6, 15, 10, 0, 0)
    end = datetime.datetime(2023, 6, 15, 12, 0, 0)
    result = list(Arrow.span_range("hour", start, end))
    assert len(result) > 0
    for floor, ceil in result:
        assert isinstance(floor, Arrow)
        assert isinstance(ceil, Arrow)


def test_span_range_day():
    start = datetime.datetime(2023, 6, 1)
    end = datetime.datetime(2023, 6, 3)
    result = list(Arrow.span_range("day", start, end))
    assert len(result) >= 1


def test_span_range_with_tz():
    start = datetime.datetime(2023, 6, 1)
    end = datetime.datetime(2023, 6, 2)
    result = list(Arrow.span_range("day", start, end, tz="US/Eastern"))
    assert len(result) >= 1


def test_span_range_bounds():
    start = datetime.datetime(2023, 6, 1)
    end = datetime.datetime(2023, 6, 2)
    result = list(Arrow.span_range("day", start, end, bounds="[]"))
    assert len(result) >= 1


# ── Arrow.interval ───────────────────────────────────────────────────────────

def test_interval_basic():
    start = datetime.datetime(2023, 6, 15, 10, 0, 0)
    end = datetime.datetime(2023, 6, 15, 16, 0, 0)
    result = list(Arrow.interval("hour", start, end, interval=2))
    assert len(result) >= 1


def test_interval_invalid_raises():
    start = datetime.datetime(2023, 6, 15, 10, 0, 0)
    end = datetime.datetime(2023, 6, 15, 12, 0, 0)
    with pytest.raises(ValueError):
        list(Arrow.interval("hour", start, end, interval=0))


# ── Arrow.__repr__ ───────────────────────────────────────────────────────────

def test_repr(utc_arrow):
    r = repr(utc_arrow)
    assert r.startswith("<Arrow [")
    assert r.endswith("]>")


# ── Arrow.__str__ ────────────────────────────────────────────────────────────

def test_str(utc_arrow):
    s = str(utc_arrow)
    assert "2023-06-15" in s


# ── Arrow.__format__ ─────────────────────────────────────────────────────────

def test_format_with_format_string(utc_arrow):
    s = format(utc_arrow, "YYYY-MM-DD")
    assert s == "2023-06-15"


def test_format_empty_string(utc_arrow):
    s = format(utc_arrow, "")
    assert "2023-06-15" in s


# ── Arrow.__hash__ ───────────────────────────────────────────────────────────

def test_hash(utc_arrow):
    h = hash(utc_arrow)
    assert isinstance(h, int)


def test_hash_in_set(utc_arrow):
    s = {utc_arrow}
    assert utc_arrow in s


# ── Arrow.__getattr__ ────────────────────────────────────────────────────────

def test_getattr_week(utc_arrow):
    w = utc_arrow.week
    assert isinstance(w, int)
    assert 1 <= w <= 53


def test_getattr_quarter(utc_arrow):
    q = utc_arrow.quarter
    assert q == 2  # June is Q2


def test_getattr_datetime_attr(utc_arrow):
    # year is a datetime attribute
    assert utc_arrow.year == 2023


def test_getattr_missing_raises(utc_arrow):
    with pytest.raises(AttributeError):
        _ = utc_arrow._nonexistent_private_attr


# ── Arrow.tzinfo ─────────────────────────────────────────────────────────────

def test_tzinfo_property(utc_arrow):
    tz = utc_arrow.tzinfo
    assert tz is not None


# ── Arrow.datetime ───────────────────────────────────────────────────────────

def test_datetime_property(utc_arrow):
    dt = utc_arrow.datetime
    assert isinstance(dt, datetime.datetime)
    assert dt.year == 2023


# ── Arrow.naive ──────────────────────────────────────────────────────────────

def test_naive_property(utc_arrow):
    n = utc_arrow.naive
    assert isinstance(n, datetime.datetime)
    assert n.tzinfo is None


# ── Arrow.timestamp ──────────────────────────────────────────────────────────

def test_timestamp(utc_arrow):
    ts = utc_arrow.timestamp()
    assert isinstance(ts, float)


# ── Arrow.int_timestamp ──────────────────────────────────────────────────────

def test_int_timestamp(utc_arrow):
    ts = utc_arrow.int_timestamp
    assert isinstance(ts, int)


# ── Arrow.float_timestamp ────────────────────────────────────────────────────

def test_float_timestamp(utc_arrow):
    ts = utc_arrow.float_timestamp
    assert isinstance(ts, float)


# ── Arrow.fold ───────────────────────────────────────────────────────────────

def test_fold_default(utc_arrow):
    assert utc_arrow.fold == 0


def test_fold_one():
    a = Arrow(2023, 1, 1, fold=1)
    assert a.fold == 1


# ── Arrow.ambiguous ──────────────────────────────────────────────────────────

def test_ambiguous_utc(utc_arrow):
    assert utc_arrow.ambiguous is False


# ── Arrow.imaginary ──────────────────────────────────────────────────────────

def test_imaginary_utc(utc_arrow):
    assert utc_arrow.imaginary is False


# ── Arrow.clone ──────────────────────────────────────────────────────────────

def test_clone(utc_arrow):
    cloned = utc_arrow.clone()
    assert cloned == utc_arrow
    assert cloned is not utc_arrow


# ── Arrow.replace ────────────────────────────────────────────────────────────

def test_replace_year(utc_arrow):
    replaced = utc_arrow.replace(year=2000)
    assert replaced.year == 2000
    assert replaced.month == utc_arrow.month


def test_replace_tzinfo(utc_arrow):
    tz = dateutil_tz.gettz("US/Eastern")
    replaced = utc_arrow.replace(tzinfo=tz)
    assert replaced.tzinfo == tz


def test_replace_fold(utc_arrow):
    replaced = utc_arrow.replace(fold=1)
    assert replaced.fold == 1


def test_replace_invalid_key_raises(utc_arrow):
    with pytest.raises(ValueError):
        utc_arrow.replace(invalid_key=1)


def test_replace_week_raises(utc_arrow):
    with pytest.raises(ValueError):
        utc_arrow.replace(week=10)


def test_replace_quarter_raises(utc_arrow):
    with pytest.raises(ValueError):
        utc_arrow.replace(quarter=2)


# ── Arrow.shift ──────────────────────────────────────────────────────────────

def test_shift_years(utc_arrow):
    shifted = utc_arrow.shift(years=1)
    assert shifted.year == 2024


def test_shift_months(utc_arrow):
    shifted = utc_arrow.shift(months=-6)
    assert shifted.month == 12
    assert shifted.year == 2022


def test_shift_days(utc_arrow):
    shifted = utc_arrow.shift(days=10)
    assert shifted.day == 25


def test_shift_weeks(utc_arrow):
    shifted = utc_arrow.shift(weeks=2)
    assert shifted.day == 29


def test_shift_quarters(utc_arrow):
    shifted = utc_arrow.shift(quarters=1)
    assert shifted.month == 9


def test_shift_weekday(utc_arrow):
    # utc_arrow is 2023-06-15 (Thursday=3), shift to Monday=0
    shifted = utc_arrow.shift(weekday=0)
    assert shifted.isoweekday() == 1


def test_shift_invalid_key_raises(utc_arrow):
    with pytest.raises(ValueError):
        utc_arrow.shift(invalid=1)


# ── Arrow.to ─────────────────────────────────────────────────────────────────

def test_to_string_tz(utc_arrow):
    converted = utc_arrow.to("US/Eastern")
    assert isinstance(converted, Arrow)


def test_to_tzinfo_object(utc_arrow):
    tz = dateutil_tz.gettz("US/Eastern")
    converted = utc_arrow.to(tz)
    assert isinstance(converted, Arrow)


def test_to_preserves_instant(utc_arrow):
    converted = utc_arrow.to("US/Eastern")
    assert utc_arrow.timestamp() == pytest.approx(converted.timestamp())


# ── Arrow.format ─────────────────────────────────────────────────────────────

def test_format_date(utc_arrow):
    s = utc_arrow.format("YYYY-MM-DD")
    assert s == "2023-06-15"


def test_format_with_locale(utc_arrow):
    s = utc_arrow.format("MMMM", locale="en-us")
    assert s == "June"


# ── Arrow.humanize ───────────────────────────────────────────────────────────

def test_humanize_now():
    a = Arrow.utcnow()
    result = a.humanize()
    assert "just now" in result or "seconds" in result or "now" in result.lower()


def test_humanize_past():
    a = Arrow.utcnow().shift(hours=-2)
    result = a.humanize()
    assert "ago" in result


def test_humanize_future():
    a = Arrow.utcnow().shift(hours=2)
    result = a.humanize()
    assert "in" in result


def test_humanize_with_other_arrow():
    a = Arrow(2023, 6, 15, 12, 0, 0)
    other = Arrow(2023, 6, 15, 10, 0, 0)
    result = a.humanize(other)
    assert "in" in result


def test_humanize_with_other_datetime():
    a = Arrow(2023, 6, 15, 12, 0, 0)
    other = datetime.datetime(2023, 6, 15, 10, 0, 0, tzinfo=timezone.utc)
    result = a.humanize(other)
    assert isinstance(result, str)


def test_humanize_only_distance():
    a = Arrow.utcnow().shift(hours=-2)
    result = a.humanize(only_distance=True)
    assert "ago" not in result


def test_humanize_granularity_second():
    a = Arrow.utcnow().shift(seconds=-30)
    result = a.humanize(granularity="second")
    assert isinstance(result, str)


def test_humanize_granularity_minute():
    a = Arrow.utcnow().shift(minutes=-5)
    result = a.humanize(granularity="minute")
    assert "minute" in result


def test_humanize_granularity_hour():
    a = Arrow.utcnow().shift(hours=-3)
    result = a.humanize(granularity="hour")
    assert "hour" in result


def test_humanize_granularity_day():
    a = Arrow.utcnow().shift(days=-3)
    result = a.humanize(granularity="day")
    assert "day" in result


def test_humanize_granularity_week():
    a = Arrow.utcnow().shift(weeks=-3)
    result = a.humanize(granularity="week")
    assert "week" in result


def test_humanize_granularity_month():
    a = Arrow.utcnow().shift(months=-3)
    result = a.humanize(granularity="month")
    assert "month" in result


def test_humanize_granularity_year():
    a = Arrow.utcnow().shift(years=-3)
    result = a.humanize(granularity="year")
    assert "year" in result


def test_humanize_granularity_quarter():
    a = Arrow.utcnow().shift(months=-6)
    result = a.humanize(granularity="quarter")
    assert isinstance(result, str)


def test_humanize_granularity_list():
    a = Arrow.utcnow().shift(hours=-2, minutes=-30)
    result = a.humanize(granularity=["hour", "minute"])
    assert isinstance(result, str)


def test_humanize_granularity_list_single_item():
    a = Arrow.utcnow().shift(hours=-2)
    result = a.humanize(granularity=["hour"])
    assert isinstance(result, str)


def test_humanize_invalid_other_type():
    a = Arrow.utcnow()
    with pytest.raises(TypeError):
        a.humanize(other="not_a_valid_type")


def test_humanize_invalid_granularity():
    a = Arrow.utcnow()
    with pytest.raises(ValueError):
        a.humanize(granularity="invalid")


def test_humanize_empty_granularity_list():
    a = Arrow.utcnow()
    with pytest.raises(ValueError):
        a.humanize(granularity=[])


def test_humanize_naive_other():
    a = Arrow(2023, 6, 15, 12, 0, 0)
    other = datetime.datetime(2023, 6, 15, 10, 0, 0)  # naive
    result = a.humanize(other)
    assert isinstance(result, str)


# ── Arrow.dehumanize ─────────────────────────────────────────────────────────

def test_dehumanize_basic():
    a = Arrow(2023, 6, 15, 12, 0, 0)
    result = a.dehumanize("2 days ago")
    assert result.day == 13


def test_dehumanize_future():
    a = Arrow(2023, 6, 15, 12, 0, 0)
    result = a.dehumanize("in a month")
    assert result.month > 6 or result.year > 2023


def test_dehumanize_now():
    a = Arrow(2023, 6, 15, 12, 0, 0)
    result = a.dehumanize("just now")
    assert isinstance(result, Arrow)


def test_dehumanize_invalid_locale():
    a = Arrow.utcnow()
    with pytest.raises(ValueError):
        a.dehumanize("2 days ago", locale="xx_XX")


def test_dehumanize_invalid_string():
    a = Arrow.utcnow()
    with pytest.raises(ValueError):
        a.dehumanize("completely invalid blah blah blah")


# ── Arrow.is_between ─────────────────────────────────────────────────────────

def test_is_between_open_bounds():
    start = Arrow(2023, 6, 1)
    end = Arrow(2023, 6, 30)
    mid = Arrow(2023, 6, 15)
    assert mid.is_between(start, end) is True


def test_is_between_at_start_exclusive():
    start = Arrow(2023, 6, 1)
    end = Arrow(2023, 6, 30)
    assert start.is_between(start, end, bounds="()") is False


def test_is_between_at_start_inclusive():
    start = Arrow(2023, 6, 1)
    end = Arrow(2023, 6, 30)
    assert start.is_between(start, end, bounds="[]") is True


def test_is_between_at_end_exclusive():
    start = Arrow(2023, 6, 1)
    end = Arrow(2023, 6, 30)
    assert end.is_between(start, end, bounds="()") is False


def test_is_between_at_end_inclusive():
    start = Arrow(2023, 6, 1)
    end = Arrow(2023, 6, 30)
    assert end.is_between(start, end, bounds="[]") is True


def test_is_between_outside():
    start = Arrow(2023, 6, 1)
    end = Arrow(2023, 6, 30)
    outside = Arrow(2023, 7, 1)
    assert outside.is_between(start, end) is False


def test_is_between_invalid_start_type():
    a = Arrow.utcnow()
    end = Arrow.utcnow()
    with pytest.raises(TypeError):
        a.is_between("not_arrow", end)


def test_is_between_invalid_end_type():
    a = Arrow.utcnow()
    start = Arrow.utcnow()
    with pytest.raises(TypeError):
        a.is_between(start, "not_arrow")


# ── Arrow.date ───────────────────────────────────────────────────────────────

def test_date_method(utc_arrow):
    d = utc_arrow.date()
    assert isinstance(d, datetime.date)
    assert d.year == 2023
    assert d.month == 6
    assert d.day == 15


# ── Arrow.time ───────────────────────────────────────────────────────────────

def test_time_method(utc_arrow):
    t = utc_arrow.time()
    assert isinstance(t, datetime.time)
    assert t.hour == 12
    assert t.tzinfo is None


# ── Arrow.timetz ─────────────────────────────────────────────────────────────

def test_timetz_method(utc_arrow):
    t = utc_arrow.timetz()
    assert isinstance(t, datetime.time)
    assert t.tzinfo is not None


# ── Arrow.astimezone ─────────────────────────────────────────────────────────

def test_astimezone(utc_arrow):
    tz = dateutil_tz.gettz("US/Eastern")
    dt = utc_arrow.astimezone(tz)
    assert isinstance(dt, datetime.datetime)
    assert dt.tzinfo == tz


# ── Arrow.utcoffset ──────────────────────────────────────────────────────────

def test_utcoffset_utc(utc_arrow):
    offset = utc_arrow.utcoffset()
    assert offset == timedelta(0)


# ── Arrow.dst ────────────────────────────────────────────────────────────────

def test_dst_utc(utc_arrow):
    d = utc_arrow.dst()
    # UTC may return None or timedelta(0)
    assert d is None or d == timedelta(0)


# ── Arrow.timetuple ──────────────────────────────────────────────────────────

def test_timetuple(utc_arrow):
    import time
    tt = utc_arrow.timetuple()
    assert isinstance(tt, time.struct_time)
    assert tt.tm_year == 2023


# ── Arrow.utctimetuple ───────────────────────────────────────────────────────

def test_utctimetuple(utc_arrow):
    import time
    tt = utc_arrow.utctimetuple()
    assert isinstance(tt, time.struct_time)


# ── Arrow.toordinal ──────────────────────────────────────────────────────────

def test_toordinal(utc_arrow):
    ordinal = utc_arrow.toordinal()
    assert isinstance(ordinal, int)
    assert ordinal > 0


# ── Arrow.weekday ────────────────────────────────────────────────────────────

def test_weekday(utc_arrow):
    # 2023-06-15 is Thursday = 3
    assert utc_arrow.weekday() == 3


# ── Arrow.isoweekday ─────────────────────────────────────────────────────────

def test_isoweekday(utc_arrow):
    # 2023-06-15 is Thursday = 4 in ISO
    assert utc_arrow.isoweekday() == 4


# ── Arrow.isocalendar ────────────────────────────────────────────────────────

def test_isocalendar(utc_arrow):
    cal = utc_arrow.isocalendar()
    assert len(cal) == 3
    assert cal[0] == 2023


# ── Arrow.isoformat ──────────────────────────────────────────────────────────

def test_isoformat(utc_arrow):
    s = utc_arrow.isoformat()
    assert "2023-06-15" in s
    assert "T" in s


# ── Arrow.ctime ──────────────────────────────────────────────────────────────

def test_ctime(utc_arrow):
    s = utc_arrow.ctime()
    assert "2023" in s
    assert "Jun" in s


# ── Arrow.strftime ───────────────────────────────────────────────────────────

def test_strftime(utc_arrow):
    s = utc_arrow.strftime("%Y-%m-%d")
    assert s == "2023-06-15"


# ── Arrow.for_json ───────────────────────────────────────────────────────────

def test_for_json(utc_arrow):
    s = utc_arrow.for_json()
    assert isinstance(s, str)
    assert "2023-06-15" in s


# ── Arrow.__add__ ────────────────────────────────────────────────────────────

def test_add_timedelta(utc_arrow):
    result = utc_arrow + timedelta(days=1)
    assert result.day == 16


def test_add_relativedelta(utc_arrow):
    result = utc_arrow + relativedelta(months=1)
    assert result.month == 7


def test_add_invalid_returns_not_implemented(utc_arrow):
    result = utc_arrow.__add__("invalid")
    assert result is NotImplemented


# ── Arrow.__radd__ ───────────────────────────────────────────────────────────

def test_radd(utc_arrow):
    result = timedelta(days=1) + utc_arrow
    assert result.day == 16


# ── Arrow.__sub__ ────────────────────────────────────────────────────────────

def test_sub_timedelta(utc_arrow):
    result = utc_arrow - timedelta(days=1)
    assert result.day == 14


def test_sub_relativedelta(utc_arrow):
    result = utc_arrow - relativedelta(months=1)
    assert result.month == 5


def test_sub_datetime(utc_arrow):
    dt = datetime.datetime(2023, 6, 14, 12, 30, 45, tzinfo=timezone.utc)
    diff = utc_arrow - dt
    assert isinstance(diff, timedelta)
    assert diff.days == 1


def test_sub_arrow(utc_arrow):
    other = Arrow(2023, 6, 14, 12, 30, 45)
    diff = utc_arrow - other
    assert isinstance(diff, timedelta)


def test_sub_invalid_returns_not_implemented(utc_arrow):
    result = utc_arrow.__sub__("invalid")
    assert result is NotImplemented


# ── Arrow.__rsub__ ───────────────────────────────────────────────────────────

def test_rsub_datetime(utc_arrow):
    dt = datetime.datetime(2023, 6, 16, 12, 30, 46, tzinfo=timezone.utc)
    diff = dt - utc_arrow
    assert isinstance(diff, timedelta)
    assert diff.total_seconds() > 0


def test_rsub_invalid_returns_not_implemented(utc_arrow):
    result = utc_arrow.__rsub__("invalid")
    assert result is NotImplemented


# ── Arrow.__eq__ ─────────────────────────────────────────────────────────────

def test_eq_same_arrow(utc_arrow):
    other = Arrow(2023, 6, 15, 12, 30, 45, 123456)
    assert utc_arrow == other


def test_eq_different_arrow(utc_arrow):
    other = Arrow(2023, 1, 1)
    assert not (utc_arrow == other)


def test_eq_datetime(utc_arrow):
    dt = datetime.datetime(2023, 6, 15, 12, 30, 45, 123456, tzinfo=timezone.utc)
    assert utc_arrow == dt


def test_eq_non_datetime_type(utc_arrow):
    assert not (utc_arrow == "not_a_datetime")


# ── Arrow.__ne__ ─────────────────────────────────────────────────────────────

def test_ne_different(utc_arrow):
    other = Arrow(2023, 1, 1)
    assert utc_arrow != other


def test_ne_same(utc_arrow):
    other = Arrow(2023, 6, 15, 12, 30, 45, 123456)
    assert not (utc_arrow != other)


def test_ne_non_datetime_type(utc_arrow):
    assert utc_arrow != "not_a_datetime"


# ── Arrow.__gt__ ─────────────────────────────────────────────────────────────

def test_gt_true(utc_arrow):
    earlier = Arrow(2023, 1, 1)
    assert utc_arrow > earlier


def test_gt_false(utc_arrow):
    later = Arrow(2023, 12, 31)
    assert not (utc_arrow > later)


def test_gt_non_datetime_type(utc_arrow):
    result = utc_arrow.__gt__("invalid")
    assert result is NotImplemented


# ── Arrow.__ge__ ─────────────────────────────────────────────────────────────

def test_ge_true(utc_arrow):
    earlier = Arrow(2023, 1, 1)
    assert utc_arrow >= earlier


def test_ge_equal(utc_arrow):
    same = Arrow(2023, 6, 15, 12, 30, 45, 123456)
    assert utc_arrow >= same


def test_ge_non_datetime_type(utc_arrow):
    result = utc_arrow.__ge__("invalid")
    assert result is NotImplemented


# ── Arrow.__lt__ ─────────────────────────────────────────────────────────────

def test_lt_true(utc_arrow):
    later = Arrow(2023, 12, 31)
    assert utc_arrow < later


def test_lt_false(utc_arrow):
    earlier = Arrow(2023, 1, 1)
    assert not (utc_arrow < earlier)


def test_lt_non_datetime_type(utc_arrow):
    result = utc_arrow.__lt__("invalid")
    assert result is NotImplemented


# ── Arrow.__le__ ─────────────────────────────────────────────────────────────

def test_le_true(utc_arrow):
    later = Arrow(2023, 12, 31)
    assert utc_arrow <= later


def test_le_equal(utc_arrow):
    same = Arrow(2023, 6, 15, 12, 30, 45, 123456)
    assert utc_arrow <= same


def test_le_non_datetime_type(utc_arrow):
    result = utc_arrow.__le__("invalid")
    assert result is NotImplemented


# ── Arrow._get_tzinfo ────────────────────────────────────────────────────────

def test_get_tzinfo_none():
    tz = Arrow._get_tzinfo(None)
    assert tz == timezone.utc


def test_get_tzinfo_tzinfo_object():
    tz_input = dateutil_tz.gettz("US/Eastern")
    tz = Arrow._get_tzinfo(tz_input)
    assert tz == tz_input


def test_get_tzinfo_string():
    tz = Arrow._get_tzinfo("US/Eastern")
    assert tz is not None


def test_get_tzinfo_invalid_string():
    with pytest.raises(ValueError):
        Arrow._get_tzinfo("Not/ATimezone/Blah")


# ── Arrow._get_datetime ──────────────────────────────────────────────────────

def test_get_datetime_from_arrow(utc_arrow):
    dt = Arrow._get_datetime(utc_arrow)
    assert isinstance(dt, datetime.datetime)


def test_get_datetime_from_datetime():
    dt_input = datetime.datetime(2023, 6, 15, tzinfo=timezone.utc)
    dt = Arrow._get_datetime(dt_input)
    assert dt == dt_input


def test_get_datetime_from_timestamp():
    dt = Arrow._get_datetime(1686825045)
    assert isinstance(dt, datetime.datetime)


def test_get_datetime_invalid():
    with pytest.raises(ValueError):
        Arrow._get_datetime("not_a_datetime")


# ── Arrow._get_frames ────────────────────────────────────────────────────────

def test_get_frames_singular():
    frame, plural, steps = Arrow._get_frames("day")
    assert frame == "day"
    assert plural == "days"
    assert steps == 1


def test_get_frames_plural():
    frame, plural, steps = Arrow._get_frames("days")
    assert frame == "day"
    assert plural == "days"
    assert steps == 1


def test_get_frames_week():
    frame, plural, steps = Arrow._get_frames("week")
    assert frame == "week"
    assert plural == "weeks"


def test_get_frames_quarter():
    frame, plural, steps = Arrow._get_frames("quarter")
    assert frame == "quarter"
    assert plural == "months"
    assert steps == 3


def test_get_frames_invalid():
    with pytest.raises(ValueError):
        Arrow._get_frames("decade")  # type: ignore


# ── Arrow._get_iteration_params ──────────────────────────────────────────────

def test_get_iteration_params_with_end():
    end = Arrow(2023, 12, 31)
    result_end, limit = Arrow._get_iteration_params(end, None)
    assert result_end == end
    import sys
    assert limit == sys.maxsize


def test_get_iteration_params_with_limit():
    end, limit = Arrow._get_iteration_params(None, 5)
    assert limit == 5
    assert end == Arrow.max


def test_get_iteration_params_both():
    end_input = Arrow(2023, 12, 31)
    result_end, limit = Arrow._get_iteration_params(end_input, 10)
    assert result_end == end_input
    assert limit == 10


def test_get_iteration_params_neither_raises():
    with pytest.raises(ValueError):
        Arrow._get_iteration_params(None, None)


# ── Arrow._is_last_day_of_month ──────────────────────────────────────────────

def test_is_last_day_of_month_true():
    a = Arrow(2023, 6, 30)
    assert Arrow._is_last_day_of_month(a) is True


def test_is_last_day_of_month_false():
    a = Arrow(2023, 6, 15)
    assert Arrow._is_last_day_of_month(a) is False


def test_is_last_day_of_month_february():
    a = Arrow(2023, 2, 28)
    assert Arrow._is_last_day_of_month(a) is True


def test_is_last_day_of_month_leap_year():
    a = Arrow(2024, 2, 29)
    assert Arrow._is_last_day_of_month(a) is True

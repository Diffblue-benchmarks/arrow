"""Tests for arrow.formatter.DateTimeFormatter."""

from datetime import datetime, timezone, timedelta

import pytest

from arrow.formatter import DateTimeFormatter


@pytest.fixture
def fmt():
    return DateTimeFormatter()


@pytest.fixture
def dt_utc():
    return datetime(2023, 6, 15, 14, 30, 45, 123456, tzinfo=timezone.utc)


@pytest.fixture
def dt_naive():
    return datetime(2023, 6, 15, 14, 30, 45, 123456)


def test_init_default_locale():
    f = DateTimeFormatter()
    assert f.locale is not None


def test_init_custom_locale():
    f = DateTimeFormatter("fr")
    assert f.locale is not None


def test_format_basic(fmt, dt_utc):
    result = fmt.format(dt_utc, "YYYY-MM-DD")
    assert result == "2023-06-15"


def test_format_full(fmt, dt_utc):
    result = fmt.format(dt_utc, "YYYY-MM-DD HH:mm:ss")
    assert result == "2023-06-15 14:30:45"


def test_format_token_literal(fmt, dt_utc):
    result = fmt.format(dt_utc, "[Hello] YYYY")
    assert result == "Hello 2023"


def test_format_token_YYYY(fmt, dt_utc):
    assert fmt._format_token(dt_utc, "YYYY") == "2023"


def test_format_token_YY(fmt, dt_utc):
    assert fmt._format_token(dt_utc, "YY") == "23"


def test_format_token_MMMM(fmt, dt_utc):
    result = fmt._format_token(dt_utc, "MMMM")
    assert result is not None
    assert len(result) > 0


def test_format_token_MMM(fmt, dt_utc):
    result = fmt._format_token(dt_utc, "MMM")
    assert result is not None
    assert len(result) > 0


def test_format_token_MM(fmt, dt_utc):
    assert fmt._format_token(dt_utc, "MM") == "06"


def test_format_token_M(fmt, dt_utc):
    assert fmt._format_token(dt_utc, "M") == "6"


def test_format_token_DDDD(fmt, dt_utc):
    result = fmt._format_token(dt_utc, "DDDD")
    assert result == f"{dt_utc.timetuple().tm_yday:03d}"


def test_format_token_DDD(fmt, dt_utc):
    result = fmt._format_token(dt_utc, "DDD")
    assert result == str(dt_utc.timetuple().tm_yday)


def test_format_token_DD(fmt, dt_utc):
    assert fmt._format_token(dt_utc, "DD") == "15"


def test_format_token_D(fmt, dt_utc):
    assert fmt._format_token(dt_utc, "D") == "15"


def test_format_token_Do(fmt, dt_utc):
    result = fmt._format_token(dt_utc, "Do")
    assert result is not None
    assert len(result) > 0


def test_format_token_dddd(fmt, dt_utc):
    result = fmt._format_token(dt_utc, "dddd")
    assert result is not None
    assert len(result) > 0


def test_format_token_ddd(fmt, dt_utc):
    result = fmt._format_token(dt_utc, "ddd")
    assert result is not None
    assert len(result) > 0


def test_format_token_d(fmt, dt_utc):
    result = fmt._format_token(dt_utc, "d")
    assert result == str(dt_utc.isoweekday())


def test_format_token_HH(fmt, dt_utc):
    assert fmt._format_token(dt_utc, "HH") == "14"


def test_format_token_H(fmt, dt_utc):
    assert fmt._format_token(dt_utc, "H") == "14"


def test_format_token_hh(fmt, dt_utc):
    result = fmt._format_token(dt_utc, "hh")
    assert result == "02"


def test_format_token_h(fmt, dt_utc):
    result = fmt._format_token(dt_utc, "h")
    assert result == "2"


def test_format_token_mm(fmt, dt_utc):
    assert fmt._format_token(dt_utc, "mm") == "30"


def test_format_token_m(fmt, dt_utc):
    assert fmt._format_token(dt_utc, "m") == "30"


def test_format_token_ss(fmt, dt_utc):
    assert fmt._format_token(dt_utc, "ss") == "45"


def test_format_token_s(fmt, dt_utc):
    assert fmt._format_token(dt_utc, "s") == "45"


def test_format_token_SSSSSS(fmt, dt_utc):
    assert fmt._format_token(dt_utc, "SSSSSS") == "123456"


def test_format_token_SSSSS(fmt, dt_utc):
    assert fmt._format_token(dt_utc, "SSSSS") == "12345"


def test_format_token_SSSS(fmt, dt_utc):
    assert fmt._format_token(dt_utc, "SSSS") == "1234"


def test_format_token_SSS(fmt, dt_utc):
    assert fmt._format_token(dt_utc, "SSS") == "123"


def test_format_token_SS(fmt, dt_utc):
    assert fmt._format_token(dt_utc, "SS") == "12"


def test_format_token_S(fmt, dt_utc):
    assert fmt._format_token(dt_utc, "S") == "1"


def test_format_token_X(fmt, dt_utc):
    result = fmt._format_token(dt_utc, "X")
    assert result == str(dt_utc.timestamp())


def test_format_token_x(fmt, dt_utc):
    result = fmt._format_token(dt_utc, "x")
    assert result == f"{dt_utc.timestamp() * 1_000_000:.0f}"


def test_format_token_ZZZ(fmt, dt_utc):
    result = fmt._format_token(dt_utc, "ZZZ")
    assert result == "UTC"


def test_format_token_ZZ(fmt, dt_utc):
    result = fmt._format_token(dt_utc, "ZZ")
    assert result == "+00:00"


def test_format_token_Z(fmt, dt_utc):
    result = fmt._format_token(dt_utc, "Z")
    assert result == "+0000"


def test_format_token_ZZ_positive_offset():
    tz = timezone(timedelta(hours=5, minutes=30))
    dt = datetime(2023, 6, 15, 14, 30, 45, tzinfo=tz)
    fmt = DateTimeFormatter()
    result = fmt._format_token(dt, "ZZ")
    assert result == "+05:30"


def test_format_token_Z_negative_offset():
    tz = timezone(timedelta(hours=-7))
    dt = datetime(2023, 6, 15, 14, 30, 45, tzinfo=tz)
    fmt = DateTimeFormatter()
    result = fmt._format_token(dt, "Z")
    assert result == "-0700"


def test_format_token_ZZ_naive_datetime(fmt, dt_naive):
    result = fmt._format_token(dt_naive, "ZZ")
    assert result == "+00:00"


def test_format_token_a(fmt, dt_utc):
    result = fmt._format_token(dt_utc, "a")
    assert result is not None


def test_format_token_A(fmt, dt_utc):
    result = fmt._format_token(dt_utc, "A")
    assert result is not None


def test_format_token_W(fmt, dt_utc):
    result = fmt._format_token(dt_utc, "W")
    year, week, day = dt_utc.isocalendar()
    assert result == f"{year}-W{week:02d}-{day}"


def test_format_token_unknown_returns_none(fmt, dt_utc):
    result = fmt._format_token(dt_utc, None)
    assert result is None

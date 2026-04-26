"""Tests targeting uncovered lines in Arrow.humanize."""
import pytest
import arrow


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _arrow_back(seconds=0, minutes=0, hours=0, days=0, months=0, years=0):
    """Return an Arrow that is shifted *into the past* by the given amounts."""
    return arrow.utcnow().shift(
        seconds=-seconds,
        minutes=-minutes,
        hours=-hours,
        days=-days,
        months=-months,
        years=-years,
    )


def _arrow_forward(seconds=0, minutes=0, hours=0, days=0, months=0, years=0):
    """Return an Arrow that is shifted *into the future* by the given amounts."""
    return arrow.utcnow().shift(
        seconds=seconds,
        minutes=minutes,
        hours=hours,
        days=days,
        months=months,
        years=years,
    )


# ---------------------------------------------------------------------------
# "auto" granularity — seconds bucket (10 <= diff < 60)  [lines 1196-1197]
# ---------------------------------------------------------------------------

def test_humanize_auto_seconds_past():
    result = _arrow_back(seconds=30).humanize()
    assert result == "30 seconds ago"


def test_humanize_auto_seconds_future():
    result = _arrow_forward(seconds=30).humanize()
    assert result == "in 30 seconds"


# ---------------------------------------------------------------------------
# "auto" granularity — singular minute (60 <= diff < 120)  [line 1202]
# ---------------------------------------------------------------------------

def test_humanize_auto_minute_past():
    result = _arrow_back(seconds=90).humanize()
    assert result == "a minute ago"


def test_humanize_auto_minute_future():
    result = _arrow_forward(seconds=90).humanize()
    assert result == "in a minute"


# ---------------------------------------------------------------------------
# "auto" granularity — multiple minutes (120 <= diff < 3600)  [lines 1205-1206]
# ---------------------------------------------------------------------------

def test_humanize_auto_minutes_past():
    result = _arrow_back(minutes=5).humanize()
    assert result == "5 minutes ago"


def test_humanize_auto_minutes_future():
    result = _arrow_forward(minutes=5).humanize()
    assert result == "in 5 minutes"


# ---------------------------------------------------------------------------
# "auto" granularity — singular hour (3600 <= diff < 7200)  [line 1211]
# ---------------------------------------------------------------------------

def test_humanize_auto_hour_past():
    result = _arrow_back(hours=1).humanize()
    assert result == "an hour ago"


def test_humanize_auto_hour_future():
    result = _arrow_forward(hours=1).humanize()
    assert result == "in an hour"


# ---------------------------------------------------------------------------
# "auto" granularity — multiple hours (7200 <= diff < 86400)  [line 1215]
# (also exercises lines 1217-1232 calendar_diff computation)
# ---------------------------------------------------------------------------

def test_humanize_auto_hours_past():
    result = _arrow_back(hours=5).humanize()
    assert result == "5 hours ago"


def test_humanize_auto_hours_future():
    result = _arrow_forward(hours=5).humanize()
    assert result == "in 5 hours"


# ---------------------------------------------------------------------------
# "auto" granularity — singular day (86400 <= diff < 172800)  [lines 1234-1235]
# ---------------------------------------------------------------------------

def test_humanize_auto_day_past():
    result = _arrow_back(hours=36).humanize()
    assert result == "a day ago"


def test_humanize_auto_day_future():
    result = _arrow_forward(hours=36).humanize()
    assert result == "in a day"


# ---------------------------------------------------------------------------
# "auto" granularity — multiple days (172800 <= diff < 604800)  [lines 1237-1239]
# ---------------------------------------------------------------------------

def test_humanize_auto_days_past():
    result = _arrow_back(days=4).humanize()
    assert result == "4 days ago"


def test_humanize_auto_days_future():
    result = _arrow_forward(days=4).humanize()
    assert result == "in 4 days"


# ---------------------------------------------------------------------------
# "auto" granularity — singular week (~7-14 days, calendar_months<1)  [lines 1241-1242]
# ---------------------------------------------------------------------------

def test_humanize_auto_week_past():
    result = _arrow_back(days=9).humanize()
    assert result == "a week ago"


def test_humanize_auto_week_future():
    result = _arrow_forward(days=9).humanize()
    assert result == "in a week"


# ---------------------------------------------------------------------------
# "auto" granularity — multiple weeks (14-29 days, calendar_months<1)  [lines 1244-1246]
# ---------------------------------------------------------------------------

def test_humanize_auto_weeks_past():
    result = _arrow_back(days=21).humanize()
    assert result == "3 weeks ago"


def test_humanize_auto_weeks_future():
    result = _arrow_forward(days=21).humanize()
    assert result == "in 3 weeks"


# ---------------------------------------------------------------------------
# "auto" granularity — singular month (calendar_months==1)  [lines 1248-1250]
# ---------------------------------------------------------------------------

def test_humanize_auto_month_past():
    result = _arrow_back(months=1).humanize()
    assert result == "a month ago"


def test_humanize_auto_month_future():
    # Use a fixed reference to ensure calendar_months == 1 in the future direction
    base = arrow.Arrow(2024, 1, 15, tzinfo="utc")
    other = arrow.Arrow(2024, 2, 15, tzinfo="utc")
    result = other.humanize(base)
    assert result == "in a month"


# ---------------------------------------------------------------------------
# "auto" granularity — multiple months (calendar_months>1)  [lines 1254-1255]
# ---------------------------------------------------------------------------

def test_humanize_auto_months_past():
    result = _arrow_back(months=4).humanize()
    assert result == "4 months ago"


def test_humanize_auto_months_future():
    result = _arrow_forward(months=4).humanize()
    assert result == "in 4 months"


# ---------------------------------------------------------------------------
# "auto" granularity — calendar_months capped at 12 when > 12  [line 1232]
# Also exercises rounding-up path (lines 1229-1230) via multiple month/day combo
# ---------------------------------------------------------------------------

def test_humanize_auto_calendar_months_rounded_up():
    # 1 month + 20 days → calendar_months rounds up to 2
    result = _arrow_back(months=1, days=20).humanize()
    assert result == "2 months ago"


def test_humanize_auto_months_capped_at_12():
    # 12 months + 20 days → would be 13 but capped to 12 → a year
    result = _arrow_back(months=12, days=20).humanize()
    # calendar_months capped to 12, then diff < SECS_PER_YEAR * 2 → "a year ago"
    assert result == "a year ago"


# ---------------------------------------------------------------------------
# "auto" granularity — singular year  [lines 1259-1260]
# ---------------------------------------------------------------------------

def test_humanize_auto_year_past():
    result = _arrow_back(years=1).humanize()
    assert result == "a year ago"


def test_humanize_auto_year_future():
    result = _arrow_forward(years=1).humanize()
    assert result == "in a year"


# ---------------------------------------------------------------------------
# "auto" granularity — multiple years  [lines 1263-1264]
# ---------------------------------------------------------------------------

def test_humanize_auto_years_past():
    result = _arrow_back(years=3).humanize()
    assert result == "3 years ago"


def test_humanize_auto_years_future():
    result = _arrow_forward(years=3).humanize()
    assert result == "in 3 years"


# ---------------------------------------------------------------------------
# String granularity — "second" with abs(delta) < 2  [line 1272]
# ---------------------------------------------------------------------------

def test_humanize_granularity_second_now():
    result = _arrow_back(seconds=1).humanize(granularity="second")
    assert result == "just now"


# ---------------------------------------------------------------------------
# List granularity — singular timeframe in gather_timeframes  [line 1315]
# ---------------------------------------------------------------------------

def test_humanize_granularity_list_singular_hour():
    # 1 hour back → should produce singular "hour" label
    result = _arrow_back(hours=1).humanize(granularity=["hour"])
    assert "hour" in result


def test_humanize_granularity_list_singular_day():
    # ~1 day → singular "day"
    result = _arrow_back(days=1).humanize(granularity=["day"])
    assert "day" in result


# ---------------------------------------------------------------------------
# List granularity — invalid entry → ValueError  [line 1333]
# ---------------------------------------------------------------------------

def test_humanize_granularity_list_invalid_raises():
    with pytest.raises(ValueError, match="Invalid level of granularity"):
        _arrow_back(hours=1).humanize(granularity=["hour", "invalid_unit"])


# ---------------------------------------------------------------------------
# KeyError → ValueError for unsupported locale granularity  [line 1341]
# ---------------------------------------------------------------------------

def test_humanize_unsupported_locale_granularity_raises():
    # Trigger a KeyError→ValueError by using a locale that lacks certain translation keys.
    # The "ko" locale doesn't translate "quarter" granularity, so humanize raises ValueError.
    with pytest.raises(ValueError):
        _arrow_back(days=90).humanize(locale="ko", granularity="quarter")


# ---------------------------------------------------------------------------
# only_distance=True (exercises describe calls without "in"/"ago")
# ---------------------------------------------------------------------------

def test_humanize_only_distance_seconds():
    result = _arrow_back(seconds=30).humanize(only_distance=True)
    assert result == "30 seconds"


def test_humanize_only_distance_minutes():
    result = _arrow_back(minutes=5).humanize(only_distance=True)
    assert result == "5 minutes"


def test_humanize_only_distance_years():
    result = _arrow_back(years=2).humanize(only_distance=True)
    assert result == "2 years"


# ---------------------------------------------------------------------------
# Granularity as a single-element list (converted to string)
# ---------------------------------------------------------------------------

def test_humanize_single_element_granularity_list():
    result = _arrow_back(hours=2).humanize(granularity=["hour"])
    assert "hour" in result

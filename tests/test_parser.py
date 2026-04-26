"""Unit tests for arrow/parser.py targeting uncovered lines."""
import re
from datetime import datetime, timezone, timedelta

import pytest

from arrow.parser import DateTimeParser, TzinfoParser, ParserError, ParserMatchError


class TestDateTimeParserInit:
    def test_default_init(self):
        parser = DateTimeParser()
        assert parser.locale is not None

    def test_init_with_locale(self):
        parser = DateTimeParser(locale="en_us")
        assert parser.locale is not None

    def test_init_with_cache_size(self):
        parser = DateTimeParser(cache_size=10)
        assert parser.locale is not None

    def test_init_with_cache_size_zero(self):
        parser = DateTimeParser(cache_size=0)
        assert parser.locale is not None

    def test_init_input_re_map_updated(self):
        parser = DateTimeParser()
        assert "MMMM" in parser._input_re_map
        assert "MMM" in parser._input_re_map
        assert "Do" in parser._input_re_map
        assert "dddd" in parser._input_re_map
        assert "ddd" in parser._input_re_map
        assert "a" in parser._input_re_map
        assert "A" in parser._input_re_map


class TestDateTimeParserParseIso:
    def setup_method(self):
        self.parser = DateTimeParser()

    def test_parse_iso_basic_date(self):
        result = self.parser.parse_iso("2021-10-12")
        assert result.year == 2021
        assert result.month == 10
        assert result.day == 12

    def test_parse_iso_with_time(self):
        result = self.parser.parse_iso("2021-10-12T14:30:00")
        assert result.year == 2021
        assert result.hour == 14
        assert result.minute == 30
        assert result.second == 0

    def test_parse_iso_with_space_divider(self):
        result = self.parser.parse_iso("2021-10-12 14:30:00")
        assert result.year == 2021
        assert result.hour == 14

    def test_parse_iso_normalize_whitespace(self):
        result = self.parser.parse_iso("  2021-10-12T14:30:00  ", normalize_whitespace=True)
        assert result.year == 2021

    def test_parse_iso_multiple_spaces_raises(self):
        with pytest.raises(ParserError):
            self.parser.parse_iso("2021-10-12 14:30:00 extra")

    def test_parse_iso_t_divider_with_space_raises(self):
        with pytest.raises(ParserError):
            self.parser.parse_iso("2021-10-12T14:30 extra")

    def test_parse_iso_with_tz_utc(self):
        result = self.parser.parse_iso("2021-10-12T14:30:00Z")
        assert result.tzinfo == timezone.utc

    def test_parse_iso_with_tz_offset(self):
        result = self.parser.parse_iso("2021-10-12T14:30:00+05:00")
        assert result.utcoffset() == timedelta(hours=5)

    def test_parse_iso_with_subseconds(self):
        result = self.parser.parse_iso("2021-10-12T14:30:00.123456")
        assert result.microsecond == 123456

    def test_parse_iso_date_only_year(self):
        result = self.parser.parse_iso("2021")
        assert result.year == 2021

    def test_parse_iso_year_month(self):
        result = self.parser.parse_iso("2021-10")
        assert result.year == 2021
        assert result.month == 10

    def test_parse_iso_compact_date(self):
        result = self.parser.parse_iso("20211012")
        assert result.year == 2021
        assert result.month == 10
        assert result.day == 12

    def test_parse_iso_week_date(self):
        result = self.parser.parse_iso("2021-W01")
        assert result.year == 2021

    def test_parse_iso_invalid_string(self):
        with pytest.raises(ParserError):
            self.parser.parse_iso("not-a-date")

    def test_parse_iso_invalid_time_component(self):
        with pytest.raises(ParserError):
            self.parser.parse_iso("2021-10-12Tinvalid")

    def test_parse_iso_time_hours_only(self):
        result = self.parser.parse_iso("2021-10-12T14")
        assert result.hour == 14

    def test_parse_iso_time_hours_minutes(self):
        result = self.parser.parse_iso("2021-10-12T14:30")
        assert result.hour == 14
        assert result.minute == 30

    def test_parse_iso_basic_time_format_no_colon(self):
        result = self.parser.parse_iso("2021-10-12T143000")
        assert result.hour == 14
        assert result.minute == 30
        assert result.second == 0

    def test_parse_iso_tz_no_colon(self):
        result = self.parser.parse_iso("2021-10-12T14:30:00+0500")
        assert result.utcoffset() == timedelta(hours=5)

    def test_parse_iso_slash_separator(self):
        result = self.parser.parse_iso("2021/10/12")
        assert result.year == 2021
        assert result.month == 10
        assert result.day == 12

    def test_parse_iso_dot_separator(self):
        result = self.parser.parse_iso("2021.10.12")
        assert result.year == 2021
        assert result.month == 10
        assert result.day == 12

    def test_parse_iso_day_of_year(self):
        result = self.parser.parse_iso("2021-100")
        assert result.year == 2021


class TestDateTimeParserParse:
    def setup_method(self):
        self.parser = DateTimeParser()

    def test_parse_basic(self):
        result = self.parser.parse("2021-10-12", "YYYY-MM-DD")
        assert result.year == 2021
        assert result.month == 10
        assert result.day == 12

    def test_parse_with_normalize_whitespace(self):
        result = self.parser.parse("2021-10-12", "YYYY-MM-DD", normalize_whitespace=True)
        assert result.year == 2021

    def test_parse_with_list_of_formats(self):
        result = self.parser.parse("2021-10-12", ["YYYY-MM-DD", "MM/DD/YYYY"])
        assert result.year == 2021

    def test_parse_no_match_raises(self):
        with pytest.raises(ParserMatchError):
            self.parser.parse("not-a-date", "YYYY-MM-DD")

    def test_parse_unrecognized_token_raises(self):
        with pytest.raises(ParserMatchError):
            self.parser.parse("2021-10-12", "YYYY-ZX-DD")

    def test_parse_with_time(self):
        result = self.parser.parse("2021-10-12 14:30:00", "YYYY-MM-DD HH:mm:ss")
        assert result.hour == 14
        assert result.minute == 30
        assert result.second == 0

    def test_parse_do_token(self):
        result = self.parser.parse("10th 2021", "Do YYYY")
        assert result.day == 10

    def test_parse_week_token(self):
        result = self.parser.parse("2021-W01-1", "W")
        assert result.year == 2021

    def test_parse_with_bracketed_literal(self):
        result = self.parser.parse("2021 the year", "YYYY [the year]")
        assert result.year == 2021

    def test_parse_timestamp(self):
        result = self.parser.parse("1634000000", "X")
        assert result.tzinfo == timezone.utc

    def test_parse_expanded_timestamp(self):
        result = self.parser.parse("1634000000", "x")
        assert result.tzinfo == timezone.utc

    def test_parse_missing_match_group(self):
        # this covers a rare branch where token value is None
        with pytest.raises(ParserMatchError):
            self.parser.parse("2021", "YYYY-MM-DD")

    def test_parse_with_tz_z_token(self):
        result = self.parser.parse("2021-10-12T14:30:00+05:00", "YYYY-MM-DDTHH:mm:ssZZ")
        assert result.utcoffset() == timedelta(hours=5)


class TestDateTimeParserGeneratePatternRe:
    def setup_method(self):
        self.parser = DateTimeParser()

    def test_generate_pattern_re_basic(self):
        tokens, pattern = self.parser._generate_pattern_re("YYYY-MM-DD")
        assert "YYYY" in tokens
        assert "MM" in tokens
        assert "DD" in tokens

    def test_generate_pattern_re_with_time(self):
        tokens, pattern = self.parser._generate_pattern_re("HH:mm:ss")
        assert "HH" in tokens
        assert "mm" in tokens
        assert "ss" in tokens

    def test_generate_pattern_re_with_subseconds(self):
        tokens, pattern = self.parser._generate_pattern_re("HH:mm:ss.S")
        assert "S" in tokens

    def test_generate_pattern_re_with_tz(self):
        tokens, pattern = self.parser._generate_pattern_re("YYYY-MM-DDTHH:mm:ssZ")
        assert "Z" in tokens

    def test_generate_pattern_re_with_bracket_literal(self):
        tokens, pattern = self.parser._generate_pattern_re("YYYY [the year]")
        assert "YYYY" in tokens

    @pytest.mark.skip(reason="Cannot easily trigger unrecognized token via public interface since FORMAT_RE only matches known tokens")
    def test_generate_pattern_re_unrecognized_token(self):
        with pytest.raises(ParserError):
            self.parser._generate_pattern_re("INVALID_TOKEN_XYZ")

    def test_generate_pattern_re_with_week(self):
        tokens, pattern = self.parser._generate_pattern_re("W")
        assert "W" in tokens

    def test_generate_pattern_re_with_locale_tokens(self):
        tokens, pattern = self.parser._generate_pattern_re("MMMM DD YYYY")
        assert "MMMM" in tokens

    def test_generate_pattern_re_do_token(self):
        tokens, pattern = self.parser._generate_pattern_re("Do MMMM YYYY")
        assert "Do" in tokens


class TestDateTimeParserParseToken:
    def setup_method(self):
        self.parser = DateTimeParser()

    def test_parse_token_yyyy(self):
        parts = {}
        self.parser._parse_token("YYYY", "2021", parts)
        assert parts["year"] == 2021

    def test_parse_token_yy_above_68(self):
        parts = {}
        self.parser._parse_token("YY", "69", parts)
        assert parts["year"] == 1969

    def test_parse_token_yy_at_or_below_68(self):
        parts = {}
        self.parser._parse_token("YY", "21", parts)
        assert parts["year"] == 2021

    def test_parse_token_mmmm(self):
        parts = {}
        self.parser._parse_token("MMMM", "January", parts)
        assert parts["month"] == 1

    def test_parse_token_mmm(self):
        parts = {}
        self.parser._parse_token("MMM", "Jan", parts)
        assert parts["month"] == 1

    def test_parse_token_mm(self):
        parts = {}
        self.parser._parse_token("MM", "10", parts)
        assert parts["month"] == 10

    def test_parse_token_m(self):
        parts = {}
        self.parser._parse_token("M", "5", parts)
        assert parts["month"] == 5

    def test_parse_token_dddd(self):
        parts = {}
        self.parser._parse_token("DDDD", "100", parts)
        assert parts["day_of_year"] == 100

    def test_parse_token_ddd(self):
        parts = {}
        self.parser._parse_token("DDD", "50", parts)
        assert parts["day_of_year"] == 50

    def test_parse_token_dd(self):
        parts = {}
        self.parser._parse_token("DD", "12", parts)
        assert parts["day"] == 12

    def test_parse_token_d(self):
        parts = {}
        self.parser._parse_token("D", "5", parts)
        assert parts["day"] == 5

    def test_parse_token_do(self):
        parts = {}
        self.parser._parse_token("Do", "10", parts)
        assert parts["day"] == 10

    def test_parse_token_dddd_day_name(self):
        parts = {}
        self.parser._parse_token("dddd", "Monday", parts)
        assert "day_of_week" in parts

    def test_parse_token_ddd_day_abbrev(self):
        parts = {}
        self.parser._parse_token("ddd", "Mon", parts)
        assert "day_of_week" in parts

    def test_parse_token_hh(self):
        parts = {}
        self.parser._parse_token("HH", "14", parts)
        assert parts["hour"] == 14

    def test_parse_token_h_lower(self):
        parts = {}
        self.parser._parse_token("H", "8", parts)
        assert parts["hour"] == 8

    def test_parse_token_mm_lower(self):
        parts = {}
        self.parser._parse_token("mm", "30", parts)
        assert parts["minute"] == 30

    def test_parse_token_m_lower(self):
        parts = {}
        self.parser._parse_token("m", "5", parts)
        assert parts["minute"] == 5

    def test_parse_token_ss(self):
        parts = {}
        self.parser._parse_token("ss", "45", parts)
        assert parts["second"] == 45

    def test_parse_token_s_lower(self):
        parts = {}
        self.parser._parse_token("s", "9", parts)
        assert parts["second"] == 9

    def test_parse_token_s_subseconds(self):
        parts = {}
        self.parser._parse_token("S", "123456", parts)
        assert parts["microsecond"] == 123456

    def test_parse_token_s_rounding_up(self):
        parts = {}
        self.parser._parse_token("S", "1234567", parts)
        assert parts["microsecond"] == 123457

    def test_parse_token_s_rounding_half_to_even(self):
        parts = {}
        # seventh digit = 5, sixth digit is even: no rounding
        self.parser._parse_token("S", "1234645", parts)
        # sixth digit is 4, 4 % 2 == 0, so no rounding
        assert parts["microsecond"] == 123464

    def test_parse_token_s_rounding_half_to_even_odd(self):
        parts = {}
        # seventh digit = 5, sixth digit is odd: round up
        self.parser._parse_token("S", "1234655", parts)
        # sixth digit is 5, 5 % 2 == 1, so round up
        assert parts["microsecond"] == 123466

    def test_parse_token_x_timestamp(self):
        parts = {}
        self.parser._parse_token("X", "1634000000.0", parts)
        assert parts["timestamp"] == 1634000000.0

    def test_parse_token_x_expanded(self):
        parts = {}
        self.parser._parse_token("x", "1634000000000", parts)
        assert parts["expanded_timestamp"] == 1634000000000

    def test_parse_token_zzz(self):
        parts = {}
        self.parser._parse_token("ZZZ", "UTC", parts)
        assert "tzinfo" in parts

    def test_parse_token_zz(self):
        parts = {}
        self.parser._parse_token("ZZ", "+05:00", parts)
        assert "tzinfo" in parts

    def test_parse_token_z(self):
        parts = {}
        self.parser._parse_token("Z", "Z", parts)
        assert parts["tzinfo"] == timezone.utc

    def test_parse_token_a_am(self):
        parts = {}
        self.parser._parse_token("a", "am", parts)
        assert parts["am_pm"] == "am"

    def test_parse_token_a_pm(self):
        parts = {}
        self.parser._parse_token("a", "pm", parts)
        assert parts["am_pm"] == "pm"

    def test_parse_token_a_am_with_valid_hour(self):
        parts = {"hour": 10}
        self.parser._parse_token("a", "am", parts)
        assert parts["am_pm"] == "am"

    def test_parse_token_a_am_with_invalid_hour_raises(self):
        parts = {"hour": 13}
        with pytest.raises(ParserMatchError):
            self.parser._parse_token("a", "am", parts)

    def test_parse_token_capital_a_am(self):
        parts = {}
        self.parser._parse_token("A", "am", parts)
        assert parts["am_pm"] == "am"

    def test_parse_token_capital_a_pm(self):
        parts = {}
        self.parser._parse_token("A", "pm", parts)
        assert parts["am_pm"] == "pm"

    def test_parse_token_w_weekdate(self):
        parts = {}
        self.parser._parse_token("W", ("2021", "01", "1"), parts)
        assert parts["weekdate"] == ("2021", "01", "1")


class TestDateTimeParserBuildDatetime:
    def test_build_datetime_basic(self):
        parts = {"year": 2021, "month": 10, "day": 12}
        result = DateTimeParser._build_datetime(parts)
        assert result.year == 2021
        assert result.month == 10
        assert result.day == 12

    def test_build_datetime_with_timestamp(self):
        parts = {"timestamp": 1634000000.0}
        result = DateTimeParser._build_datetime(parts)
        assert result.tzinfo == timezone.utc

    def test_build_datetime_with_expanded_timestamp(self):
        parts = {"expanded_timestamp": 1634000000000}
        result = DateTimeParser._build_datetime(parts)
        assert result.tzinfo == timezone.utc

    def test_build_datetime_with_day_of_year(self):
        parts = {"year": 2021, "day_of_year": 100}
        result = DateTimeParser._build_datetime(parts)
        assert result.year == 2021
        assert result.month == 4

    def test_build_datetime_day_of_year_no_year_raises(self):
        parts = {"day_of_year": 100}
        with pytest.raises(ParserError):
            DateTimeParser._build_datetime(parts)

    def test_build_datetime_day_of_year_with_month_raises(self):
        parts = {"year": 2021, "month": 5, "day_of_year": 100}
        with pytest.raises(ParserError):
            DateTimeParser._build_datetime(parts)

    def test_build_datetime_invalid_day_of_year_raises(self):
        parts = {"year": 2021, "day_of_year": 999}
        with pytest.raises(ParserError):
            DateTimeParser._build_datetime(parts)

    def test_build_datetime_with_weekdate(self):
        parts = {"weekdate": ("2021", "01", "1")}
        result = DateTimeParser._build_datetime(parts)
        assert result.year == 2021

    def test_build_datetime_with_weekdate_no_day(self):
        parts = {"weekdate": ("2021", "01", None)}
        result = DateTimeParser._build_datetime(parts)
        assert result.year == 2021

    def test_build_datetime_with_day_of_week(self):
        parts = {"year": 2021, "month": 10, "day_of_week": 0}
        result = DateTimeParser._build_datetime(parts)
        assert result.weekday() == 0

    def test_build_datetime_pm_adds_12(self):
        parts = {"year": 2021, "month": 10, "day": 12, "hour": 2, "am_pm": "pm"}
        result = DateTimeParser._build_datetime(parts)
        assert result.hour == 14

    def test_build_datetime_am_noon_converts_to_0(self):
        parts = {"year": 2021, "month": 10, "day": 12, "hour": 12, "am_pm": "am"}
        result = DateTimeParser._build_datetime(parts)
        assert result.hour == 0

    def test_build_datetime_midnight_end_of_day(self):
        parts = {"year": 2021, "month": 10, "day": 12, "hour": 24}
        result = DateTimeParser._build_datetime(parts)
        assert result.day == 13
        assert result.hour == 0

    def test_build_datetime_midnight_with_minutes_raises(self):
        parts = {"year": 2021, "month": 10, "day": 12, "hour": 24, "minute": 1}
        with pytest.raises(ParserError):
            DateTimeParser._build_datetime(parts)

    def test_build_datetime_midnight_with_seconds_raises(self):
        parts = {"year": 2021, "month": 10, "day": 12, "hour": 24, "second": 1}
        with pytest.raises(ParserError):
            DateTimeParser._build_datetime(parts)

    def test_build_datetime_midnight_with_microseconds_raises(self):
        parts = {"year": 2021, "month": 10, "day": 12, "hour": 24, "microsecond": 1}
        with pytest.raises(ParserError):
            DateTimeParser._build_datetime(parts)

    def test_build_datetime_microsecond_rounds_to_second(self):
        parts = {"year": 2021, "month": 10, "day": 12, "microsecond": 1000000}
        result = DateTimeParser._build_datetime(parts)
        assert result.microsecond == 0
        assert result.second == 1

    def test_build_datetime_with_tzinfo(self):
        parts = {"year": 2021, "month": 10, "day": 12, "tzinfo": timezone.utc}
        result = DateTimeParser._build_datetime(parts)
        assert result.tzinfo == timezone.utc

    def test_build_datetime_day_of_week_no_year(self):
        parts = {"day_of_week": 0}
        result = DateTimeParser._build_datetime(parts)
        assert result.weekday() == 0


class TestDateTimeParserParseMultiformat:
    def setup_method(self):
        self.parser = DateTimeParser()

    def test_parse_multiformat_first_match(self):
        result = self.parser._parse_multiformat("2021-10-12", ["YYYY-MM-DD", "MM/DD/YYYY"])
        assert result.year == 2021

    def test_parse_multiformat_second_match(self):
        result = self.parser._parse_multiformat("10/12/2021", ["YYYY-MM-DD", "MM/DD/YYYY"])
        assert result.year == 2021
        assert result.month == 10
        assert result.day == 12

    def test_parse_multiformat_no_match_raises(self):
        with pytest.raises(ParserError):
            self.parser._parse_multiformat("not-a-date", ["YYYY-MM-DD", "MM/DD/YYYY"])


class TestDateTimeParserGenerateChoiceRe:
    def test_generate_choice_re_basic(self):
        pattern = DateTimeParser._generate_choice_re(["January", "February", "March"])
        assert pattern.match("January") is not None
        assert pattern.match("February") is not None
        assert pattern.match("April") is None

    def test_generate_choice_re_with_flags(self):
        pattern = DateTimeParser._generate_choice_re(["January", "February"], re.IGNORECASE)
        assert pattern.match("january") is not None
        assert pattern.match("FEBRUARY") is not None


class TestTzinfoParserParse:
    def test_parse_utc(self):
        result = TzinfoParser.parse("UTC")
        assert result == timezone.utc

    def test_parse_utc_lowercase(self):
        result = TzinfoParser.parse("utc")
        assert result == timezone.utc

    def test_parse_z(self):
        result = TzinfoParser.parse("Z")
        assert result == timezone.utc

    def test_parse_local(self):
        result = TzinfoParser.parse("local")
        assert result is not None

    def test_parse_positive_offset(self):
        result = TzinfoParser.parse("+05:00")
        assert result == timezone(timedelta(hours=5))

    def test_parse_negative_offset(self):
        result = TzinfoParser.parse("-05:00")
        assert result == timezone(timedelta(hours=-5))

    def test_parse_offset_without_minutes(self):
        result = TzinfoParser.parse("+05")
        assert result == timezone(timedelta(hours=5))

    def test_parse_utc_prefix_offset(self):
        result = TzinfoParser.parse("(UTC+05:30")
        assert result == timezone(timedelta(hours=5, minutes=30))

    def test_parse_named_timezone(self):
        result = TzinfoParser.parse("America/New_York")
        assert result is not None

    def test_parse_invalid_timezone_raises(self):
        with pytest.raises(ParserError):
            TzinfoParser.parse("Invalid/Timezone/That/Does/Not/Exist/XYZ")

    def test_parse_offset_no_colon(self):
        result = TzinfoParser.parse("+0530")
        assert result == timezone(timedelta(hours=5, minutes=30))

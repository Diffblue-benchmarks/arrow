"""Unit tests for arrow/locales.py targeting uncovered lines."""

import pytest
from arrow import locales
from arrow.locales import (
    get_locale,
    get_locale_by_class_name,
    EnglishLocale,
    ItalianLocale,
    SpanishLocale,
    FrenchLocale,
    FrenchBaseLocale,
    FinnishLocale,
    KoreanLocale,
    BelarusianLocale,
    GermanLocale,
    GermanBaseLocale,
    NorwegianLocale,
    NewNorwegianLocale,
    TagalogLocale,
    ArabicLocale,
    IcelandicLocale,
    DanishLocale,
    CzechLocale,
    SlovakLocale,
    HebrewLocale,
    HungarianLocale,
    EsperantoLocale,
    ThaiLocale,
    LaotianLocale,
    BengaliLocale,
    EstonianLocale,
    CroatianLocale,
    MalteseLocale,
    OdiaLocale,
    SerbianLocale,
    LuxembourgishLocale,
    ZuluLocale,
    TamilLocale,
    SinhalaLocale,
    AmharicLocale,
)


# ── get_locale ────────────────────────────────────────────────────────────────

def test_get_locale_returns_locale_instance():
    locale = get_locale("en")
    assert isinstance(locale, EnglishLocale)


def test_get_locale_normalizes_name():
    locale = get_locale("en_US")
    assert isinstance(locale, EnglishLocale)


def test_get_locale_case_insensitive():
    locale = get_locale("EN")
    assert isinstance(locale, EnglishLocale)


def test_get_locale_unsupported_raises_value_error():
    with pytest.raises(ValueError, match="Unsupported locale"):
        get_locale("xx-nonexistent")


# ── get_locale_by_class_name ──────────────────────────────────────────────────

def test_get_locale_by_class_name_returns_instance():
    locale = get_locale_by_class_name("EnglishLocale")
    assert isinstance(locale, EnglishLocale)


def test_get_locale_by_class_name_unsupported_raises_value_error():
    with pytest.raises(ValueError, match="Unsupported locale"):
        get_locale_by_class_name("NoSuchLocale")


# ── Locale.__init__ ───────────────────────────────────────────────────────────

def test_locale_init_sets_month_name_to_ordinal_none():
    locale = EnglishLocale()
    assert locale._month_name_to_ordinal is None


# ── Locale.describe ───────────────────────────────────────────────────────────

def test_locale_describe_past():
    locale = EnglishLocale()
    result = locale.describe("seconds", delta=-5)
    assert "ago" in result


def test_locale_describe_future():
    locale = EnglishLocale()
    result = locale.describe("seconds", delta=5)
    assert "in" in result


def test_locale_describe_only_distance():
    locale = EnglishLocale()
    result = locale.describe("seconds", delta=5, only_distance=True)
    assert "in" not in result
    assert "ago" not in result


# ── Locale.describe_multi ─────────────────────────────────────────────────────

def test_locale_describe_multi_past():
    locale = EnglishLocale()
    result = locale.describe_multi([("hours", -2), ("minutes", -30)])
    assert "ago" in result


def test_locale_describe_multi_future():
    locale = EnglishLocale()
    result = locale.describe_multi([("hours", 2), ("minutes", 30)])
    assert "in" in result


def test_locale_describe_multi_only_distance():
    locale = EnglishLocale()
    result = locale.describe_multi([("hours", 2), ("minutes", 30)], only_distance=True)
    assert "in 2 hours" not in result
    assert "ago" not in result


def test_locale_describe_multi_and_word():
    locale = EnglishLocale()
    result = locale.describe_multi([("hours", 2), ("minutes", 30)], only_distance=True)
    assert "and" in result


def test_locale_describe_multi_timeframe_value_zero():
    locale = EnglishLocale()
    result = locale.describe_multi([("hours", 0), ("minutes", -5)])
    assert "ago" in result


# ── Locale.day_name ───────────────────────────────────────────────────────────

def test_locale_day_name():
    locale = EnglishLocale()
    assert locale.day_name(1) == "Monday"


# ── Locale.day_abbreviation ───────────────────────────────────────────────────

def test_locale_day_abbreviation():
    locale = EnglishLocale()
    assert locale.day_abbreviation(1) == "Mon"


# ── Locale.month_name ─────────────────────────────────────────────────────────

def test_locale_month_name():
    locale = EnglishLocale()
    assert locale.month_name(1) == "January"


# ── Locale.month_abbreviation ─────────────────────────────────────────────────

def test_locale_month_abbreviation():
    locale = EnglishLocale()
    assert locale.month_abbreviation(1) == "Jan"


# ── Locale.month_number ───────────────────────────────────────────────────────

def test_locale_month_number_by_name():
    locale = EnglishLocale()
    assert locale.month_number("january") == 1


def test_locale_month_number_by_abbreviation():
    locale = EnglishLocale()
    assert locale.month_number("jan") == 1


def test_locale_month_number_cached():
    locale = EnglishLocale()
    locale.month_number("january")
    assert locale._month_name_to_ordinal is not None
    assert locale.month_number("january") == 1


def test_locale_month_number_unknown_returns_none():
    locale = EnglishLocale()
    assert locale.month_number("NotAMonth") is None


# ── Locale.year_full ─────────────────────────────────────────────────────────

def test_locale_year_full():
    locale = EnglishLocale()
    assert locale.year_full(2023) == "2023"


# ── Locale.year_abbreviation ──────────────────────────────────────────────────

def test_locale_year_abbreviation():
    locale = EnglishLocale()
    assert locale.year_abbreviation(2023) == "23"


# ── Locale.meridian ───────────────────────────────────────────────────────────

def test_locale_meridian_a_am():
    locale = EnglishLocale()
    assert locale.meridian(10, "a") == "am"


def test_locale_meridian_a_pm():
    locale = EnglishLocale()
    assert locale.meridian(14, "a") == "pm"


def test_locale_meridian_A_am():
    locale = EnglishLocale()
    assert locale.meridian(10, "A") == "AM"


def test_locale_meridian_A_pm():
    locale = EnglishLocale()
    assert locale.meridian(14, "A") == "PM"


def test_locale_meridian_unknown_token_returns_none():
    locale = EnglishLocale()
    assert locale.meridian(10, "X") is None


# ── Locale.ordinal_number ─────────────────────────────────────────────────────

def test_locale_ordinal_number():
    locale = EnglishLocale()
    assert locale.ordinal_number(1) == "1st"


# ── Locale._ordinal_number ────────────────────────────────────────────────────

def test_locale_base_ordinal_number():
    locale = EnglishLocale()
    # EnglishLocale overrides _ordinal_number; test base via a simple non-special locale
    assert locale._ordinal_number(5) == "5th"


# ── Locale._name_to_ordinal ───────────────────────────────────────────────────

def test_locale_name_to_ordinal():
    locale = EnglishLocale()
    result = locale._name_to_ordinal(["", "January", "February"])
    assert result == {"january": 1, "february": 2}


# ── Locale._format_timeframe ──────────────────────────────────────────────────

def test_locale_format_timeframe():
    locale = EnglishLocale()
    assert locale._format_timeframe("seconds", 5) == "5 seconds"


# ── Locale._format_relative ───────────────────────────────────────────────────

def test_locale_format_relative_now():
    locale = EnglishLocale()
    assert locale._format_relative("just now", "now", 0) == "just now"


def test_locale_format_relative_past():
    locale = EnglishLocale()
    result = locale._format_relative("5 seconds", "seconds", -5)
    assert "ago" in result


def test_locale_format_relative_future():
    locale = EnglishLocale()
    result = locale._format_relative("5 seconds", "seconds", 5)
    assert "in" in result


# ── EnglishLocale._ordinal_number ─────────────────────────────────────────────

def test_english_ordinal_1st():
    locale = EnglishLocale()
    assert locale._ordinal_number(1) == "1st"


def test_english_ordinal_2nd():
    locale = EnglishLocale()
    assert locale._ordinal_number(2) == "2nd"


def test_english_ordinal_3rd():
    locale = EnglishLocale()
    assert locale._ordinal_number(3) == "3rd"


def test_english_ordinal_4th():
    locale = EnglishLocale()
    assert locale._ordinal_number(4) == "4th"


def test_english_ordinal_11th():
    locale = EnglishLocale()
    assert locale._ordinal_number(11) == "11th"


def test_english_ordinal_12th():
    locale = EnglishLocale()
    assert locale._ordinal_number(12) == "12th"


def test_english_ordinal_13th():
    locale = EnglishLocale()
    assert locale._ordinal_number(13) == "13th"


def test_english_ordinal_21st():
    locale = EnglishLocale()
    assert locale._ordinal_number(21) == "21st"


def test_english_ordinal_22nd():
    locale = EnglishLocale()
    assert locale._ordinal_number(22) == "22nd"


def test_english_ordinal_23rd():
    locale = EnglishLocale()
    assert locale._ordinal_number(23) == "23rd"


# ── EnglishLocale.describe ────────────────────────────────────────────────────

def test_english_describe_now_only_distance():
    locale = EnglishLocale()
    result = locale.describe("now", only_distance=True)
    assert result == "instantly"


def test_english_describe_non_now_only_distance():
    locale = EnglishLocale()
    result = locale.describe("seconds", delta=5, only_distance=True)
    assert result == "5 seconds"


def test_english_describe_not_only_distance():
    locale = EnglishLocale()
    result = locale.describe("seconds", delta=5)
    assert "in" in result


# ── ItalianLocale._ordinal_number ─────────────────────────────────────────────

def test_italian_ordinal_number():
    locale = ItalianLocale()
    assert locale._ordinal_number(1) == "1º"


# ── SpanishLocale._ordinal_number ─────────────────────────────────────────────

def test_spanish_ordinal_number():
    locale = SpanishLocale()
    assert locale._ordinal_number(1) == "1º"


# ── FrenchBaseLocale._ordinal_number ──────────────────────────────────────────

def test_french_ordinal_number_1():
    locale = FrenchLocale()
    assert locale._ordinal_number(1) == "1er"


def test_french_ordinal_number_negative_1():
    locale = FrenchLocale()
    assert locale._ordinal_number(-1) == "-1er"


def test_french_ordinal_number_2():
    locale = FrenchLocale()
    assert locale._ordinal_number(2) == "2e"


# ── FinnishLocale._format_timeframe ───────────────────────────────────────────

def test_finnish_format_timeframe_past():
    locale = FinnishLocale()
    assert locale._format_timeframe("seconds", -5) == "5 sekuntia"


def test_finnish_format_timeframe_future():
    locale = FinnishLocale()
    assert locale._format_timeframe("seconds", 5) == "5 sekunnin"


def test_finnish_format_timeframe_string():
    locale = FinnishLocale()
    assert locale._format_timeframe("now", 0) == "juuri nyt"


# ── FinnishLocale._ordinal_number ─────────────────────────────────────────────

def test_finnish_ordinal_number():
    locale = FinnishLocale()
    assert locale._ordinal_number(5) == "5."


# ── KoreanLocale._ordinal_number ──────────────────────────────────────────────

def test_korean_ordinal_number_within_range():
    locale = KoreanLocale()
    assert locale._ordinal_number(1) == "첫번째"


def test_korean_ordinal_number_at_boundary():
    locale = KoreanLocale()
    assert locale._ordinal_number(10) == "열번째"


def test_korean_ordinal_number_beyond_range():
    locale = KoreanLocale()
    assert locale._ordinal_number(11) == "11번째"


# ── KoreanLocale._format_relative ─────────────────────────────────────────────

def test_korean_format_relative_special_day():
    locale = KoreanLocale()
    result = locale._format_relative("하루", "day", -1)
    assert result == "어제"


def test_korean_format_relative_special_year():
    locale = KoreanLocale()
    result = locale._format_relative("1년", "year", -1)
    assert result == "작년"


def test_korean_format_relative_non_special_day():
    locale = KoreanLocale()
    result = locale._format_relative("5일", "days", -5)
    assert "전" in result


def test_korean_format_relative_non_special_year():
    locale = KoreanLocale()
    result = locale._format_relative("5년", "years", -5)
    assert "전" in result


def test_korean_format_relative_non_day_or_year():
    locale = KoreanLocale()
    result = locale._format_relative("5초", "seconds", -5)
    assert "전" in result


# ── SlavicBaseLocale._format_timeframe ───────────────────────────────────────

def test_slavic_format_timeframe_singular():
    locale = BelarusianLocale()
    # delta % 10 == 1 and delta % 100 != 11 -> singular
    result = locale._format_timeframe("minutes", 1)
    assert "1" in result


def test_slavic_format_timeframe_dual():
    locale = BelarusianLocale()
    # 2 <= delta % 10 <= 4 and delta % 100 not in 10-19 -> dual
    result = locale._format_timeframe("minutes", 2)
    assert "2" in result


def test_slavic_format_timeframe_plural():
    locale = BelarusianLocale()
    # else -> plural
    result = locale._format_timeframe("minutes", 5)
    assert "5" in result


def test_slavic_format_timeframe_string():
    locale = BelarusianLocale()
    result = locale._format_timeframe("now", 0)
    assert result == "зараз"


# ── GermanBaseLocale._ordinal_number ──────────────────────────────────────────

def test_german_ordinal_number():
    locale = GermanLocale()
    assert locale._ordinal_number(5) == "5."


# ── GermanBaseLocale.describe ─────────────────────────────────────────────────

def test_german_describe_not_only_distance():
    locale = GermanLocale()
    result = locale.describe("seconds", delta=5)
    assert "in" in result


def test_german_describe_only_distance_singular():
    locale = GermanLocale()
    result = locale.describe("second", delta=1, only_distance=True)
    assert result == "eine Sekunde"


def test_german_describe_only_distance_plural():
    locale = GermanLocale()
    result = locale.describe("seconds", delta=5, only_distance=True)
    assert result == "5 Sekunden"


# ── NorwegianLocale._ordinal_number ───────────────────────────────────────────

def test_norwegian_ordinal_number():
    locale = NorwegianLocale()
    assert locale._ordinal_number(5) == "5."


# ── NewNorwegianLocale._ordinal_number ────────────────────────────────────────

def test_new_norwegian_ordinal_number():
    locale = NewNorwegianLocale()
    assert locale._ordinal_number(5) == "5."


# ── TagalogLocale._ordinal_number ─────────────────────────────────────────────

def test_tagalog_ordinal_number():
    locale = TagalogLocale()
    assert locale._ordinal_number(5) == "ika-5"


# ── ArabicLocale._format_timeframe ────────────────────────────────────────────

def test_arabic_format_timeframe_dual():
    locale = ArabicLocale()
    result = locale._format_timeframe("seconds", 2)
    assert result == "ثانيتين"


def test_arabic_format_timeframe_ten():
    locale = ArabicLocale()
    result = locale._format_timeframe("seconds", 5)
    assert "5" in result


def test_arabic_format_timeframe_higher():
    locale = ArabicLocale()
    result = locale._format_timeframe("seconds", 15)
    assert "15" in result


def test_arabic_format_timeframe_string():
    locale = ArabicLocale()
    result = locale._format_timeframe("second", 1)
    assert result == "ثانية"


# ── IcelandicLocale._format_timeframe ─────────────────────────────────────────

def test_icelandic_format_timeframe_past():
    locale = IcelandicLocale()
    result = locale._format_timeframe("seconds", -5)
    assert "5" in result


def test_icelandic_format_timeframe_future():
    locale = IcelandicLocale()
    result = locale._format_timeframe("minutes", 5)
    assert "5" in result


def test_icelandic_format_timeframe_string():
    locale = IcelandicLocale()
    result = locale._format_timeframe("now", 0)
    assert result == "rétt í þessu"


def test_icelandic_format_timeframe_zero_raises():
    locale = IcelandicLocale()
    with pytest.raises(ValueError):
        locale._format_timeframe("seconds", 0)


# ── DanishLocale._ordinal_number ──────────────────────────────────────────────

def test_danish_ordinal_number():
    locale = DanishLocale()
    assert locale._ordinal_number(5) == "5."


# ── CzechLocale._format_timeframe ─────────────────────────────────────────────

def test_czech_format_timeframe_string():
    locale = CzechLocale()
    result = locale._format_timeframe("now", 0)
    assert result == "Teď"


def test_czech_format_timeframe_past():
    locale = CzechLocale()
    result = locale._format_timeframe("minutes", -5)
    assert "5" in result


def test_czech_format_timeframe_future_singular():
    locale = CzechLocale()
    # 2 <= abs_delta % 10 <= 4 and abs_delta % 100 not in 10-19
    result = locale._format_timeframe("minutes", 3)
    assert "3" in result


def test_czech_format_timeframe_future_paucal():
    locale = CzechLocale()
    result = locale._format_timeframe("minutes", 5)
    assert "5" in result


def test_czech_format_timeframe_zero():
    locale = CzechLocale()
    result = locale._format_timeframe("minutes", 0)
    assert "0" in result


def test_czech_format_timeframe_future_no_singular_key():
    locale = CzechLocale()
    # "second" has past/future but no future-singular
    result = locale._format_timeframe("second", 1)
    assert result == "vteřina"


# ── SlovakLocale._format_timeframe ────────────────────────────────────────────

def test_slovak_format_timeframe_string():
    locale = SlovakLocale()
    result = locale._format_timeframe("now", 0)
    assert result == "Teraz"


def test_slovak_format_timeframe_past():
    locale = SlovakLocale()
    result = locale._format_timeframe("minutes", -5)
    assert "5" in result


def test_slovak_format_timeframe_future_singular():
    locale = SlovakLocale()
    result = locale._format_timeframe("minutes", 3)
    assert "3" in result


def test_slovak_format_timeframe_future_paucal():
    locale = SlovakLocale()
    result = locale._format_timeframe("minutes", 5)
    assert "5" in result


def test_slovak_format_timeframe_zero():
    locale = SlovakLocale()
    result = locale._format_timeframe("minutes", 0)
    assert "0" in result


def test_slovak_format_timeframe_future_no_singular_key():
    locale = SlovakLocale()
    result = locale._format_timeframe("second", 1)
    assert result == "sekundu"


# ── HebrewLocale._format_timeframe ────────────────────────────────────────────

def test_hebrew_format_timeframe_dual():
    locale = HebrewLocale()
    result = locale._format_timeframe("days", 2)
    assert result == "יומיים"


def test_hebrew_format_timeframe_ten():
    locale = HebrewLocale()
    result = locale._format_timeframe("days", 5)
    assert "5" in result


def test_hebrew_format_timeframe_zero():
    locale = HebrewLocale()
    result = locale._format_timeframe("days", 0)
    assert "0" in result


def test_hebrew_format_timeframe_higher():
    locale = HebrewLocale()
    result = locale._format_timeframe("days", 15)
    assert "15" in result


def test_hebrew_format_timeframe_string():
    locale = HebrewLocale()
    result = locale._format_timeframe("second", 1)
    assert result == "שנייה"


# ── HebrewLocale.describe_multi ───────────────────────────────────────────────

def test_hebrew_describe_multi_single():
    locale = HebrewLocale()
    result = locale.describe_multi([("hours", -2)])
    assert result is not None


def test_hebrew_describe_multi_two_items_past():
    locale = HebrewLocale()
    result = locale.describe_multi([("hours", -2), ("minutes", -30)])
    assert "לפני" in result


def test_hebrew_describe_multi_only_distance():
    locale = HebrewLocale()
    result = locale.describe_multi([("hours", 2), ("minutes", 30)], only_distance=True)
    assert "לפני" not in result
    assert "בעוד" not in result


def test_hebrew_describe_multi_three_items():
    locale = HebrewLocale()
    result = locale.describe_multi([("hours", -2), ("minutes", -30), ("seconds", -15)])
    assert result is not None


# ── HungarianLocale._format_timeframe ─────────────────────────────────────────

def test_hungarian_format_timeframe_past():
    locale = HungarianLocale()
    result = locale._format_timeframe("hours", -2)
    assert "2" in result


def test_hungarian_format_timeframe_future():
    locale = HungarianLocale()
    result = locale._format_timeframe("hours", 2)
    assert "2" in result


def test_hungarian_format_timeframe_string():
    locale = HungarianLocale()
    result = locale._format_timeframe("now", 0)
    assert result == "éppen most"


# ── EsperantoLocale._ordinal_number ───────────────────────────────────────────

def test_esperanto_ordinal_number():
    locale = EsperantoLocale()
    assert locale._ordinal_number(5) == "5a"


# ── ThaiLocale.year_full ──────────────────────────────────────────────────────

def test_thai_year_full():
    locale = ThaiLocale()
    assert locale.year_full(2023) == "2566"


# ── ThaiLocale.year_abbreviation ──────────────────────────────────────────────

def test_thai_year_abbreviation():
    locale = ThaiLocale()
    assert locale.year_abbreviation(2023) == "66"


# ── ThaiLocale._format_relative ───────────────────────────────────────────────

def test_thai_format_relative_now():
    locale = ThaiLocale()
    result = locale._format_relative("ขณะนี้", "now", 0)
    assert result == "ขณะนี้"


def test_thai_format_relative_past():
    locale = ThaiLocale()
    result = locale._format_relative("5 วินาที", "seconds", -5)
    assert " " not in result  # spaces removed for seconds


def test_thai_format_relative_future_non_seconds():
    locale = ThaiLocale()
    result = locale._format_relative("5 นาที", "minutes", 5)
    assert "ในอีก" in result


def test_thai_format_relative_past_non_seconds():
    locale = ThaiLocale()
    result = locale._format_relative("5 นาที", "minutes", -5)
    assert "ที่ผ่านมา" in result


# ── LaotianLocale.year_full ───────────────────────────────────────────────────

def test_laotian_year_full():
    locale = LaotianLocale()
    assert locale.year_full(2023) == "2566"


# ── LaotianLocale.year_abbreviation ───────────────────────────────────────────

def test_laotian_year_abbreviation():
    locale = LaotianLocale()
    assert locale.year_abbreviation(2023) == "66"


# ── LaotianLocale._format_relative ────────────────────────────────────────────

def test_laotian_format_relative_now():
    locale = LaotianLocale()
    result = locale._format_relative("ດຽວນີ້", "now", 0)
    assert result == "ດຽວນີ້"


def test_laotian_format_relative_past_seconds():
    locale = LaotianLocale()
    result = locale._format_relative("5 ວິນາທີ", "seconds", -5)
    assert " " not in result


def test_laotian_format_relative_future_non_seconds():
    locale = LaotianLocale()
    result = locale._format_relative("5 ນາທີ", "minutes", 5)
    assert "ໃນ" in result


def test_laotian_format_relative_past_non_seconds():
    locale = LaotianLocale()
    result = locale._format_relative("5 ນາທີ", "minutes", -5)
    assert "ກ່ອນຫນ້ານີ້" in result


# ── BengaliLocale._ordinal_number ─────────────────────────────────────────────

def test_bengali_ordinal_number_greater_than_10():
    locale = BengaliLocale()
    assert locale._ordinal_number(11) == "11তম"


def test_bengali_ordinal_number_0():
    locale = BengaliLocale()
    assert locale._ordinal_number(0) == "0তম"


def test_bengali_ordinal_number_1():
    locale = BengaliLocale()
    assert locale._ordinal_number(1) == "1ম"


def test_bengali_ordinal_number_5():
    locale = BengaliLocale()
    assert locale._ordinal_number(5) == "5ম"


def test_bengali_ordinal_number_2():
    locale = BengaliLocale()
    assert locale._ordinal_number(2) == "2য়"


def test_bengali_ordinal_number_4():
    locale = BengaliLocale()
    assert locale._ordinal_number(4) == "4র্থ"


def test_bengali_ordinal_number_6():
    locale = BengaliLocale()
    assert locale._ordinal_number(6) == "6ষ্ঠ"


# ── EstonianLocale._format_timeframe ──────────────────────────────────────────

def test_estonian_format_timeframe_future():
    locale = EstonianLocale()
    result = locale._format_timeframe("seconds", 5)
    assert "5" in result


def test_estonian_format_timeframe_past():
    locale = EstonianLocale()
    result = locale._format_timeframe("seconds", -5)
    assert "5" in result


# ── CroatianLocale._format_timeframe ──────────────────────────────────────────

def test_croatian_format_timeframe_double():
    locale = CroatianLocale()
    # 1 < delta <= 4 -> double
    result = locale._format_timeframe("hours", 2)
    assert "2" in result


def test_croatian_format_timeframe_higher():
    locale = CroatianLocale()
    result = locale._format_timeframe("hours", 5)
    assert "5" in result


def test_croatian_format_timeframe_string():
    locale = CroatianLocale()
    result = locale._format_timeframe("second", 1)
    assert result == "sekundu"


# ── MalteseLocale._format_timeframe ───────────────────────────────────────────

def test_maltese_format_timeframe_dual():
    locale = MalteseLocale()
    result = locale._format_timeframe("hours", 2)
    assert "2" in result


def test_maltese_format_timeframe_plural():
    locale = MalteseLocale()
    result = locale._format_timeframe("hours", 5)
    assert "5" in result


def test_maltese_format_timeframe_string():
    locale = MalteseLocale()
    result = locale._format_timeframe("second", 1)
    assert result == "sekonda"


# ── OdiaLocale._ordinal_number ────────────────────────────────────────────────

def test_odia_ordinal_number_greater_than_10():
    locale = OdiaLocale()
    assert locale._ordinal_number(11) == "11ତମ"


def test_odia_ordinal_number_0():
    locale = OdiaLocale()
    assert locale._ordinal_number(0) == "0ତମ"


def test_odia_ordinal_number_1():
    locale = OdiaLocale()
    assert locale._ordinal_number(1) == "1ମ"


def test_odia_ordinal_number_2():
    locale = OdiaLocale()
    assert locale._ordinal_number(2) == "2ୟ"


def test_odia_ordinal_number_4():
    locale = OdiaLocale()
    assert locale._ordinal_number(4) == "4ର୍ଥ"


def test_odia_ordinal_number_6():
    locale = OdiaLocale()
    assert locale._ordinal_number(6) == "6ଷ୍ଠ"


# ── SerbianLocale._format_timeframe ───────────────────────────────────────────

def test_serbian_format_timeframe_double():
    locale = SerbianLocale()
    result = locale._format_timeframe("hours", 2)
    assert "2" in result


def test_serbian_format_timeframe_higher():
    locale = SerbianLocale()
    result = locale._format_timeframe("hours", 5)
    assert "5" in result


def test_serbian_format_timeframe_string():
    locale = SerbianLocale()
    result = locale._format_timeframe("second", 1)
    assert result == "sekundu"


# ── LuxembourgishLocale._ordinal_number ───────────────────────────────────────

def test_luxembourgish_ordinal_number():
    locale = LuxembourgishLocale()
    assert locale._ordinal_number(5) == "5."


# ── LuxembourgishLocale.describe ──────────────────────────────────────────────

def test_luxembourgish_describe_not_only_distance():
    locale = LuxembourgishLocale()
    result = locale.describe("seconds", delta=5)
    assert "an" in result


def test_luxembourgish_describe_only_distance_singular():
    locale = LuxembourgishLocale()
    result = locale.describe("second", delta=1, only_distance=True)
    assert result == "eng Sekonn"


def test_luxembourgish_describe_only_distance_plural():
    locale = LuxembourgishLocale()
    result = locale.describe("seconds", delta=5, only_distance=True)
    assert result == "5 Sekonnen"


# ── ZuluLocale._format_timeframe ──────────────────────────────────────────────

def test_zulu_format_timeframe_string():
    locale = ZuluLocale()
    result = locale._format_timeframe("now", 0)
    assert result == "manje"


def test_zulu_format_timeframe_future():
    locale = ZuluLocale()
    result = locale._format_timeframe("hours", 3)
    assert "3" in result


def test_zulu_format_timeframe_past():
    locale = ZuluLocale()
    result = locale._format_timeframe("hours", -3)
    assert "3" in result


# ── TamilLocale._ordinal_number ───────────────────────────────────────────────

def test_tamil_ordinal_number_1():
    locale = TamilLocale()
    assert locale._ordinal_number(1) == "1வது"


def test_tamil_ordinal_number_positive():
    locale = TamilLocale()
    assert locale._ordinal_number(5) == "5ஆம்"


def test_tamil_ordinal_number_negative():
    locale = TamilLocale()
    assert locale._ordinal_number(-1) == ""


# ── SinhalaLocale._format_timeframe ───────────────────────────────────────────

def test_sinhala_format_timeframe_string():
    locale = SinhalaLocale()
    result = locale._format_timeframe("now", 0)
    assert result == "දැන්"


def test_sinhala_format_timeframe_future():
    locale = SinhalaLocale()
    result = locale._format_timeframe("hours", 3)
    assert "3" in result


def test_sinhala_format_timeframe_past():
    locale = SinhalaLocale()
    result = locale._format_timeframe("hours", -3)
    assert "3" in result


# ── SinhalaLocale.describe ────────────────────────────────────────────────────

def test_sinhala_describe_only_distance():
    locale = SinhalaLocale()
    result = locale.describe("seconds", delta=5, only_distance=True)
    assert "in" not in result


def test_sinhala_describe_not_only_distance():
    locale = SinhalaLocale()
    result = locale.describe("hours", delta=2)
    assert result is not None


# ── AmharicLocale._ordinal_number ─────────────────────────────────────────────

def test_amharic_ordinal_number():
    locale = AmharicLocale()
    assert locale._ordinal_number(5) == "5ኛ"


# ── AmharicLocale._format_timeframe ───────────────────────────────────────────

def test_amharic_format_timeframe_string():
    locale = AmharicLocale()
    result = locale._format_timeframe("now", 0)
    assert result == "አሁን"


def test_amharic_format_timeframe_future():
    locale = AmharicLocale()
    result = locale._format_timeframe("hours", 3)
    assert "3" in result


def test_amharic_format_timeframe_past():
    locale = AmharicLocale()
    result = locale._format_timeframe("hours", -3)
    assert "3" in result


# ── AmharicLocale.describe ────────────────────────────────────────────────────

def test_amharic_describe_only_distance():
    locale = AmharicLocale()
    result = locale.describe("seconds", delta=5, only_distance=True)
    assert result is not None


def test_amharic_describe_not_only_distance():
    locale = AmharicLocale()
    result = locale.describe("hours", delta=2)
    assert result is not None

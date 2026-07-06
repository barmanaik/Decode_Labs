"""Tests for app.security.password_policy."""

from app.security.password_policy import PasswordPolicy


def test_too_short_fails_length():
    result = PasswordPolicy().evaluate("Ab1!")
    assert not result.length_ok
    assert not result.passed


def test_missing_symbol_fails_overall():
    result = PasswordPolicy().evaluate("Abcdefgh1")
    assert result.length_ok
    assert not result.has_symbol
    assert not result.passed


def test_all_classes_present_passes():
    result = PasswordPolicy().evaluate("Abcdef1!gh")
    assert result.length_ok
    assert result.has_upper
    assert result.has_lower
    assert result.has_digit
    assert result.has_symbol
    assert result.passed


def test_variety_count():
    result = PasswordPolicy().evaluate("abcdefgh")  # lowercase only
    assert result.variety_count == 1


def test_recommended_length_flag():
    # 8 chars clears the minimum but not the recommended (12) threshold.
    result = PasswordPolicy().evaluate("Abcdef1!")
    assert result.length_ok
    assert not result.meets_recommended_length

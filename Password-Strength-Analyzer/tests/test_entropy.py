"""Tests for app.services.entropy_service."""

from app.services.entropy_service import EntropyService


def test_empty_password_has_zero_entropy():
    result = EntropyService().calculate("")
    assert result.bits == 0.0


def test_longer_password_has_more_entropy_than_shorter():
    service = EntropyService()
    short_result = service.calculate("abcdef")
    long_result = service.calculate("abcdefabcdef")
    assert long_result.bits > short_result.bits


def test_richer_pool_increases_entropy_for_equal_length():
    service = EntropyService()
    lower_only = service.calculate("abcdefgh")
    mixed = service.calculate("aB3!defg")
    assert mixed.bits > lower_only.bits


def test_unicode_flag_detected():
    result = EntropyService().calculate("pässwörd123")
    assert result.uses_unicode is True


def test_crack_time_is_non_empty_string():
    result = EntropyService().calculate("Abcdefgh1!")
    assert isinstance(result.estimated_crack_time, str)
    assert len(result.estimated_crack_time) > 0

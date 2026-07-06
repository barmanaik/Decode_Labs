"""Tests for app.services.scoring_service, exercised through AnalysisService
so the interaction between policy/pattern/leak/entropy is covered end to end."""

from app.services.analysis_service import AnalysisService


def test_short_common_password_is_weak():
    report = AnalysisService().analyze("12345")
    assert report["strength"] == "weak"


def test_leaked_password_is_forced_weak_even_if_complex_looking():
    # "qwerty123" appears in the leaked corpus.
    report = AnalysisService().analyze("qwerty123")
    assert report["leak"]["is_leaked"] is True
    assert report["strength"] == "weak"
    assert report["score"] == 0.0


def test_long_random_mixed_password_is_strong():
    report = AnalysisService().analyze("Tr@ck-Zephyr-91!Q")
    assert report["strength"] == "strong"


def test_medium_password_between_thresholds():
    # Meets policy minimums but short and low variety of extra entropy.
    report = AnalysisService().analyze("Abcdef1!")
    assert report["strength"] in {"weak", "medium"}

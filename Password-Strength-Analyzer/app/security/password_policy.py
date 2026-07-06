from __future__ import annotations
from dataclasses import dataclass, field
from app.security.constants import (
    MAX_LENGTH,
    MIN_LENGTH,
    RECOMMENDED_LENGTH,
    SYMBOL_CHARS,
)

@dataclass
class PolicyResult:
    length: int
    length_ok: bool
    meets_recommended_length: bool
    has_lower: bool
    has_upper: bool
    has_digit: bool
    has_symbol: bool
    within_max_length: bool
    violations: list[str] = field(default_factory=list)

    @property
    def variety_count(self) -> int:
        """How many of the 4 character classes are present (0-4)."""
        return sum([self.has_lower, self.has_upper, self.has_digit, self.has_symbol])

    @property
    def passed(self) -> bool:
        """Minimum bar: correct length AND every character class present."""
        return self.length_ok and self.within_max_length and self.variety_count == 4


class PasswordPolicy:
    def __init__(self, min_length: int = MIN_LENGTH, max_length: int = MAX_LENGTH):
        self.min_length = min_length
        self.max_length = max_length
    def evaluate(self, password: str) -> PolicyResult:
        length = len(password)
        has_lower = any(char.islower() for char in password)
        has_upper = any(char.isupper() for char in password)
        has_digit = any(char.isdigit() for char in password)
        has_symbol = any(char in SYMBOL_CHARS for char in password)
        length_ok = length >= self.min_length
        within_max_length = length <= self.max_length
        meets_recommended = length >= RECOMMENDED_LENGTH

        violations: list[str] = []
        if not length_ok:
            violations.append(
                f"Password must be at least {self.min_length} characters long."
            )
        if not within_max_length:
            violations.append(
                f"Password exceeds the maximum allowed length of {self.max_length}."
            )
        if not has_upper:
            violations.append("Add at least one uppercase letter (A-Z).")
        if not has_lower:
            violations.append("Add at least one lowercase letter (a-z).")
        if not has_digit:
            violations.append("Add at least one number (0-9).")
        if not has_symbol:
            violations.append("Add at least one symbol (e.g. ! @ # $ %).")

        return PolicyResult(
            length=length,
            length_ok=length_ok,
            meets_recommended_length=meets_recommended,
            has_lower=has_lower,
            has_upper=has_upper,
            has_digit=has_digit,
            has_symbol=has_symbol,
            within_max_length=within_max_length,
            violations=violations,
        )

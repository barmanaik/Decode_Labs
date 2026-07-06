from __future__ import annotations
import math
from dataclasses import dataclass
from app.security.constants import (
    ATTACKER_GUESSES_PER_SECOND,
    DIGIT_POOL,
    LOWER_POOL,
    SYMBOL_CHARS,
    SYMBOL_POOL,
    UPPER_POOL,
)

@dataclass
class EntropyResult:
    pool_size: int
    bits: float
    estimated_crack_time: str
    uses_unicode: bool

class EntropyService:
    def calculate(self, password: str) -> EntropyResult:
        pool_size = self._estimate_pool_size(password)
        length = len(password)

        bits = length * math.log2(pool_size) if pool_size > 1 and length > 0 else 0.0

        uses_unicode = any(ord(char) > 127 for char in password)
        if uses_unicode:
            bits += 4.0

        crack_time = self._estimate_crack_time(bits)

        return EntropyResult(
            pool_size=pool_size,
            bits=round(bits, 2),
            estimated_crack_time=crack_time,
            uses_unicode=uses_unicode,
        )

    @staticmethod
    def _estimate_pool_size(password: str) -> int:
        pool = 0
        if any(char.islower() for char in password):
            pool += LOWER_POOL
        if any(char.isupper() for char in password):
            pool += UPPER_POOL
        if any(char.isdigit() for char in password):
            pool += DIGIT_POOL
        if any(char in SYMBOL_CHARS for char in password):
            pool += SYMBOL_POOL
        return pool or 1  # avoid log2(0) for an empty/degenerate password

    @staticmethod
    def _estimate_crack_time(bits: float) -> str:
        if bits <= 0:
            return "instantly"

        seconds = (2 ** bits) / ATTACKER_GUESSES_PER_SECOND

        thresholds = (
            (1, "seconds"),
            (60, "minutes"),
            (3600, "hours"),
            (86400, "days"),
            (31_536_000, "years"),
            (31_536_000_000, "centuries"),
        )

        if seconds < 1:
            return "instantly"

        value = seconds
        unit = "seconds"
        for size, label in thresholds:
            if seconds >= size:
                value = seconds / size
                unit = label
            else:
                break

        if unit == "centuries" and value > 1_000_000:
            return "longer than the age of the universe"

        return f"~{value:,.1f} {unit}"

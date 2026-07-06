from __future__ import annotations
import hmac
from dataclasses import dataclass
from app.utils.file_loader import load_common_passwords

@dataclass
class LeakResult:
    is_leaked: bool
    matched_entry: str | None = None

class LeakChecker:
    def __init__(self) -> None:
        self._leaked_passwords: list[str] = load_common_passwords()
    def check(self, password: str) -> LeakResult:
        lowered = password.lower()
        for entry in self._leaked_passwords:
            if self._matches_exactly(lowered, entry):
                return LeakResult(is_leaked=True, matched_entry=entry)
        return LeakResult(is_leaked=False)
    @staticmethod
    def _matches_exactly(candidate: str, known_leaked: str) -> bool:
        """Constant-time equality check, immune to per-character timing leaks."""
        return hmac.compare_digest(candidate.encode("utf-8"), known_leaked.encode("utf-8"))

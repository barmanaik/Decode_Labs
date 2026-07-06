from __future__ import annotations
from dataclasses import dataclass, field
from app.utils.file_loader import load_keyboard_patterns
MIN_RUN_LENGTH = 3       # "aaa", "111" -> flagged
MIN_SEQUENCE_LENGTH = 4  # "abcd", "6789" -> flagged
MIN_KEYBOARD_WALK = 4    # "qwer", "asdf" -> flagged

@dataclass
class PatternResult:
    has_repeated_run: bool
    has_sequential_run: bool
    has_keyboard_walk: bool
    matched_patterns: list[str] = field(default_factory=list)

    @property
    def issue_count(self) -> int:
        return sum(
            [self.has_repeated_run, self.has_sequential_run, self.has_keyboard_walk]
        )

class PatternChecker:
    def __init__(self) -> None:
        data = load_keyboard_patterns()
        self._rows = [row.lower() for row in data.get("rows", [])]
        self._sequences = [seq.lower() for seq in data.get("sequences", [])]
        self._common_patterns = [p.lower() for p in data.get("common_patterns", [])]
    def check(self, password: str) -> PatternResult:
        lowered = password.lower()
        matched: list[str] = []

        repeated = self._has_repeated_run(lowered)
        if repeated:
            matched.append("repeated character run")

        sequential = self._has_sequential_run(lowered)
        if sequential:
            matched.append("sequential character run")

        keyboard_walk = self._has_keyboard_walk(lowered)
        if keyboard_walk:
            matched.append("keyboard-adjacent walk")

        for phrase in self._common_patterns:
            if phrase in lowered:
                matched.append(f"known weak pattern: '{phrase}'")

        return PatternResult(
            has_repeated_run=repeated,
            has_sequential_run=sequential,
            has_keyboard_walk=keyboard_walk,
            matched_patterns=matched,
        )

    @staticmethod
    def _has_repeated_run(lowered: str, run_length: int = MIN_RUN_LENGTH) -> bool:
        if len(lowered) < run_length:
            return False
        run = 1
        for i in range(1, len(lowered)):
            run = run + 1 if lowered[i] == lowered[i - 1] else 1
            if run >= run_length:
                return True
        return False

    def _has_sequential_run(
        self, lowered: str, run_length: int = MIN_SEQUENCE_LENGTH
    ) -> bool:
        for sequence in self._sequences:
            forward_hits = self._contains_sliding_run(lowered, sequence, run_length)
            backward_hits = self._contains_sliding_run(
                lowered, sequence[::-1], run_length
            )
            if forward_hits or backward_hits:
                return True
        return False

    def _has_keyboard_walk(
        self, lowered: str, run_length: int = MIN_KEYBOARD_WALK
    ) -> bool:
        for row in self._rows:
            forward_hits = self._contains_sliding_run(lowered, row, run_length)
            backward_hits = self._contains_sliding_run(lowered, row[::-1], run_length)
            if forward_hits or backward_hits:
                return True
        return False

    @staticmethod
    def _contains_sliding_run(haystack: str, source: str, run_length: int) -> bool:
        if len(source) < run_length:
            return False
        for start in range(len(source) - run_length + 1):
            window = source[start : start + run_length]
            if window in haystack:
                return True
        return False

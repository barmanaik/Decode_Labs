from __future__ import annotations
from dataclasses import dataclass
from app.security.constants import (
    SCORE_MEDIUM_THRESHOLD,
    SCORE_STRONG_THRESHOLD,
    STRENGTH_MEDIUM,
    STRENGTH_STRONG,
    STRENGTH_WEAK,
    WEIGHT_CHAR_VARIETY,
    WEIGHT_DICTIONARY_PENALTY,
    WEIGHT_ENTROPY,
    WEIGHT_LENGTH,
    WEIGHT_PATTERN_PENALTY,
)
from app.security.constants import MIN_LENGTH, RECOMMENDED_LENGTH
from app.security.dictionary_checker import DictionaryResult
from app.security.leak_checker import LeakResult
from app.security.pattern_checker import PatternResult
from app.security.password_policy import PolicyResult
from app.services.entropy_service import EntropyResult
from app.utils.helpers import clamp

ENTROPY_BITS_CEILING = 80.0

@dataclass
class ScoreResult:
    score: float
    strength: str

class ScoringService:
    def score(
        self,
        policy: PolicyResult,
        pattern: PatternResult,
        dictionary: DictionaryResult,
        leak: LeakResult,
        entropy: EntropyResult,
    ) -> ScoreResult:
        if leak.is_leaked:
            return ScoreResult(score=0.0, strength=STRENGTH_WEAK)

        length_score = self._length_score(policy.length) * WEIGHT_LENGTH
        variety_score = (policy.variety_count / 4) * WEIGHT_CHAR_VARIETY
        entropy_score = min(entropy.bits / ENTROPY_BITS_CEILING, 1.0) * WEIGHT_ENTROPY

        pattern_penalty = pattern.issue_count * (WEIGHT_PATTERN_PENALTY / 3)
        dictionary_penalty = WEIGHT_DICTIONARY_PENALTY if dictionary.contains_dictionary_word else 0

        raw_score = (
            length_score + variety_score + entropy_score
            - pattern_penalty - dictionary_penalty
        )
        if not policy.passed:
            raw_score = min(raw_score, SCORE_MEDIUM_THRESHOLD - 1)

        final_score = clamp(raw_score, 0, 100)
        return ScoreResult(score=round(final_score, 1), strength=self._classify(final_score))

    @staticmethod
    def _length_score(length: int) -> float:
        if length < MIN_LENGTH:
            return 0.0
        if length >= RECOMMENDED_LENGTH:
            return 1.0
        # Linear ramp between the minimum and the recommended length.
        span = RECOMMENDED_LENGTH - MIN_LENGTH
        return (length - MIN_LENGTH) / span if span else 1.0

    @staticmethod
    def _classify(score: float) -> str:
        if score >= SCORE_STRONG_THRESHOLD:
            return STRENGTH_STRONG
        if score >= SCORE_MEDIUM_THRESHOLD:
            return STRENGTH_MEDIUM
        return STRENGTH_WEAK

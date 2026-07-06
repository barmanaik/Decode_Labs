from __future__ import annotations
from app.security.constants import RECOMMENDED_LENGTH
from app.security.dictionary_checker import DictionaryResult
from app.security.leak_checker import LeakResult
from app.security.pattern_checker import PatternResult
from app.security.password_policy import PolicyResult

class RecommendationService:
    def build(
        self,
        policy: PolicyResult,
        pattern: PatternResult,
        dictionary: DictionaryResult,
        leak: LeakResult,
    ) -> list[str]:
        tips: list[str] = []

        if leak.is_leaked:
            tips.append(
                "This password appears in known breach/leak data -- "
                "stop using it immediately, everywhere."
            )

        tips.extend(policy.violations)

        if policy.length_ok and not policy.meets_recommended_length:
            tips.append(
                f"Consider {RECOMMENDED_LENGTH}+ characters for a stronger margin "
                "against offline brute-force attacks."
            )

        if dictionary.contains_dictionary_word:
            words = ", ".join(dictionary.matched_words[:3])
            tips.append(f"Avoid dictionary words like: {words}.")

        if pattern.has_repeated_run:
            tips.append("Avoid repeating the same character three or more times in a row.")

        if pattern.has_sequential_run:
            tips.append("Avoid simple sequences like 'abcd' or '1234'.")

        if pattern.has_keyboard_walk:
            tips.append("Avoid keyboard-adjacent patterns like 'qwerty' or 'asdf'.")

        if not tips:
            tips.append("Great work -- no weaknesses detected in this password.")

        return tips

from __future__ import annotations
from dataclasses import dataclass, field
COMMON_WORDS = {
    "password", "welcome", "dragon", "monkey", "sunshine", "football",
    "baseball", "master", "shadow", "superman", "batman", "princess",
    "letmein", "login", "admin", "qwerty", "iloveyou", "trustno1",
    "starwars", "hunter", "summer", "winter", "autumn", "spring",
    "freedom", "whatever", "computer", "internet", "michael", "jennifer",
    "jordan", "hannah", "charlie", "hello", "flower", "ninja", "tiger",
    "cheese", "chocolate", "friday",
}
MIN_WORD_LENGTH = 4

@dataclass
class DictionaryResult:
    contains_dictionary_word: bool
    matched_words: list[str] = field(default_factory=list)

class DictionaryChecker:
    def __init__(self, wordlist: set[str] | None = None) -> None:
        self._wordlist = wordlist if wordlist is not None else COMMON_WORDS
    def check(self, password: str) -> DictionaryResult:
        lowered = password.lower()
        matches = [
            word
            for word in self._wordlist
            if len(word) >= MIN_WORD_LENGTH and word in lowered
        ]
        return DictionaryResult(
            contains_dictionary_word=len(matches) > 0,
            matched_words=sorted(matches),
        )

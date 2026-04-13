from __future__ import annotations

import random
from collections import Counter
from pathlib import Path


WORD_LENGTH = 5
MAX_GUESSES = 6
LETTER_STATUS_CORRECT = "correct"
LETTER_STATUS_PRESENT = "present"
LETTER_STATUS_ABSENT = "absent"

_ANSWER_LIST_CACHE: list[str] | None = None
_ALLOWED_GUESS_SET_CACHE: set[str] | None = None


def _answers_path() -> Path:
    return Path(__file__).resolve().parent / "data" / "words.txt"


def _allowed_guesses_path() -> Path:
    return Path(__file__).resolve().parent / "data" / "allowed_guesses.txt"


def load_answer_list() -> list[str]:
    global _ANSWER_LIST_CACHE
    if _ANSWER_LIST_CACHE is not None:
        return _ANSWER_LIST_CACHE

    words: list[str] = []
    for raw_line in _answers_path().read_text(encoding="utf-8").splitlines():
        word = raw_line.strip().lower()
        if len(word) == WORD_LENGTH and word.isalpha():
            words.append(word)

    unique_words = sorted(set(words))
    _ANSWER_LIST_CACHE = unique_words
    return _ANSWER_LIST_CACHE


def load_allowed_guess_set() -> set[str]:
    """All valid guesses (superset of possible answers)."""
    global _ALLOWED_GUESS_SET_CACHE
    if _ALLOWED_GUESS_SET_CACHE is not None:
        return _ALLOWED_GUESS_SET_CACHE

    allowed: set[str] = set()
    for raw_line in _allowed_guesses_path().read_text(encoding="utf-8").splitlines():
        word = raw_line.strip().lower()
        if len(word) == WORD_LENGTH and word.isalpha():
            allowed.add(word)

    # Answers may include words not present in the broader guess list.
    allowed.update(load_answer_list())
    _ALLOWED_GUESS_SET_CACHE = allowed
    return _ALLOWED_GUESS_SET_CACHE


def random_answer() -> str:
    words = load_answer_list()
    if not words:
        raise ValueError("Answer word list is empty.")
    return random.choice(words)


def is_valid_guess(guess: str) -> bool:
    return (
        len(guess) == WORD_LENGTH
        and guess.isalpha()
        and guess.lower() in load_allowed_guess_set()
    )


def score_guess(guess: str, answer: str) -> list[str]:
    guess = guess.lower()
    answer = answer.lower()
    result = [LETTER_STATUS_ABSENT] * WORD_LENGTH
    remaining = Counter()

    for idx, (guess_char, answer_char) in enumerate(zip(guess, answer)):
        if guess_char == answer_char:
            result[idx] = LETTER_STATUS_CORRECT
        else:
            remaining[answer_char] += 1

    for idx, guess_char in enumerate(guess):
        if result[idx] != LETTER_STATUS_ABSENT:
            continue
        if remaining[guess_char] > 0:
            result[idx] = LETTER_STATUS_PRESENT
            remaining[guess_char] -= 1

    return result


def word_set() -> set[str]:
    """Compatibility alias for allowed guesses (debugging / instrumentation)."""
    return load_allowed_guess_set()

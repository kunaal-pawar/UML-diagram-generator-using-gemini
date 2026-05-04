"""
Heuristic validation for natural-language requirement input.

Rejects obvious non-requirements: symbol-only strings and likely gibberish.
"""

from __future__ import annotations

import re
from typing import Tuple

# Short tokens that often appear in real requirements (lowercase).
_COMMON_TOKENS = frozenset({
    "a", "an", "the", "and", "or", "to", "of", "in", "on", "at", "for", "with",
    "from", "by", "as", "is", "are", "was", "were", "be", "been", "being",
    "have", "has", "had", "do", "does", "did", "can", "could", "will", "would",
    "should", "must", "may", "not", "if", "then", "else", "when", "while",
    "user", "users", "admin", "system", "application", "app", "service", "data",
    "database", "server", "client", "web", "api", "login", "logout", "register",
    "account", "order", "orders", "payment", "product", "products", "cart",
    "customer", "manager", "report", "reports", "view", "add", "edit", "delete",
    "create", "update", "manage", "process", "send", "receive", "email", "file",
    "upload", "download", "search", "student", "course", "teacher", "class",
})


def _max_consonant_run(word: str) -> int:
    vowels = frozenset("aeiou")
    best = cur = 0
    for c in word.lower():
        if c.isalpha() and c not in vowels:
            cur += 1
            best = max(best, cur)
        else:
            cur = 0
    return best


def validate_requirement_text(text: str) -> Tuple[bool, str]:
    """
    Returns (True, "") if input is acceptable, else (False, user-facing message).
    """
    if text is None:
        return False, "Please enter valid input."

    s = text.strip()
    if not s:
        return False, "Please enter valid input."

    # Letters / digits (ignore whitespace for ratio)
    compact = re.sub(r"\s+", "", s)
    if not compact:
        return False, "Please enter valid input."

    letters = sum(1 for c in compact if c.isalpha())
    digits = sum(1 for c in compact if c.isdigit())

    # Only symbols / punctuation / emoji — no letters or digits
    if letters == 0 and digits == 0:
        return False, "Please enter valid input."

    # Almost no letters (mostly @@## etc.)
    if letters > 0 and letters / len(compact) < 0.2:
        return False, "Please enter valid input."

    tokens = re.findall(r"[A-Za-z]+", s.lower())
    if not tokens:
        return False, "Please enter valid input."

    total_letters = sum(len(t) for t in tokens)
    vowel_count = sum(1 for t in tokens for c in t if c in "aeiou")
    vowel_ratio = vowel_count / total_letters if total_letters else 0.0

    # Natural English tends to have a healthy vowel share; keyboard mash often does not.
    if total_letters >= 10 and vowel_ratio < 0.14:
        return False, "Please enter valid input."

    # Long consonant runs are rare in normal requirement prose.
    for t in tokens:
        if len(t) >= 6 and _max_consonant_run(t) >= 5:
            return False, "Please enter valid input."

    # Single long “word” without typical word shape (e.g. ajdshakfgbakhfa)
    if len(tokens) == 1:
        w = tokens[0]
        if len(w) >= 12:
            if vowel_ratio < 0.22 or _max_consonant_run(w) >= 4:
                return False, "Please enter valid input."

    # Longer text should contain at least one common English / domain token.
    if total_letters >= 28:
        if not any(t in _COMMON_TOKENS for t in tokens):
            if vowel_ratio < 0.30:
                return False, "Please enter valid input."

    return True, ""

"""Rule model and loading for :mod:`vocx` transcription."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field

# Punctuation characters stripped from the edges of a word before matching an
# override (and re-attached afterwards).
_PUNCTUATION = ",.!?;:*\"'«»„“<>()[]{}"


@dataclass(frozen=True)
class Override:
    """A whole-word replacement (Esperanto word -> phonetic Polish word)."""

    esperanto: str
    polish: str


@dataclass(frozen=True)
class Fragment:
    """A regex-based replacement applied to a word fragment.

    ``match`` is compiled once at construction time and stored in ``pattern``;
    the original Go code recompiled the expression for every word.
    """

    match: str
    replace: str
    pattern: re.Pattern[str] = field(repr=False, compare=False)

    @classmethod
    def compile(cls, match: str, replace: str) -> "Fragment":
        return cls(match=match, replace=replace, pattern=re.compile(match))


@dataclass
class Rules:
    """A complete set of transcription rules."""

    letters: dict[str, str] = field(default_factory=dict)
    fragments: list[Fragment] = field(default_factory=list)
    overrides: list[Override] = field(default_factory=list)
    numbers: dict[str, str] = field(default_factory=dict)

    def find_override(self, word: str) -> str | None:
        """Return the override for ``word``, or ``None`` if there is none.

        A single leading and/or trailing punctuation character is stripped
        before matching (case-insensitively) and re-attached to the result.
        """
        if not word:
            return None

        prefix = word[0]
        prefixed = prefix in _PUNCTUATION
        if prefixed:
            word = word[1:]

        if not word:
            return None

        postfix = word[-1]
        postfixed = postfix in _PUNCTUATION
        if postfixed:
            word = word[:-1]

        lowered = word.lower()

        for override in self.overrides:
            if override.esperanto.lower() == lowered:
                head = prefix if prefixed else ""
                tail = postfix if postfixed else ""
                return f"{head}{override.polish}{tail}"

        return None


def load_rules(data: str) -> Rules:
    """Parse a JSON rules document into a :class:`Rules` instance.

    Raises ``json.JSONDecodeError`` for malformed JSON and ``re.error`` for an
    invalid fragment pattern.
    """
    parsed = json.loads(data)

    fragments = [
        Fragment.compile(fragment["match"], fragment["replace"])
        for fragment in parsed.get("fragments", [])
    ]
    overrides = [
        Override(esperanto=override["eo"], polish=override["pl"])
        for override in parsed.get("overrides", [])
    ]

    return Rules(
        letters=dict(parsed.get("letters", {})),
        fragments=fragments,
        overrides=overrides,
        numbers=dict(parsed.get("numbers", {})),
    )

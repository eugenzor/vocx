"""The :class:`Transcriber` -- Esperanto text to phonetic Polish."""

from __future__ import annotations

from .default_rules import DEFAULT_RULES
from .rules import Rules, load_rules


class Transcriber:
    """Transcribes Esperanto text into phonetic Polish for TTS engines."""

    def __init__(self, rules: Rules | None = None) -> None:
        self.rules = rules if rules is not None else load_rules(DEFAULT_RULES)

    def load_rules(self, data: str) -> None:
        """Replace the current rules with those parsed from a JSON string."""
        self.rules = load_rules(data)

    def transcribe(self, text: str) -> str:
        """Transcribe ``text`` using the current rules."""
        text = text.replace("\n", " ")

        words = []
        for token in text.split(" "):
            transcribed = self._transcribe_word(token)
            if transcribed:
                words.append(transcribed)

        return " ".join(words)

    def _transcribe_word(self, word: str) -> str:
        word = word.strip()

        if not word:
            return word

        if _is_number(word):
            return self.transcribe_number(*_parse_number(word))

        override = self.rules.find_override(word)
        if override is not None:
            return override

        letters = [self.rules.letters.get(letter.lower(), letter) for letter in word]
        word = "".join(letters)

        for fragment in self.rules.fragments:
            word = fragment.pattern.sub(fragment.replace, word)

        return word

    def transcribe_number(self, whole: int, fraction: int = 0) -> str:
        result = self.transcribe_number_part(whole)

        if fraction != 0 and fraction < 100:
            return f"{result}, komo {self.transcribe_number_part(fraction)}"

        return result

    def transcribe_number_part(self, number: int) -> str:
        def get_number(value: int) -> str:
            return self.rules.numbers.get(str(value), "")

        def transcribe(one: int, ten: int, hundred: int, include_one: bool) -> str:
            parts: list[str] = []

            if hundred > 0:
                if hundred == 1:
                    parts.append(get_number(100))
                else:
                    parts.append(f"{get_number(hundred)} {get_number(100)}")

            if ten > 0:
                if ten == 1:
                    parts.append(get_number(10))
                else:
                    parts.append(f"{get_number(ten)} {get_number(10)}")

            if one == 1:
                if include_one:
                    parts.append(get_number(1))
            elif one != 0:
                parts.append(get_number(one))

            return " ".join(parts)

        ones = number % 10
        tens = (number // 10) % 10
        hundreds = (number // 100) % 10
        thousands = (number // 1000) % 10
        ten_thousands = (number // 10000) % 10
        hundred_thousands = (number // 100000) % 10
        millions = (number // 1000000) % 10
        ten_millions = (number // 10000000) % 10
        hundred_millions = (number // 100000000) % 10

        first = transcribe(ones, tens, hundreds, True)
        second = transcribe(thousands, ten_thousands, hundred_thousands, False)
        third = transcribe(millions, ten_millions, hundred_millions, False)

        def has_values(*values: int) -> bool:
            return any(value != 0 for value in values)

        result = ""

        if has_values(millions, ten_millions, hundred_millions):
            result += f"{third} {get_number(1000000)},"

        if has_values(thousands, ten_thousands, hundred_thousands):
            result += f" {second} {get_number(1000)},"

        if has_values(ones, tens, hundreds):
            result += f" {first}"

        return result.strip().rstrip(",")


def new_transcriber() -> Transcriber:
    """Return a :class:`Transcriber` with the default rules (Go name parity)."""
    return Transcriber()


def _is_number(word: str) -> bool:
    candidate = word.replace(",", "").replace(".", "")
    try:
        float(candidate)
    except ValueError:
        return False
    return True


def _parse_number(word: str) -> tuple[int, int]:
    parts = word.replace(".", "").split(",")

    if len(parts) == 1:
        return int(parts[0]), 0

    if len(parts) == 2:
        return int(parts[0]), int(parts[1])

    return 0, 0

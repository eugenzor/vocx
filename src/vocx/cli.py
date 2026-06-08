"""Command-line interface for :mod:`vocx`."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence

from .transcriber import Transcriber


def main(argv: Sequence[str] | None = None) -> int:
    """Entry point for the ``vocx`` command.

    Transcribes the text given as positional arguments, or read from standard
    input when no text is supplied.
    """
    parser = argparse.ArgumentParser(
        prog="vocx",
        description="Transcribe Esperanto text into phonetic Polish for TTS engines.",
    )
    parser.add_argument(
        "text",
        nargs="*",
        help="Text to transcribe. If omitted, text is read from stdin.",
    )
    parser.add_argument(
        "-r",
        "--rules",
        metavar="PATH",
        help="Path to a custom JSON rules document.",
    )

    args = parser.parse_args(argv)

    transcriber = Transcriber()
    if args.rules:
        with open(args.rules, encoding="utf-8") as rules_file:
            transcriber.load_rules(rules_file.read())

    text = " ".join(args.text) if args.text else sys.stdin.read()

    print(transcriber.transcribe(text))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

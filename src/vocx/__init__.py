"""vocx -- transcribe Esperanto text into phonetic Polish for TTS engines."""

from __future__ import annotations

from .cli import main
from .default_rules import DEFAULT_RULES
from .rules import Fragment, Override, Rules, load_rules
from .transcriber import Transcriber, new_transcriber

__version__ = "0.1.0"

__all__ = [
    "DEFAULT_RULES",
    "Fragment",
    "Override",
    "Rules",
    "Transcriber",
    "__version__",
    "load_rules",
    "main",
    "new_transcriber",
]

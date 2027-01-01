"""Keyword spotting for Arabic and English driving commands."""

from ..protocol import Command

# Order matters: the first matching group wins. Matching is by substring so that
# Arabic words carrying prefixes are still recognised.
KEYWORDS = (
    (("دام", "أمام", "forward"), Command.FORWARD),
    (("يمين", "right"), Command.RIGHT),
    (("شمال", "يسار", "left"), Command.LEFT),
    (("نص", "منتصف", "str"), Command.CENTER),
    (("قف", "وقف", "stop"), Command.STOP),
    (("فتح", "open"), Command.LIGHT_ON),
    (("غلق", "قفل", "close"), Command.LIGHT_OFF),
    (("ورا", "خلف", "وره", "ورى", "back"), None),  # reverse: recognised, not implemented
)


def match_command(text: str) -> Command | None:
    for words, command in KEYWORDS:
        if any(word in text for word in words):
            return command
    return None

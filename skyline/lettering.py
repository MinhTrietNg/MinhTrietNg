"""Set text as outlines, so it looks the same on every machine.

The outlines in ``glyphs.json`` come from Be Vietnam Pro, which is licensed under
the SIL Open Font License 1.1 (see ``OFL.txt``).
"""

from __future__ import annotations

import json
from pathlib import Path

_GLYPHS = json.loads(Path(__file__).with_name("glyphs.json").read_text("utf-8"))


def text_width(text: str, size: float, style: str = "text") -> float:
    """Width of a line of text in pixels, without extra letter spacing."""
    return sum(_GLYPHS[style][char][0] for char in text) * size / 1000


def text_path(
    text: str,
    x: float,
    y: float,
    size: float,
    style: str = "text",
    spacing: float = 0,
) -> str:
    """Draw one line of text as SVG paths.

    Parameters
    ----------
    text : str
        Text to draw. Every character must exist in ``glyphs.json``.
    x, y : float
        Start of the baseline in pixels.
    size : float
        Font size in pixels.
    style : {"text", "display"}
        Which set of outlines to use.
    spacing : float
        Extra space after each letter, in thousandths of the font size.

    Returns
    -------
    str
        A ``<g>`` element that inherits its fill from its parent.
    """
    glyphs = _GLYPHS[style]
    parts = []
    cursor = 0.0
    for char in text:
        advance, outline = glyphs[char]
        if outline:
            parts.append(f'<path transform="translate({cursor:g})" d="{outline}"/>')
        cursor += advance + spacing
    scale = f"{size / 1000:g}"
    return f'<g transform="translate({x:g} {y:g}) scale({scale})">{"".join(parts)}</g>'

"""Draw the city as an animated SVG."""

from __future__ import annotations

import random
from dataclasses import dataclass

from skyline.buildings import Building, fit_city
from skyline.contributions import Week
from skyline.lettering import text_path, text_width

NAME = "Nguyễn Minh Triết"
ROLE = "AI and software engineer in Vietnam"
LIGHTS_ON_SECONDS = 2.6


@dataclass(frozen=True)
class Theme:
    """Colours of one time of day."""

    sky: tuple[str, str, str]
    ink: str
    wall: str
    quiet_wall: str
    windows: tuple[str, str]
    river: tuple[str, str]
    river_ink: str
    disc: str
    stars: bool


@dataclass(frozen=True)
class Layout:
    """Sizes and positions for one screen shape, in pixels."""

    width: int
    height: int
    quay: int
    margin: int
    max_tower: int
    weeks: int
    name_lines: tuple[str, ...]
    name_size: int
    name_y: int
    role_size: int
    caption_size: int
    disc: tuple[int, int, int]


THEMES = {
    "dark": Theme(
        sky=("#0c1236", "#2a2a63", "#8a4f7d"),
        ink="#ffffff",
        wall="#0a0e29",
        quiet_wall="#141839",
        windows=("#ffcf70", "#fff1cf"),
        river=("#3a2f63", "#0c1236"),
        river_ink="#e6e4f7",
        disc="#fff1cf",
        stars=True,
    ),
    "light": Theme(
        sky=("#a9cdf0", "#d8e3f3", "#ffcfae"),
        ink="#17214f",
        wall="#263268",
        quiet_wall="#7384b8",
        windows=("#ffd15c", "#fff3cf"),
        river=("#c9d3ea", "#94b8e0"),
        river_ink="#17214f",
        disc="#fff8e8",
        stars=False,
    ),
}

LAYOUTS = {
    "wide": Layout(
        width=1280,
        height=600,
        quay=500,
        margin=48,
        max_tower=300,
        weeks=53,
        name_lines=(NAME,),
        name_size=92,
        name_y=128,
        role_size=30,
        caption_size=21,
        disc=(1172, 100, 40),
    ),
    "narrow": Layout(
        width=720,
        height=884,
        quay=710,
        margin=36,
        max_tower=350,
        weeks=26,
        name_lines=("Nguyễn", "Minh Triết"),
        name_size=112,
        name_y=130,
        role_size=36,
        caption_size=29,
        disc=(612, 100, 38),
    ),
}


def _walls(building: Building, left: float, quay: float, cell: float) -> str:
    """Outline of a building as one path that follows its roof line."""
    x = left + building.x * cell
    path = [f"M{x:.1f} {quay}"]
    for floors in building.columns:
        roof = floors + 0.45 if building.lit else 0.8
        path.append(f"V{quay - roof * cell:.1f}h{cell:.2f}")
    return "".join(path) + f"V{quay}z"


def _windows(
    building: Building, left: float, quay: float, cell: float
) -> tuple[str, str]:
    """Lit windows as two paths, one for each colour of light."""
    paths: tuple[list[str], list[str]] = ([], [])
    wide, tall = cell * 0.56, cell * 0.64
    for column, floor in building.lit:
        x = left + (building.x + column + 0.22) * cell
        y = quay - (floor + 0.85) * cell
        shade = 1 if (column * 7 + floor * 13) % 5 == 0 else 0
        paths[shade].append(f"M{x:.1f} {y:.1f}h{wide:.1f}v{tall:.1f}h-{wide:.1f}z")
    return "".join(paths[0]), "".join(paths[1])


def _stars(layout: Layout) -> str:
    """A fixed scatter of stars that stays clear of the lettering."""
    rng = random.Random(7)
    text_right = layout.margin + max(
        text_width(ROLE, layout.role_size),
        *(text_width(line, layout.name_size, "display") for line in layout.name_lines),
    )
    text_bottom = _role_y(layout) + layout.role_size
    stars = []
    while len(stars) < 60:
        x = rng.randrange(layout.width)
        y = rng.randrange(int(layout.quay * 0.6))
        radius = rng.choice((0.9, 1.2, 1.7))
        opacity = rng.uniform(0.35, 0.95)
        if x > text_right + 12 or y > text_bottom:
            stars.append(
                f'<circle cx="{x}" cy="{y}" r="{radius}" opacity="{opacity:.2f}"/>'
            )
    return "".join(stars)


def _role_y(layout: Layout) -> float:
    """Baseline of the line under the name."""
    extra_lines = len(layout.name_lines) - 1
    return (
        layout.name_y
        + extra_lines * layout.name_size * 1.1
        + layout.role_size * 1.8
    )


def _captions(total: int, layout: Layout) -> tuple[str, ...]:
    """Explain how to read the picture."""
    noun = "contribution" if total == 1 else "contributions"
    if layout.weeks >= 53:
        return (
            f"{total:,} {noun} in the past year. "
            "Each building is a week, each lit window is one contribution.",
        )
    return (
        f"{total:,} {noun} in the past {layout.weeks} weeks.",
        "Each building is a week,",
        "each lit window is one contribution.",
    )


def render(weeks: list[Week], theme: Theme, layout: Layout) -> str:
    """Draw the skyline.

    Parameters
    ----------
    weeks : list of Week
        Weekly contribution counts, oldest first.
    theme : Theme
        Colours to use.
    layout : Layout
        Canvas shape; it also decides how many recent weeks are shown.

    Returns
    -------
    str
        A complete SVG document.
    """
    shown = weeks[-layout.weeks :]
    total = sum(week.count for week in shown)
    left = layout.margin
    city, cell = fit_city(shown, layout.width - 2 * left, layout.max_tower)
    width, height, quay = layout.width, layout.height, layout.quay

    quiet = "".join(_walls(b, left, quay, cell) for b in city if not b.lit)
    busy = "".join(_walls(b, left, quay, cell) for b in city if b.lit)
    lights = []
    for index, building in enumerate(city):
        if building.lit:
            warm, pale = _windows(building, left, quay, cell)
            delay = 0.5 + LIGHTS_ON_SECONDS * index / len(city)
            lights.append(
                f'<g class="on" style="animation-delay:{delay:.2f}s">'
                f'<path fill="{theme.windows[0]}" d="{warm}"/>'
                f'<path fill="{theme.windows[1]}" d="{pale}"/></g>'
            )

    text = [
        text_path(
            line,
            layout.margin - 4,
            layout.name_y + i * layout.name_size * 1.1,
            layout.name_size,
            "display",
            -18,
        )
        for i, line in enumerate(layout.name_lines)
    ]
    text.append(text_path(ROLE, layout.margin, _role_y(layout), layout.role_size))
    captions = _captions(total, layout)
    line_height = layout.caption_size * 1.35
    first = height - 30 - line_height * (len(captions) - 1)
    caption = "".join(
        text_path(line, layout.margin, first + i * line_height, layout.caption_size)
        for i, line in enumerate(captions)
    )
    disc_x, disc_y, disc_r = layout.disc
    stars = f'<g fill="#fff">{_stars(layout)}</g>' if theme.stars else ""

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" \
width="{width}" height="{height}" role="img" aria-labelledby="t">
<title id="t">{NAME}. {ROLE}. {" ".join(captions)}</title>
<style>
.on{{animation:on .7s both}}
@keyframes on{{0%{{opacity:0}}25%{{opacity:.8}}40%{{opacity:.25}}100%{{opacity:1}}}}
@media (prefers-reduced-motion:reduce){{.on{{animation:none}}}}
</style>
<defs>
<linearGradient id="sky" x2="0" y2="1"><stop stop-color="{theme.sky[0]}"/>\
<stop offset=".6" stop-color="{theme.sky[1]}"/>\
<stop offset="1" stop-color="{theme.sky[2]}"/></linearGradient>
<linearGradient id="river" x2="0" y2="1"><stop stop-color="{theme.river[0]}"/>\
<stop offset="1" stop-color="{theme.river[1]}"/></linearGradient>
<filter id="ripple" x="0" y="0" width="1" height="1">\
<feGaussianBlur stdDeviation="1 7"/></filter>
<clipPath id="frame"><rect width="{width}" height="{height}" rx="16"/></clipPath>
<linearGradient id="fade" gradientUnits="userSpaceOnUse" x2="0" y1="{quay}" \
y2="{first - layout.caption_size:g}"><stop stop-color="#fff"/>\
<stop offset="1" stop-color="#fff" stop-opacity=".12"/></linearGradient>
<mask id="water"><rect y="{quay}" width="{width}" height="{height - quay}" \
fill="url(#fade)"/></mask>
</defs>
<g clip-path="url(#frame)">
<rect width="{width}" height="{quay}" fill="url(#sky)"/>
{stars}
<circle cx="{disc_x}" cy="{disc_y}" r="{disc_r}" fill="{theme.disc}"/>
<g id="city"><path fill="{theme.quiet_wall}" d="{quiet}"/>\
<path fill="{theme.wall}" d="{busy}"/>
{"".join(lights)}</g>
<rect y="{quay}" width="{width}" height="{height - quay}" fill="url(#river)"/>
<g mask="url(#water)"><use href="#city" opacity=".6" filter="url(#ripple)" \
transform="matrix(1 0 0 -.5 0 {quay * 1.5:g})"/></g>
<g fill="{theme.ink}">{"".join(text)}</g>
<g fill="{theme.river_ink}">{caption}</g>
</g>
</svg>
"""

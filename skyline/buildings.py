"""Turn weekly contribution counts into buildings with lit windows."""

from __future__ import annotations

import math
import random
from dataclasses import dataclass

from skyline.contributions import Week

FLOORS_PER_COLUMN = 2.6
MIN_GAP = 0.7


@dataclass(frozen=True)
class Building:
    """One week, drawn as a building. Units are window cells, not pixels.

    Attributes
    ----------
    x : float
        Left edge of the building.
    columns : tuple of int
        Number of floors in each window column, left to right.
    lit : tuple of (int, int)
        Lit windows as (column, floor) pairs; one for every contribution.
    """

    x: float
    columns: tuple[int, ...]
    lit: tuple[tuple[int, int], ...]

    @property
    def width(self) -> int:
        """Width in window cells."""
        return len(self.columns)

    @property
    def height(self) -> int:
        """Height of the tallest column in window cells."""
        return max(self.columns)


def _profile(width: int, style: int) -> list[float]:
    """Relative height of each column, which gives a building its outline."""
    if width < 4:
        return [1.0] * width
    centre = (width - 1) / 2
    if width >= 9:
        steps = ((0.2, 1.0), (0.5, 0.86), (0.8, 0.66), (1.0, 0.44))
        distances = [abs(i - centre) / centre for i in range(width)]
        return [next(h for d, h in steps if far <= d) for far in distances]
    shoulder = max(1, width // 3)
    if style == 0:
        return [0.78] * shoulder + [1.0] * (width - shoulder)
    if style == 1:
        return [1.0] * (width - shoulder) + [0.7] * shoulder
    return [0.84] + [1.0] * (width - 2) + [0.84]


def _columns(count: int, style: int) -> tuple[int, ...]:
    """Smallest outline with room for `count` windows."""
    width = max(1, round(math.sqrt(count / FLOORS_PER_COLUMN)))
    profile = _profile(width, style)
    height = 1
    while True:
        columns = tuple(max(1, round(height * part)) for part in profile)
        if sum(columns) >= count:
            return columns
        height += 1


def fit_city(
    weeks: list[Week], width: float, max_height: float
) -> tuple[list[Building], float]:
    """Build a city that spans `width` without passing `max_height`.

    Parameters
    ----------
    weeks : list of Week
        Weekly contribution counts, oldest first.
    width, max_height : float
        Space available, in pixels.

    Returns
    -------
    city : list of Building
        Buildings, spread out to fill the width.
    cell : float
        Size of one window cell in pixels.
    """
    city = build_city(weeks)
    tallest = max(building.height for building in city)
    cell = min(width / city_width(city), max_height / (tallest + 1))
    if len(city) > 1:
        walls = sum(building.width for building in city)
        city = build_city(weeks, (width / cell - walls) / (len(city) - 1))
    return city, cell


def build_city(weeks: list[Week], gap: float = MIN_GAP) -> list[Building]:
    """Lay out one building per week, oldest on the left.

    Parameters
    ----------
    weeks : list of Week
        Weekly contribution counts.
    gap : float
        Space between buildings, in window cells.

    Returns
    -------
    list of Building
        Buildings whose lit windows add up to the number of contributions.
        Quiet weeks become low buildings with no light.
    """
    city = []
    x = 0.0
    for week in weeks:
        rng = random.Random(week.first_day)
        columns = _columns(week.count, rng.randrange(3))
        windows = [(c, f) for c, floors in enumerate(columns) for f in range(floors)]
        lit = tuple(sorted(rng.sample(windows, week.count)))
        city.append(Building(x, columns, lit))
        x += len(columns) + gap
    return city


def city_width(city: list[Building]) -> float:
    """Distance from the first wall to the last, in window cells."""
    return city[-1].x + city[-1].width

"""Write every version of the skyline: ``python -m skyline <login> <folder>``.

Needs a GitHub token in the ``GITHUB_TOKEN`` environment variable.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

from skyline.contributions import fetch_weeks
from skyline.render import LAYOUTS, THEMES, render


def main(login: str, folder: str) -> None:
    """Fetch the contributions of `login` and save the pictures in `folder`."""
    weeks = fetch_weeks(login, os.environ["GITHUB_TOKEN"])
    target = Path(folder)
    target.mkdir(parents=True, exist_ok=True)
    for shape, layout in LAYOUTS.items():
        for time_of_day, theme in THEMES.items():
            path = target / f"skyline-{shape}-{time_of_day}.svg"
            path.write_text(render(weeks, theme, layout), "utf-8", newline="\n")
            print(f"{path}: {path.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("usage: python -m skyline <login> <folder>")
    main(sys.argv[1], sys.argv[2])

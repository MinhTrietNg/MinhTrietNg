"""Read the public contribution calendar of a GitHub user."""

from __future__ import annotations

import json
import urllib.request
from dataclasses import dataclass

API_URL = "https://api.github.com/graphql"
QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        weeks { firstDay contributionDays { contributionCount } }
      }
    }
  }
}
"""


@dataclass(frozen=True)
class Week:
    """Contributions made in one calendar week.

    Attributes
    ----------
    first_day : str
        ISO date of the first day of the week.
    count : int
        Number of contributions in the week.
    """

    first_day: str
    count: int


def parse_weeks(payload: dict) -> list[Week]:
    """Turn a GraphQL response into weekly totals, oldest first.

    Parameters
    ----------
    payload : dict
        Decoded response of `QUERY`.

    Returns
    -------
    list of Week
        One entry per calendar week.

    Raises
    ------
    RuntimeError
        If GitHub reported an error, or the user has no calendar.
    """
    user = (payload.get("data") or {}).get("user")
    if payload.get("errors") or not user:
        raise RuntimeError(f"GitHub API error: {payload.get('errors') or payload}")
    weeks = user["contributionsCollection"]["contributionCalendar"]["weeks"]
    if not weeks:
        raise RuntimeError("GitHub returned an empty contribution calendar")
    return [
        Week(
            week["firstDay"],
            sum(day["contributionCount"] for day in week["contributionDays"]),
        )
        for week in weeks
    ]


def fetch_weeks(login: str, token: str) -> list[Week]:
    """Download the last year of contributions for a user.

    Parameters
    ----------
    login : str
        GitHub user name.
    token : str
        Any valid token; the one GitHub Actions provides is enough.

    Returns
    -------
    list of Week
        One entry per calendar week, oldest first.
    """
    body = json.dumps({"query": QUERY, "variables": {"login": login}}).encode()
    request = urllib.request.Request(
        API_URL,
        data=body,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "profile-skyline",
        },
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return parse_weeks(json.load(response))

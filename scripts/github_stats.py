"""Reads public GitHub numbers and turns them into what the cards show."""
import json
import os
import urllib.request
from collections import Counter
from dataclasses import dataclass
from datetime import date

QUERY = """
query($login: String!) {
  user(login: $login) {
    pullRequests { totalCount }
    issues { totalCount }
    repositories(first: 100, privacy: PUBLIC, ownerAffiliations: OWNER, isFork: false) {
      totalCount
      nodes { stargazerCount languages(first: 20) { edges { size node { name } } } }
    }
    contributionsCollection {
      totalCommitContributions
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount contributionLevel weekday } }
      }
    }
  }
}
"""
LEVELS = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]


@dataclass(frozen=True)
class Day:
    date: date
    count: int
    level: int
    weekday: int


@dataclass(frozen=True)
class Stats:
    counters: list  # [(label, value)]
    languages: list  # [(name, share)], shares sum to 1
    weeks: list  # [[Day]]
    contributions: int


def fetch_stats(login):
    user = _query(login)
    repositories = user["repositories"]
    activity = user["contributionsCollection"]
    calendar = activity["contributionCalendar"]
    return Stats(
        counters=[
            ("commits", activity["totalCommitContributions"]),
            ("PRs", user["pullRequests"]["totalCount"]),
            ("issues", user["issues"]["totalCount"]),
            ("stars", sum(repo["stargazerCount"] for repo in repositories["nodes"])),
            ("repos", repositories["totalCount"]),
        ],
        languages=language_shares([_language_sizes(repo) for repo in repositories["nodes"]]),
        weeks=[[_day(day) for day in week["contributionDays"]] for week in calendar["weeks"]],
        contributions=calendar["totalContributions"],
    )


def language_shares(repositories, top=5):
    """Average share per repository, so one repo with vendored code does not outweigh the rest."""
    shares = Counter()
    for sizes in repositories:
        total = sum(sizes.values())
        for name, size in sizes.items():
            shares[name] += size / total
    total = sum(shares.values())
    if not total:
        return []
    leaders = [(name, share / total) for name, share in shares.most_common(top)]
    rest = 1 - sum(share for _, share in leaders)
    return leaders + [("Other", rest)] if rest > 1e-9 else leaders


def current_streak(days):
    """Today without contributions does not break the streak: the day is not over yet."""
    past = days[:-1] if days and not days[-1].count else days
    streak = []
    for day in reversed(past):
        if not day.count:
            break
        streak.insert(0, day)
    return streak


def longest_streak(days):
    longest, running = [], []
    for day in days:
        running = running + [day] if day.count else []
        if len(running) > len(longest):
            longest = running
    return longest


def _query(login):
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        payload = json.load(response)
    if payload.get("errors"):
        raise RuntimeError(f"GitHub GraphQL: {payload['errors']}")
    return payload["data"]["user"]


def _language_sizes(repo):
    return {edge["node"]["name"]: edge["size"] for edge in repo["languages"]["edges"]}


def _day(raw):
    return Day(
        date=date.fromisoformat(raw["date"]),
        count=raw["contributionCount"],
        level=LEVELS.index(raw["contributionLevel"]),
        weekday=raw["weekday"],
    )

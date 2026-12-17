"""GitHub data: the contribution calendar, repo languages and the summary stats shown on every card."""
import datetime
import json
import urllib.error
import urllib.request

API = "https://api.github.com"


class DataError(Exception):
    """A problem fetching or reading data, worded for the person running the tool."""


def api(path, token, query=None, variables=None):
    body = json.dumps({"query": query, "variables": variables}).encode() if query else None
    req = urllib.request.Request(API + path, data=body, headers={
        "Authorization": "bearer " + token, "Accept": "application/vnd.github+json", "User-Agent": "commit-diorama"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        if e.code == 401:
            raise DataError("GitHub rejected the token (401 Unauthorized); check GITHUB_TOKEN") from e
        raise DataError(f"GitHub API returned {e.code} for {path}") from e
    except urllib.error.URLError as e:
        raise DataError(f"cannot reach GitHub: {e.reason}") from e


def fetch_weeks(user, token):
    """[[(weekday, count, 'YYYY-MM-DD'), ...] per week], oldest week first."""
    q = """query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{
           weeks{contributionDays{date weekday contributionCount}}}}}}"""
    res = api("/graphql", token, q, {"u": user})
    node = (res.get("data") or {}).get("user")
    if node is None:
        errors = "; ".join(e.get("message", "") for e in res.get("errors") or [])
        raise DataError(errors or f"no GitHub user named {user!r}")
    cal = node["contributionsCollection"]["contributionCalendar"]
    return [[(d["weekday"], d["contributionCount"], d["date"]) for d in w["contributionDays"]] for w in cal["weeks"]]


NOT_LANGUAGES = {"Jupyter Notebook"}  # GitHub reports notebooks as a language; they're a file format


def fetch_languages(user, token):
    """Primary languages of the user's own public repos, most common first."""
    counts, page = {}, 1
    while True:
        repos = api(f"/users/{user}/repos?per_page=100&type=owner&page={page}", token)
        for r in repos:
            if not r["fork"] and r["language"] and r["language"] not in NOT_LANGUAGES:
                counts[r["language"]] = counts.get(r["language"], 0) + 1
        if len(repos) < 100:
            break
        page += 1
    return sorted(counts, key=lambda k: -counts[k])


def summarize(weeks, langs):
    days = [d for w in weeks for d in w]
    best = max(days, key=lambda d: d[1])
    streak = run = 0
    for _, c, _ in days:
        run = run + 1 if c else 0
        streak = max(streak, run)
    when = datetime.date.fromisoformat(best[2])
    return {"total": sum(d[1] for d in days), "streak": streak, "best": best[1],
            "best_date": f"{when:%b} {when.day}", "langs": langs[:4]}


def leveler(values):
    """GitHub-style 0-4 levels: 0 for none, quartiles of the non-zero values."""
    nz = sorted(v for v in values if v > 0)
    cuts = [nz[len(nz) * k // 4] for k in (1, 2, 3)] if nz else []
    return lambda v: 0 if v <= 0 else 1 + sum(v > c for c in cuts)


def fetch(user, token):
    weeks = fetch_weeks(user, token)
    return weeks, summarize(weeks, fetch_languages(user, token))


def load(path):
    """(weeks, info) from a file written by save()."""
    try:
        with open(path, encoding="utf-8") as f:
            saved = json.load(f)
        return saved["weeks"], saved["info"]
    except (OSError, ValueError, KeyError, TypeError) as e:
        raise DataError(f"cannot read data file {path}: {e}") from e


def save(path, weeks, info):
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"weeks": weeks, "info": info}, f)

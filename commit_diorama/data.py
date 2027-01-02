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


def fetch_weeks(user, token, since=None, until=None):
    """[[(weekday, count, 'YYYY-MM-DD'), ...] per week], oldest week first.

    without since/until this is the last 365 days, the way GitHub's own profile calendar works;
    with them it is the given range, which may be any year the user was active.
    """
    q = """query($u:String!,$from:DateTime,$to:DateTime){user(login:$u){contributionsCollection(from:$from,to:$to){contributionCalendar{
           weeks{contributionDays{date weekday contributionCount}}}}}}"""
    res = api("/graphql", token, q, {"u": user, "from": since, "to": until})
    node = (res.get("data") or {}).get("user")
    if node is None:
        errors = "; ".join(e.get("message", "") for e in res.get("errors") or [])
        raise DataError(errors or f"no GitHub user named {user!r}")
    cal = node["contributionsCollection"]["contributionCalendar"]
    return [[(d["weekday"], d["contributionCount"], d["date"]) for d in w["contributionDays"]] for w in cal["weeks"]]


MAX_SPAN = datetime.timedelta(days=365)  # the longest span GitHub's contribution collection accepts


def spans(since, until):
    """Split a range into spans of at most a year, the longest GitHub's collection accepts."""
    start = datetime.datetime.fromisoformat(since.replace("Z", "+00:00"))
    end = datetime.datetime.fromisoformat(until.replace("Z", "+00:00"))
    if end - start <= MAX_SPAN:
        return [(since, until)]
    cut = (start + (end - start) / 2).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    return spans(since, cut) + spans(cut, until)


def weeks_from_days(days):
    """Days back into calendar weeks (Sunday first), oldest week first."""
    weeks = {}
    for date in sorted(days):
        d = datetime.date.fromisoformat(date)
        weeks.setdefault(d - datetime.timedelta(days=(d.weekday() + 1) % 7), []).append(days[date])
    return [weeks[start] for start in sorted(weeks)]


def fetch_year(user, token, year):
    """The weeks of one calendar year, asked for in spans GitHub accepts and stitched back together."""
    since, until = f"{year}-01-01T00:00:00Z", f"{year}-12-31T23:59:59Z"
    days = {}
    for a, b in spans(since, until):
        for week in fetch_weeks(user, token, a, b):
            for weekday, count, date in week:
                days[date] = (weekday, count, date)
    return weeks_from_days(days)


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


def fetch(user, token, year=None):
    """Weeks and stats for the user: the last 365 days, or one calendar year."""
    weeks = fetch_weeks(user, token) if year is None else fetch_year(user, token, year)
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

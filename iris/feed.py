"""Write Iris's latest public reviews into README.md, between the iris:reviews markers.

Run: python3 iris/feed.py
Runs on a schedule in .github/workflows/iris-feed.yml with that workflow's own token, which cannot
read private repositories. Only PRs that melocalex opened are listed, so nobody else can get text
onto the profile by opening a PR.
"""
import json
import os
import re
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path

README = Path(__file__).parent.parent / "README.md"
START, END = "<!-- iris:reviews:start -->", "<!-- iris:reviews:end -->"
QUERY = "is:pr is:public user:melocalex author:melocalex reviewed-by:app/iris-melocalex"
BOT = "iris-melocalex[bot]"
SHOWN = 5

HEAD = re.compile(r"\*\*(Blocker|Inconclusive|Nonblocking|Clean)\*\*(.*)")
COUNT = re.compile(r"\d+ (?:blocker|fix|suggestion|question)(?:e?s)?\b")
FINDING = re.compile(r"\*\*F\d+ · \[[^\]]+\] (.+?)\*\* \(`blocker`")


def get(path):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "iris-feed"}
    if token := os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {token}"
    with urllib.request.urlopen(urllib.request.Request(f"https://api.github.com{path}", headers=headers), timeout=20) as r:
        return json.load(r)


def plain(text, limit):
    """One line of text that cannot carry markup, links or our own markers into the README."""
    text = " ".join(text.replace("`", "").split())
    if len(text) > limit:
        text = text[:limit].rsplit(" ", 1)[0] + "…"
    text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return re.sub(r"([\\*_\[\]|~])", r"\\\1", text)


def row(pr, review):
    """One README bullet, or None when the review does not start with a verdict line.

    It says what she found at one commit. The PR may have changed or merged since.
    """
    head = HEAD.match(review["body"] or "")
    if not head:
        return None
    repo = pr["repository_url"].rsplit("/", 1)[1]
    day = datetime.fromisoformat(review["submitted_at"])
    found = COUNT.findall(head[2])
    if head[1] == "Inconclusive" or not found:
        found.insert(0, "nothing to fix" if head[1] == "Clean" else head[1].lower())
    details = [f"{day:%b} {day.day}, commit {(review['commit_id'] or 'unknown')[:7]}", ", ".join(found)]
    if finding := FINDING.search(review["body"]):
        details.append(plain(finding[1], 110))
    return (f"- [{repo}#{pr['number']}]({review['html_url']}) {plain(pr['title'], 80)}"
            f"<br><sub>{' · '.join(details)}</sub>")


def latest():
    """Iris's newest review on each PR, newest first."""
    found = []
    search = urllib.parse.urlencode({"q": QUERY, "sort": "updated", "per_page": SHOWN * 2})
    for pr in get(f"/search/issues?{search}")["items"]:
        path = urllib.parse.urlparse(pr["repository_url"]).path
        reviews = [r for r in get(f"{path}/pulls/{pr['number']}/reviews?per_page=100") if r["user"] and r["user"]["login"] == BOT]
        if reviews:
            newest = max(reviews, key=lambda r: r["submitted_at"])
            found.append((newest["submitted_at"], row(pr, newest)))
    return [line for _, line in sorted(found, key=lambda f: f[0], reverse=True) if line][:SHOWN]


def splice(readme, rows):
    if readme.count(START) != 1 or readme.count(END) != 1:
        raise SystemExit("README.md needs exactly one pair of iris:reviews markers")
    before, rest = readme.split(START)
    return before + START + "\n" + "\n".join(rows) + "\n" + END + rest.split(END)[1]


def main():
    rows = latest()
    if not rows:
        raise SystemExit("No reviews found; README.md left as it is")
    README.write_text(splice(README.read_text(encoding="utf-8"), rows), encoding="utf-8")


if __name__ == "__main__":
    main()

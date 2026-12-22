"""Hand unanswered "Ask Iris" issues to her OpenBot webhook routine.

Run by .github/workflows/ask-iris.yml on each new question and every 30 minutes, so a question asked
while OpenBot is offline is sent again later. OpenBot drops repeats by delivery ID. Limits are
enforced here, before a stranger's text can wake the agent. Setup: iris/ROUTINE.md
Test: python3 -m unittest discover iris
"""
import hashlib
import hmac
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from datetime import datetime, timedelta, timezone

LABEL = "ask-iris"
THREAD_MAX = 6    # questions per thread
USER_MAX = 8      # questions per person in 24 hours
TOTAL_MAX = 40    # questions from everyone in 24 hours
CHARS_MAX = 1500  # per message; longer ones are cut and flagged
READ_MAX = 500    # issues, and comments per issue, read in one run


def get(path):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "ask-iris",
               "Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}"}
    with urllib.request.urlopen(urllib.request.Request(f"https://api.github.com{path}", headers=headers), timeout=20) as r:
        return json.load(r)


def get_all(path):
    """The first READ_MAX items of a list. `path` ends in ? or &."""
    items = []
    for page in range(1, READ_MAX // 100 + 1):
        batch = get(f"{path}per_page=100&page={page}")
        items += batch
        if len(batch) < 100:
            break
    return items


def runs(repo, login, since):
    """How often `login` started this workflow. Unlike a comment, a visitor cannot delete a run."""
    query = urllib.parse.urlencode({"actor": login, "created": f">={since}", "per_page": 1})
    return get(f"/repos/{repo}/actions/workflows/ask-iris.yml/runs?{query}")["total_count"]


def thread(issue, comments, iris):
    """The conversation between the asker, Iris (the login `iris`) and the owner. Everyone else is left out."""
    body = re.sub(r"\A### .*\n+", "", issue["body"] or "")
    out = [{"id": 0, "at": issue["created_at"], "who": "asker", "text": body}]
    for c in comments:
        user = c["user"] or {}
        if user.get("login", "").lower() == iris.lower():
            who = "iris"
        elif user.get("id") == issue["user"]["id"]:
            who = "asker"
        elif c["author_association"] == "OWNER":
            who = "alex"
        else:
            continue
        out.append({"id": c["id"], "at": c["created_at"], "who": who, "text": c["body"]})
    return out


def uses(messages):
    """What counts toward the limits: Iris's replies, plus questions without one.

    A visitor can delete their own comments but not hers, so deleting a question gives nothing back.
    """
    following = [m["who"] for m in messages[1:]] + [None]
    return [m for m, after in zip(messages, following)
            if m["who"] == "iris" or (m["who"] == "asker" and after != "iris")]


def select(threads, since):
    """Threads that wait for Iris and fit the limits. `threads` is a list of (issue, messages)."""
    used = sorted((m["at"], issue["user"]["id"], issue["number"], m["id"])
                  for issue, messages in threads for m in uses(messages) if m["at"] >= since)
    allowed, per_user = set(), Counter()
    for _, user, number, message in used:
        if len(allowed) < TOTAL_MAX and per_user[user] < USER_MAX:
            per_user[user] += 1
            allowed.add((number, message))
    return [(issue, messages) for issue, messages in threads
            if issue["state"] == "open" and messages[-1]["who"] == "asker"
            and len(uses(messages)) <= THREAD_MAX
            and issue["comments"] < READ_MAX  # so all her replies are among the comments that were read
            and (issue["number"], messages[-1]["id"]) in allowed]


def event(repo, issue, messages):
    """Delivery ID and body. Both stay the same when a question is sent again."""
    question = messages[-1]
    data = {"repo": repo, "issue": issue["number"], "asker": issue["user"]["login"],
            "question": question["text"][:CHARS_MAX], "question_was_cut": len(question["text"]) > CHARS_MAX,
            "earlier": [{"who": m["who"], "text": m["text"][:CHARS_MAX]} for m in messages[:-1]][-10:]}
    body = {"type": "iris.question", "occurredAt": question["at"], "data": data}
    return f"ask-{issue['number']}-{question['id']}", json.dumps(body, separators=(",", ":")).encode()


def send(url, secret, delivery, body):
    stamp = str(int(time.time()))
    signature = hmac.new(secret.encode(), f"{stamp}.{delivery}.".encode() + body, hashlib.sha256).hexdigest()
    headers = {"Content-Type": "application/json", "X-OpenBot-Timestamp": stamp,
               "X-OpenBot-Delivery-Id": delivery, "X-OpenBot-Signature": f"sha256={signature}"}
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data=body, method="POST", headers=headers), timeout=20) as r:
            print(delivery, r.status)
    except urllib.error.HTTPError as e:
        if e.code not in (429, 503, 504):
            raise
        print(f"::warning::{delivery}: OpenBot is offline or busy ({e.code}); the next run sends it again")


def main():
    url, secret, iris = (os.environ.get(k, "").strip() for k in ("WEBHOOK_URL", "WEBHOOK_SECRET", "IRIS_LOGIN"))
    if not (url and secret and iris):
        print("Ask Iris is off: set OPENBOT_ASK_URL, OPENBOT_ASK_SECRET and OPENBOT_ASK_LOGIN to turn it on.")
        return
    repo = os.environ["GITHUB_REPOSITORY"]
    since = (datetime.now(timezone.utc) - timedelta(days=1)).strftime("%Y-%m-%dT%H:%M:%SZ")
    issues = get_all(f"/repos/{repo}/issues?labels={LABEL}&state=all&since={since}&")
    if len(issues) >= READ_MAX:
        raise SystemExit("Too many Ask Iris issues in 24 hours to count; sending nothing")
    threads = [(i, thread(i, get_all(f"/repos/{repo}/issues/{i['number']}/comments?") if i["comments"] else [], iris))
               for i in issues if i["user"] and i["user"]["type"] != "Bot" and "pull_request" not in i]
    for issue, messages in select(threads, since):
        if runs(repo, issue["user"]["login"], since) <= USER_MAX:
            send(url, secret, *event(repo, issue, messages))


if __name__ == "__main__":
    main()

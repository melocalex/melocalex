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
import urllib.request
from collections import Counter
from datetime import datetime, timedelta, timezone

LABEL = "ask-iris"
MARK = "<!-- iris -->"  # ends every reply, so a reply posted from the owner's account is not read as a question
THREAD_MAX = 6    # questions per thread
USER_MAX = 8      # questions per person in 24 hours
TOTAL_MAX = 40    # questions from everyone in 24 hours
CHARS_MAX = 1500  # per message; longer ones are cut and flagged
PAGES_MAX = 5


def get(path):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "ask-iris",
               "Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}"}
    with urllib.request.urlopen(urllib.request.Request(f"https://api.github.com{path}", headers=headers), timeout=20) as r:
        return json.load(r)


def thread(issue, comments):
    """The conversation between the asker, Iris and the owner. Anyone else's comments are left out."""
    body = re.sub(r"\A### .*\n+", "", issue["body"] or "")
    out = [{"id": 0, "at": issue["created_at"], "who": "asker", "text": body}]
    for c in comments:
        user = c["user"] or {}
        if user.get("type") == "Bot" or MARK in c["body"]:
            who = "iris"
        elif user.get("id") == issue["user"]["id"]:
            who = "asker"
        elif c["author_association"] == "OWNER":
            who = "alex"
        else:
            continue
        out.append({"id": c["id"], "at": c["created_at"], "who": who, "text": c["body"]})
    return out


def select(threads, since):
    """Threads that wait for Iris and fit the limits. `threads` is a list of (issue, messages)."""
    asked = sorted((m["at"], issue["user"]["id"], issue["number"], m["id"])
                   for issue, messages in threads for m in messages if m["who"] == "asker" and m["at"] >= since)
    allowed, per_user = set(), Counter()
    for _, user, number, message in asked:
        if len(allowed) < TOTAL_MAX and per_user[user] < USER_MAX:
            per_user[user] += 1
            allowed.add((number, message))
    return [(issue, messages) for issue, messages in threads
            if issue["state"] == "open" and messages[-1]["who"] == "asker"
            and sum(m["who"] == "asker" for m in messages) <= THREAD_MAX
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
    url, secret = os.environ.get("WEBHOOK_URL", "").strip(), os.environ.get("WEBHOOK_SECRET", "").strip()
    if not url or not secret:
        print("Ask Iris is off: OPENBOT_ASK_URL or OPENBOT_ASK_SECRET is not set.")
        return
    repo = os.environ["GITHUB_REPOSITORY"]
    since = (datetime.now(timezone.utc) - timedelta(days=1)).strftime("%Y-%m-%dT%H:%M:%SZ")
    issues = []
    for page in range(1, PAGES_MAX + 1):
        batch = get(f"/repos/{repo}/issues?labels={LABEL}&state=all&since={since}&per_page=100&page={page}")
        issues += batch
        if len(batch) < 100:
            break
    else:
        raise SystemExit("Too many Ask Iris issues in 24 hours to count; sending nothing")
    threads = [(i, thread(i, get(f"/repos/{repo}/issues/{i['number']}/comments?per_page=100") if i["comments"] else []))
               for i in issues if i["user"] and i["user"]["type"] != "Bot" and i["comments"] <= 100 and "pull_request" not in i]
    for issue, messages in select(threads, since):
        send(url, secret, *event(repo, issue, messages))


if __name__ == "__main__":
    main()

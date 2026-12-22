import unittest
from unittest import mock

import feed

PR = {"repository_url": "https://api.github.com/repos/melocalex/iris", "number": 1, "title": "A title"}
HOSTILE = "x <!-- iris:reviews:end --> <img src=x> [c](http://e) **b**"


def review(body, at="2026-12-21T11:35:08Z", login=feed.BOT):
    return {"user": {"login": login}, "body": body, "submitted_at": at, "commit_id": "abcdef1234", "html_url": "https://github.com/a"}


def details(body):
    return feed.row(PR, review(body)).split("<sub>")[1].removesuffix("</sub>").removeprefix("Dec 21, commit abcdef1 · ")


class Row(unittest.TestCase):
    def test_counts(self):
        self.assertEqual(details("**Clean** · nothing to fix · coverage complete"), "nothing to fix")
        self.assertEqual(details("**Nonblocking** · 2 fixes, 1 before-merge check"), "2 fixes, 1 before-merge check")

    def test_unfinished_review_never_reads_as_clean(self):
        self.assertEqual(details("**Inconclusive** · coverage partial"), "inconclusive")
        self.assertEqual(details("**Inconclusive** · 1 fix · coverage partial"), "inconclusive, 1 fix")

    def test_first_blocker_from_the_model_or_stage_0(self):
        for id in ("F1", "S1"):
            self.assertEqual(details(f"**Blocker** · 1 blocker\n\n**{id} · [security] It breaks** (`blocker`)"), "1 blocker · It breaks")


class Readme(unittest.TestCase):
    def test_hostile_text_stays_text(self):
        line = feed.row({**PR, "title": HOSTILE}, review(f"**Blocker** · 1 blocker\n\n**F1 · [x] {HOSTILE}** (`blocker`)"))
        out = feed.splice(f"a\n{feed.START}\nold\n{feed.END}\nb", [line])
        self.assertEqual(out.count(feed.END), 1)
        self.assertNotIn("<img", out)
        self.assertNotIn("[c](", out)
        self.assertTrue(out.startswith("a\n") and out.endswith("\nb"))

    def test_damaged_markers_are_refused(self):
        for readme in ("none", feed.START, (feed.START + feed.END) * 2):
            with self.assertRaises(SystemExit):
                feed.splice(readme, ["row"])


class Latest(unittest.TestCase):
    def test_newest_verdict_by_the_bot_wins(self):
        reviews = [review("**Blocker** · 1 blocker"), review("**Clean** · nothing", "2026-12-21T12:00:00Z"),
                   review("A follow-up without a verdict", "2026-12-21T13:00:00Z"), review("**Blocker** · 9 blockers", None),
                   review("**Blocker** · 9 blockers", "2026-12-21T14:00:00Z", login="someone")]
        with mock.patch.object(feed, "get", lambda path: {"items": [PR]} if "/search/" in path else reviews):
            rows = feed.latest()
        self.assertEqual(len(rows), 1)
        self.assertIn("nothing to fix", rows[0])


if __name__ == "__main__":
    unittest.main()

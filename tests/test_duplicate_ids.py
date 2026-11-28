"""A feed that lists two items under one id must not make the seen-store flip-flop."""
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from watcher import run as runmod
from watcher.state import State
from tests.test_adjacent import feed

RULES = {"since": "2026-09-28", "strong": ["White House Accord"], "weak": [], "min_weak": 2, "notify_cap": 10}
NEW = ("d1", "White House Accord signed", "2026-10-03T08:00:00Z")
OLD = ("d1", "Unrelated older post", "2025-06-26T08:00:00Z")


class DuplicateIdTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.state = State(Path(self.tmp.name) / "seen.json")
        self.src = [{"id": "s", "label": "S", "type": "feed", "url": "u"}]

    def collect(self, *entries):
        with mock.patch.object(runmod, "fetch", lambda url: (feed(*entries), url)):
            return runmod.collect(self.src, RULES, self.state, log=lambda *_: None)

    def test_first_item_wins_and_duplicate_is_ignored(self):
        found, _, new_items = self.collect(NEW, OLD)
        self.assertEqual([m["item"]["title"] for m in found], ["White House Accord signed"])
        self.assertEqual(len(new_items), 1)

    def test_not_reported_again_on_the_next_run(self):
        found, _, new_items = self.collect(NEW, OLD)
        for it in new_items:  # what run() does after a successful send
            self.state.mark(it)
        for _ in range(3):
            found, _, new_items = self.collect(NEW, OLD)
            self.assertEqual((found, new_items), ([], []))


if __name__ == "__main__":
    unittest.main()

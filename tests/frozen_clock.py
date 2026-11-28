"""Pin run.main()'s clock so tests with fixed 2026-10 sample dates do not age out of the page's 30-day window."""
from datetime import datetime, timezone
from unittest import mock

from watcher import run as runmod

FROZEN = datetime(2026, 10, 5, 12, tzinfo=timezone.utc)


class _Frozen(datetime):
    @classmethod
    def now(cls, tz=None):
        return FROZEN if tz is None else FROZEN.astimezone(tz)


def freeze_run_clock():
    """Start a patch of watcher.run.datetime; the caller must stop it (use addCleanup(p.stop))."""
    p = mock.patch.object(runmod, "datetime", _Frozen)
    p.start()
    return p

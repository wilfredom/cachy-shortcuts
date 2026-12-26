"""What has the keyboard, when the compositor can't say it.

A panel on a layer surface is no window, so no compositor names it as the
focused one, and COSMIC names no window at all. Such a program can say it
itself: while it has the keyboard, it keeps one line in
``$XDG_RUNTIME_DIR/cachy-shortcuts/context``, its app id and its process id.
The overlay then shows that app's cheat sheet. `cachy tower` does this.

A program that crashed can't take its line back, so a line counts only while
its process lives.
"""

from __future__ import annotations

import os
from pathlib import Path


def path() -> Path | None:
    base = os.environ.get("XDG_RUNTIME_DIR")
    return Path(base) / "cachy-shortcuts" / "context" if base else None


def announced() -> str | None:
    """The app id that a live program announced, or None."""
    file = path()
    if file is None:
        return None
    try:
        app_id, pid = file.read_text(encoding="utf-8").split()
        if int(pid) <= 0:
            return None
        os.kill(int(pid), 0)  # signal 0 only asks
    except PermissionError:
        return app_id  # it lives, and belongs to somebody else
    except (OSError, ValueError, OverflowError):
        return None
    return app_id

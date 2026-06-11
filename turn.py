"""Send one turn of input to a running NetHack SSH session.

Usage:
    python turn.py <keys>

Configuration:
    NH_HOST      SSH host, default: localhost
    NH_PORT      SSH port, default: 2222
    NH_USER      SSH username, default: agent1
    NH_PASS      SSH password, default: letmein

The server re-attaches to the user's tmux session on each connection, so game
state persists between invocations.
"""
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "client"))

from agent_client import NetHackSession  # noqa: E402


def main() -> None:
    keys = sys.argv[1] if len(sys.argv) > 1 else ""
    session = NetHackSession(
        host=os.environ.get("NH_HOST", "localhost"),
        port=int(os.environ.get("NH_PORT", "2222")),
        username=os.environ.get("NH_USER", "agent1"),
        password=os.environ.get("NH_PASS", "letmein"),
    ).connect()
    try:
        # After attach, give tmux time to replay the screen.
        session.read_screen(timeout=2.5, quiet_ms=300)
        if keys:
            # Send one keystroke at a time so prompts in longer command
            # sequences can render before the next key.
            for ch in keys:
                session.send_keys(ch)
                time.sleep(0.15)
                session.read_screen(timeout=1.0, quiet_ms=150)
        screen = session.read_screen(timeout=3.0, quiet_ms=300)
        for line in screen.lines:
            print(line.rstrip())
    finally:
        session.close()


if __name__ == "__main__":
    main()

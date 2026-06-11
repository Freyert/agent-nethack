"""
random_agent.py — sanity check that the harness works end-to-end.

Connects, accepts the default character, then mashes random movement keys.
Not a serious agent — just proves your container + client are healthy.
"""

import random
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "client"))

from agent_client import NetHackSession  # noqa: E402

MOVE_KEYS = list("hjklyubn")  # vi-keys: 8 directions
OTHER_KEYS = [".", "s"]       # rest, search


def main() -> None:
    with NetHackSession(host="localhost", port=2222,
                        username="agent1", password="letmein") as s:
        # Initial draw + accept "Shall I pick a character's ..." default.
        screen = s.read_screen(timeout=3.0)
        print(screen.text)
        print("---")

        # Press y/return a few times to get past character-creation prompts.
        for keys in ("y", "\r", " ", " "):
            screen = s.step(keys, timeout=1.5)

        for turn in range(200):
            key = random.choice(MOVE_KEYS + OTHER_KEYS)
            screen = s.step(key, timeout=1.0)
            print(f"\n=== turn {turn}  key={key!r} ===")
            print(screen.text)
            if "DYWYPI" in screen.text or "Do you want your possessions" in screen.text:
                print("RIP.")
                s.send_keys("n\r")
                break
            time.sleep(0.05)


if __name__ == "__main__":
    main()

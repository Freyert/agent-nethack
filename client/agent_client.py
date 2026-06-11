"""
agent_client.py — thin wrapper for driving NetHack over SSH.

Usage:
    from agent_client import NetHackSession

    with NetHackSession(host="localhost", port=2222,
                        username="agent1", password="letmein") as s:
        screen = s.read_screen()        # current 80x24 text grid
        print(screen.text)
        s.send_keys("j")                # one move south
        screen = s.read_screen()

Design notes:
  * One SSH connection == one NetHack game. The login shell *is* nethack,
    so closing the session ends the game.
  * `read_screen()` waits until output is quiet for `quiet_ms` (the game
    has finished drawing) or `timeout` elapses.
  * Input is just keystrokes — same as a human at the terminal. Multi-key
    commands (e.g. "Zb*" to cast spell b at target *) are sent verbatim.
"""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import List, Optional

import paramiko
import pyte


@dataclass
class Screen:
    """A snapshot of the terminal at a moment in time."""
    lines: List[str]          # 24 lines, each padded to `cols` chars
    cursor: tuple[int, int]   # (row, col), 0-indexed

    @property
    def text(self) -> str:
        return "\n".join(self.lines)

    @property
    def message_line(self) -> str:
        """Top line — where NetHack prints messages and prompts."""
        return self.lines[0].rstrip() if self.lines else ""

    @property
    def status_lines(self) -> List[str]:
        """Bottom two lines — name/stats/dungeon level/HP/etc."""
        return [l.rstrip() for l in self.lines[-2:]]


class NetHackSession:
    def __init__(
        self,
        host: str = "localhost",
        port: int = 2222,
        username: str = "agent1",
        password: str = "letmein",
        cols: int = 80,
        rows: int = 24,
        term: str = "xterm-256color",
    ):
        self.host = host
        self.port = port
        self.username = username
        self.password = password
        self.cols = cols
        self.rows = rows
        self.term = term

        self._client: Optional[paramiko.SSHClient] = None
        self._chan: Optional[paramiko.Channel] = None
        self._screen = pyte.Screen(cols, rows)
        self._stream = pyte.Stream(self._screen)

    # ----- lifecycle -----------------------------------------------------

    def connect(self) -> "NetHackSession":
        self._client = paramiko.SSHClient()
        self._client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        self._client.connect(
            self.host,
            port=self.port,
            username=self.username,
            password=self.password,
            look_for_keys=False,
            allow_agent=False,
        )
        self._chan = self._client.invoke_shell(
            term=self.term, width=self.cols, height=self.rows
        )
        self._chan.settimeout(0.0)  # non-blocking reads
        return self

    def close(self) -> None:
        try:
            if self._chan is not None:
                self._chan.close()
        finally:
            if self._client is not None:
                self._client.close()
            self._chan = None
            self._client = None

    def __enter__(self) -> "NetHackSession":
        return self.connect()

    def __exit__(self, exc_type, exc, tb) -> None:
        self.close()

    # ----- I/O -----------------------------------------------------------

    def send_keys(self, keys: str) -> None:
        if self._chan is None:
            raise RuntimeError("not connected")
        self._chan.sendall(keys.encode("utf-8"))

    def _drain(self, timeout: float, quiet_ms: int) -> None:
        """Feed bytes into the pyte screen until the game stops drawing."""
        if self._chan is None:
            raise RuntimeError("not connected")
        deadline = time.monotonic() + timeout
        last_recv = time.monotonic()
        quiet = quiet_ms / 1000.0
        while time.monotonic() < deadline:
            try:
                data = self._chan.recv(4096)
            except Exception:
                data = b""
            if data:
                self._stream.feed(data.decode("utf-8", errors="replace"))
                last_recv = time.monotonic()
            else:
                if time.monotonic() - last_recv >= quiet:
                    return
                time.sleep(0.01)

    def read_screen(self, timeout: float = 2.0, quiet_ms: int = 80) -> Screen:
        self._drain(timeout=timeout, quiet_ms=quiet_ms)
        return Screen(
            lines=list(self._screen.display),
            cursor=(self._screen.cursor.y, self._screen.cursor.x),
        )

    def step(self, keys: str, timeout: float = 2.0, quiet_ms: int = 80) -> Screen:
        """Send keys, then return the screen once the game settles."""
        self.send_keys(keys)
        return self.read_screen(timeout=timeout, quiet_ms=quiet_ms)

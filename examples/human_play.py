"""
human_play.py — connect a human to NetHack through the SAME SSH path
agents use. Useful for debugging the harness: if a human can play through
this script, agents can play through it too.

This bypasses the pyte screen-rendering layer and just proxies raw bytes
in both directions, so you see the real terminal UI.
"""

import os
import select
import sys
import termios
import tty

import paramiko


def main() -> None:
    host = os.environ.get("NH_HOST", "localhost")
    port = int(os.environ.get("NH_PORT", "2222"))
    user = os.environ.get("NH_USER", "human")
    pw = os.environ.get("NH_PASS", "letmein")

    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    client.connect(host, port=port, username=user, password=pw,
                   look_for_keys=False, allow_agent=False)
    chan = client.invoke_shell(term=os.environ.get("TERM", "xterm-256color"),
                               width=80, height=24)

    old = termios.tcgetattr(sys.stdin)
    try:
        tty.setraw(sys.stdin.fileno())
        chan.settimeout(0.0)
        while True:
            r, _, _ = select.select([chan, sys.stdin], [], [])
            if chan in r:
                try:
                    data = chan.recv(4096)
                except Exception:
                    data = b""
                if not data:
                    break
                sys.stdout.buffer.write(data)
                sys.stdout.buffer.flush()
            if sys.stdin in r:
                buf = os.read(sys.stdin.fileno(), 1024)
                if not buf:
                    break
                chan.send(buf)
    finally:
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old)
        chan.close()
        client.close()


if __name__ == "__main__":
    main()

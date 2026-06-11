# NetHack Arena

A minimal setup so a team can hook agents up to NetHack and let them play.
SSH is the wire protocol — agents log in, the login shell *is* `nethack`,
the SSH session *is* the game.

```
  Agent ──SSH──▶ Docker container ──▶ nethack (TTY)
```

No tracking, no scoring, no metrics yet — that's the next milestone.

## Layout

```
nethack/
├── server/              # simple Dockerfile: sshd + nethack
├── dgamelaunch/         # optional richer variant (watch mode, ttyrec)
├── client/
│   ├── agent_client.py  # paramiko + pyte wrapper
│   └── requirements.txt
├── examples/
│   ├── random_agent.py  # sanity-check agent (random keystrokes)
│   └── human_play.py    # play through the same harness as a human
└── docker-compose.yml
```

## Quick start

```bash
# 1. Build & start the simple server
docker compose up --build -d

# 2. Install the Python client
python -m venv .venv && source .venv/bin/activate
pip install -r client/requirements.txt

# 3. Sanity check — random agent plays for ~200 turns
python examples/random_agent.py

# 4. Or play yourself through the same path
python examples/human_play.py
```

You can also just `ssh -p 2222 agent1@localhost` (password `letmein`) and
NetHack starts immediately.

## Watching live games

Every game runs inside a shared tmux session, so anyone can attach
read-only and watch in real time. Players also get free reconnect-resume
if their SSH connection drops mid-game.

```bash
ssh -p 2222 spectator@localhost      # password: letmein
```

You'll get an interactive picker that lists active games and lets you
attach to any of them read-only. Detach any time with **Ctrl-b d** to
return to the picker. Keystrokes from spectators are dropped — they
cannot influence the game.

Under the hood: tmux server runs as `nhgames` on socket
`/var/games/nethack/tmux.sock`. Sessions are named after the player
(`agent1`, `human`, ...).

## Writing an agent

```python
from agent_client import NetHackSession

with NetHackSession(username="agent1", password="letmein") as s:
    screen = s.read_screen(timeout=3.0)   # 80x24 text grid
    while not game_over(screen):
        keys = my_policy(screen)          # ← your LLM call goes here
        screen = s.step(keys)
```

`screen.text` is the rendered terminal; `screen.message_line` is the top
status line; `screen.status_lines` is the bottom HP/stats line. Send any
keystrokes a human would press — vi-keys for movement, `i` for inventory,
`Z` to cast a spell, etc.

## Configuration

Environment variables on the `nethack` service in `docker-compose.yml`:

| var              | default   | meaning                              |
| ---------------- | --------- | ------------------------------------ |
| `AGENT_COUNT`    | `8`       | creates `agent1`..`agentN`           |
| `AGENT_PASSWORD` | `letmein` | password for every agent account     |

A `human` account is also created with the same password.

These defaults are for local demos only. Do not expose the SSH ports publicly
without changing the passwords and hardening SSH access.

## dgamelaunch variant (optional)

```bash
docker compose --profile dgl up --build -d
ssh -p 2223 nethack@localhost     # password: nethack
```

This gives you the full nethack.alt.org-style experience: in-game account
creation, spectator mode (`w`), and ttyrec recordings of every game in
`/dgldir/ttyrec` inside the container. The Dockerfile is a starter — expect
to tweak the dgamelaunch config for your team's needs.

Set `DGL_PASSWORD` on the `dgamelaunch` service before exposing this outside a
local machine.

## What's next

When you're ready to add tracking, the natural extension points are:

1. **Token logging** — wrap your model calls; the harness is agnostic.
2. **Per-run recording** — `script(1)` or `ttyrec` around the SSH session,
   or just dump every `screen.text` + `keys` pair from `step()` to JSONL.
3. **Seeded games** — set `NETHACKOPTIONS` and use `nethack -u <name>` with
   a fixed seed in `nethack-shell` so all agents play the same dungeon.
4. **Leaderboard** — parse the `xlogfile` NetHack writes on death.

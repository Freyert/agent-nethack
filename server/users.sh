#!/bin/sh
# Create agent1..agentN (nethack-shell), plus a spectator account.
set -eu
COUNT="${1:-8}"
PASSWORD="${2:-letmein}"

i=1
while [ "$i" -le "$COUNT" ]; do
    user="agent${i}"
    if ! id "$user" >/dev/null 2>&1; then
        useradd -m -s /usr/local/bin/nethack-shell -G nhplayers "$user"
        echo "${user}:${PASSWORD}" | chpasswd
    fi
    i=$((i + 1))
done

if ! id human >/dev/null 2>&1; then
    useradd -m -s /usr/local/bin/nethack-shell -G nhplayers human
    echo "human:${PASSWORD}" | chpasswd
fi

if ! id spectator >/dev/null 2>&1; then
    useradd -m -s /usr/local/bin/nh-spectate spectator
    echo "spectator:${PASSWORD}" | chpasswd
fi

#!/bin/sh
set -eu

# Persist host keys across container rebuilds (volume mounted at
# /etc/ssh/keys). On first run we generate them there; on subsequent
# runs we copy them back into /etc/ssh.
KEYDIR=/etc/ssh/keys
mkdir -p "$KEYDIR"
if [ -z "$(ls -A "$KEYDIR" 2>/dev/null)" ]; then
    ssh-keygen -A
    cp /etc/ssh/ssh_host_*_key* "$KEYDIR/"
else
    cp "$KEYDIR"/ssh_host_*_key* /etc/ssh/
    chmod 600 /etc/ssh/ssh_host_*_key
    chmod 644 /etc/ssh/ssh_host_*_key.pub
fi

# Provision agent accounts. Override count/password via env.
AGENT_COUNT="${AGENT_COUNT:-8}"
AGENT_PASSWORD="${AGENT_PASSWORD:-letmein}"
/usr/local/bin/users.sh "$AGENT_COUNT" "$AGENT_PASSWORD"

echo "nethack-arena: ready. ${AGENT_COUNT} agent accounts (agent1..agent${AGENT_COUNT})."
echo "nethack-arena: password configured via AGENT_PASSWORD."
exec /usr/sbin/sshd -D -e

FROM debian:bookworm-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
        nethack-console \
        openssh-server \
        tmux \
        sudo \
        ca-certificates \
        tini \
    && rm -rf /var/lib/apt/lists/*

# Shared tmux server runs as `nhgames`. Players sudo into it.
# nhgames needs a real shell (sudo invokes it) and membership in the
# `games` group so nethack can write its record/save files.
RUN useradd -r -m -d /var/games/nethack -s /bin/sh -G games nhgames \
    && groupadd nhplayers \
    && mkdir -p /var/games/nethack \
    && chown nhgames:nhgames /var/games/nethack \
    && chmod 0755 /var/games/nethack

# Wrappers + sudo rules.
COPY nethack-shell /usr/local/bin/nethack-shell
COPY nh-play       /usr/local/bin/nh-play
COPY nh-spectate   /usr/local/bin/nh-spectate
COPY sudoers-nethack /etc/sudoers.d/nethack
RUN chmod 0755 /usr/local/bin/nethack-shell \
               /usr/local/bin/nh-play \
               /usr/local/bin/nh-spectate \
    && chmod 0440 /etc/sudoers.d/nethack \
    && echo /usr/local/bin/nethack-shell >> /etc/shells \
    && echo /usr/local/bin/nh-spectate  >> /etc/shells

RUN mkdir -p /var/run/sshd \
    && sed -i 's/^#\?PermitRootLogin.*/PermitRootLogin no/' /etc/ssh/sshd_config \
    && sed -i 's/^#\?PasswordAuthentication.*/PasswordAuthentication yes/' /etc/ssh/sshd_config \
    && sed -i 's/^#\?PermitEmptyPasswords.*/PermitEmptyPasswords no/' /etc/ssh/sshd_config

COPY entrypoint.sh /entrypoint.sh
COPY users.sh /usr/local/bin/users.sh
RUN chmod +x /entrypoint.sh /usr/local/bin/users.sh

EXPOSE 22
ENTRYPOINT ["/usr/bin/tini", "--", "/entrypoint.sh"]

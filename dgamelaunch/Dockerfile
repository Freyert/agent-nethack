# dgamelaunch variant
#
# This is a STARTER TEMPLATE for the full dgamelaunch experience
# (account self-service, watch-mode, ttyrec recording). It builds
# dgamelaunch from source against the maintained paxed/dgamelaunch fork.
#
# The simple `server/` setup is the recommended starting point. Use this
# variant when you want:
#   - Spectators ('w' to watch a live game)
#   - Automatic ttyrec recordings of every game
#   - In-band account creation (so teams can self-register agents)
#
# Build:    docker compose --profile dgl build
# Run:      docker compose --profile dgl up
# Connect:  ssh -p 2223 nethack@localhost   (then register via the menu)
#
# NOTE: dgamelaunch's chroot/setuid model is finicky. Expect to iterate
# on this Dockerfile for your environment. It is intentionally kept
# minimal here so you can extend it.

FROM debian:bookworm-slim AS build

RUN apt-get update && apt-get install -y --no-install-recommends \
        build-essential git autoconf \
        libsqlite3-dev libncursesw5-dev \
        flex bison \
        ca-certificates \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /src
RUN git clone --depth 1 https://github.com/paxed/dgamelaunch.git
WORKDIR /src/dgamelaunch
RUN ./autogen.sh --enable-sqlite --with-sqlite-db=/dgldir/dgamelaunch.db \
    && make

FROM debian:bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends \
        nethack-console \
        openssh-server \
        libsqlite3-0 libncursesw6 \
        ca-certificates tini \
    && rm -rf /var/lib/apt/lists/*

COPY --from=build /src/dgamelaunch/dgamelaunch /usr/local/bin/dgamelaunch
COPY --from=build /src/dgamelaunch/ee /usr/local/bin/ee
COPY --from=build /src/dgamelaunch/virus /usr/local/bin/virus

# Minimal config — copy the example and adapt for your team.
# See https://github.com/paxed/dgamelaunch/blob/master/examples for refs.
RUN mkdir -p /etc/dgamelaunch /dgldir/inprogress-nethack \
             /dgldir/userdata /dgldir/ttyrec

# Run dgamelaunch as the login shell of a single SSH user. The menu
# inside dgamelaunch handles per-player accounts.
RUN useradd -m -s /usr/local/bin/dgamelaunch nethack \
    && echo /usr/local/bin/dgamelaunch >> /etc/shells

RUN sed -i 's/^#\?PermitRootLogin.*/PermitRootLogin no/' /etc/ssh/sshd_config \
    && sed -i 's/^#\?PasswordAuthentication.*/PasswordAuthentication yes/' /etc/ssh/sshd_config

COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

EXPOSE 22
ENTRYPOINT ["/usr/bin/tini", "--", "/entrypoint.sh"]

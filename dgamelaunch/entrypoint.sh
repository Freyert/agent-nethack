#!/bin/sh
set -eu

DGL_PASSWORD="${DGL_PASSWORD:-nethack}"
echo "nethack:${DGL_PASSWORD}" | chpasswd

ssh-keygen -A
echo "dgamelaunch: ready. SSH user 'nethack'; password configured via DGL_PASSWORD."
exec /usr/sbin/sshd -D -e

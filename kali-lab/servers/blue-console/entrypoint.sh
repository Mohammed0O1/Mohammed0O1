#!/bin/bash
echo "blue:${STUDENT_PASSWORD:?}" | chpasswd
chown blue:blue /home/blue/work
exec /usr/sbin/sshd -D -e

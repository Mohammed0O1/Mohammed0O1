#!/bin/bash
set -e
echo "student:${STUDENT_PASSWORD:?STUDENT_PASSWORD is required}" | chpasswd
chown student:student /home/student/work
exec /usr/sbin/sshd -D -e

#!/bin/bash
set -e
echo "student:${STUDENT_PASSWORD:?STUDENT_PASSWORD is required}" | chpasswd
chown student:student /home/student/work
# المستوى 2: Kali على شبكة المهاجم وتصل للأهداف عبر الجدار الناري
if [ -n "${LAB_ROUTE:-}" ]; then ip route replace ${LAB_ROUTE} || true; fi
exec /usr/sbin/sshd -D -e

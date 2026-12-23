#!/bin/bash
echo "blue:${STUDENT_PASSWORD:?}" | chpasswd
rsyslogd
apachectl start
# ملاحظة: fail2ban مثبّت لكن غير مفعّل — مهمة الفريق الأزرق تفعيله وضبطه
exec /usr/sbin/sshd -D -e

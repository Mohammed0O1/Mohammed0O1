#!/bin/bash
# تحقق من سلامة المستوى: LEVEL=1 ./scripts/check-lab.sh
L=${LEVEL:-1}
ok(){ echo "[OK]   $1"; }; bad(){ echo "[FAIL] $1"; }
chk(){ docker exec "$1" ping -c1 -W2 "$2" >/dev/null 2>&1 && ok "$3 ($2)" || bad "$3 ($2)"; }
if [ "$L" = 1 ]; then
  for t in "dvwa 10.10.10.21" "juiceshop 10.10.10.22" "metasploitable 10.10.10.23" "blue-server 10.10.10.30"; do set -- $t; chk l1-kali $2 "$1"; done
  docker exec l1-dvwa sh -c 'timeout 3 bash -c "echo > /dev/tcp/1.1.1.1/53"' 2>/dev/null && echo "[WARN] الهدف يصل للإنترنت!" || ok "العزل: الأهداف لا تصل للإنترنت"
else
  chk l2-kali 10.20.0.254 "firewall"; chk l2-kali 10.20.10.20 "web (DMZ)"
  # يجب أن يُحجب الوصول المباشر من المهاجم إلى الشبكة الداخلية (TCP)
  docker exec l2-kali timeout 3 bash -c 'echo > /dev/tcp/10.20.20.30/3306' 2>/dev/null && bad "المهاجم يصل لـ DB مباشرة (يجب الحجب)" || ok "الجدار الناري يحجب attack → internal"
  docker exec l2-sensor pgrep -f suricata >/dev/null && ok "Suricata يعمل" || bad "Suricata لا يعمل"
  docker exec l2-web sh -c 'timeout 3 bash -c "echo > /dev/tcp/1.1.1.1/53"' 2>/dev/null && echo "[WARN] الهدف يصل للإنترنت!" || ok "العزل عن الإنترنت"
fi

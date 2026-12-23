#!/bin/bash
# قواعد الكشف في مجلد قابل للتعديل من الفريق الأزرق: /etc/suricata/lab/local.rules
mkdir -p /etc/suricata/lab /var/log/suricata
[ -f /etc/suricata/lab/local.rules ] || cp /opt/local.rules /etc/suricata/lab/local.rules
# تحقّق من صحة القواعد قبل التشغيل؛ إن كانت معطوبة (خطأ في قاعدة) ارجع للنسخة الأساسية الصالحة
# حتى لا تتعطّل عين الكشف بالكامل بسبب خطأ واحد في قاعدة أضافها الفريق الأزرق.
if ! suricata -T -c /etc/suricata/suricata.yaml -S /etc/suricata/lab/local.rules >/dev/null 2>&1; then
  echo "[sensor] قواعد local.rules معطوبة — الرجوع للنسخة الأساسية الصالحة" >&2
  cp /opt/local.rules /etc/suricata/lab/local.rules
fi
IFACES=$(ip -o link show | awk -F': ' '{print $2}' | cut -d@ -f1 | grep -v '^lo$')
ARGS=""; for i in $IFACES; do ARGS="$ARGS -i $i"; done
exec suricata -c /etc/suricata/suricata.yaml -S /etc/suricata/lab/local.rules -l /var/log/suricata -k none $ARGS

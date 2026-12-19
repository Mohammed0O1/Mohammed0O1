#!/bin/bash
R=/fw/rules.sh
[ -f "$R" ] || cp /opt/default-rules.sh "$R"
last=""
while true; do
  cur=$(md5sum "$R" | cut -d' ' -f1)
  if [ "$cur" != "$last" ]; then
    if bash "$R" 2>>/fw/apply.log; then echo "$(date -Is) applied" >> /fw/apply.log; else echo "$(date -Is) FAILED" >> /fw/apply.log; fi
    last=$cur
  fi
  sleep 2
done

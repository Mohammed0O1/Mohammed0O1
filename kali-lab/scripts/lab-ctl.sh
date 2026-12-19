#!/bin/bash
# أداة سطر أوامر مختصرة للمتحكّم. مثال:
#   LAB_URL=http://localhost:8080 LAB_TOKEN=... ./scripts/lab-ctl.sh state
#   ... ./scripts/lab-ctl.sh action fw_block '{"key":"dmz_db"}'
U=${LAB_URL:-http://localhost:8080}; T=${LAB_TOKEN:?set LAB_TOKEN}
case "$1" in
  state|actions|whoami) curl -fsS -H "X-Lab-Token: $T" "$U/api/$1";;
  escalate) curl -fsS -X POST -H "X-Lab-Token: $T" "$U/api/escalate";;
  action) curl -fsS -X POST -H "X-Lab-Token: $T" -H 'Content-Type: application/json' -d "{\"type\":\"$2\",\"args\":${3:-null}}" "$U/api/action";;
  *) echo "usage: lab-ctl.sh {state|actions|whoami|escalate|action <type> <json-args>}"; exit 1;;
esac
echo

#!/usr/bin/env python3
"""للفريق الأزرق: يلخّص تنبيهات Suricata (eve.json) ويربطها بتقنيات MITRE ATT&CK.
مثال: python3 eve_alerts.py /var/log/suricata/eve.json"""
import argparse, json
from collections import Counter

ATTACK = {  # sid -> تقنية ATT&CK
    1000001: "T1046 Network Service Discovery", 1000002: "T1190 Exploit Public-Facing App (SQLi)",
    1000003: "T1595 Active Scanning", 1000004: "T1190 Exploit Public-Facing App (sqlmap)",
    1000005: "T1059 Command Interpreter (injection)", 1000006: "T1021 Remote Services (DB pivot)",
    1000007: "T1021.002 SMB/Admin Shares",
}

def load_alerts(path):
    with open(path, errors="replace") as f:
        for line in f:
            try: e = json.loads(line)
            except json.JSONDecodeError: continue
            if e.get("event_type") == "alert": yield e

def main():
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument("eve")
    a = ap.parse_args()
    by_sig, by_src, first = Counter(), Counter(), {}
    for e in load_alerts(a.eve):
        al = e["alert"]; sid = al["signature_id"]
        by_sig[(sid, al["signature"])] += 1; by_src[e.get("src_ip")] += 1
        first.setdefault(sid, e["timestamp"])
    print("== التنبيهات حسب التوقيع ==")
    for (sid, sig), n in by_sig.most_common():
        print(f"{n:5d}  {sig:45s} | {ATTACK.get(sid,'-'):45s} | أول ظهور {first[sid]}")
    print("\n== أكثر المصادر نشاطاً ==")
    for ip, n in by_src.most_common(5): print(f"{n:5d}  {ip}")

if __name__ == "__main__":
    main()

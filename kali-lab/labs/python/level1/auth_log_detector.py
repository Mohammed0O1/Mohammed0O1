#!/usr/bin/env python3
"""للفريق الأزرق: يكتشف محاولات تخمين SSH من /var/log/auth.log.
مثال: python3 auth_log_detector.py /var/log/auth.log --threshold 5"""
import argparse, re
from collections import Counter

FAILED = re.compile(r"Failed password for (?:invalid user )?(\S+) from (\d+\.\d+\.\d+\.\d+)")
ACCEPT = re.compile(r"Accepted password for (\S+) from (\d+\.\d+\.\d+\.\d+)")

def analyze(lines, threshold):
    fails, accepts = Counter(), []
    for ln in lines:
        if m := FAILED.search(ln): fails[m.group(2)] += 1
        elif m := ACCEPT.search(ln): accepts.append((m.group(1), m.group(2)))
    suspects = {ip: n for ip, n in fails.items() if n >= threshold}
    # نجاح بعد فشل كثير من نفس العنوان = اختراق محتمل
    breached = [(u, ip) for u, ip in accepts if ip in suspects]
    return suspects, breached

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("log"); ap.add_argument("--threshold", type=int, default=5)
    a = ap.parse_args()
    with open(a.log, errors="replace") as f:
        suspects, breached = analyze(f, a.threshold)
    for ip, n in sorted(suspects.items(), key=lambda x: -x[1]):
        print(f"[!] {ip}: {n} محاولة فاشلة -> iptables -A INPUT -s {ip} -j DROP")
    for u, ip in breached:
        print(f"[!!!] دخول ناجح للمستخدم {u} من {ip} بعد تخمين — اعتبر الحساب مخترقاً")
    if not suspects: print("لا توجد مؤشرات.")

if __name__ == "__main__":
    main()

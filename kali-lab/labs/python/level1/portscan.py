#!/usr/bin/env python3
"""ماسح منافذ TCP بسيط (متعدد الخيوط). للاستخدام داخل نطاق المختبر فقط.
مثال: python3 portscan.py 10.10.10.30 -p 1-1024"""
import argparse, ipaddress, socket
from concurrent.futures import ThreadPoolExecutor

LAB_NETS = [ipaddress.ip_network(n) for n in ("10.10.10.0/24", "10.20.0.0/16")]

def in_scope(host: str) -> bool:
    ip = ipaddress.ip_address(socket.gethostbyname(host))
    return any(ip in n for n in LAB_NETS)

def probe(host, port, timeout):
    with socket.socket() as s:
        s.settimeout(timeout)
        return port if s.connect_ex((host, port)) == 0 else None

def parse_ports(spec):
    a, _, b = spec.partition("-")
    return range(int(a), int(b or a) + 1)

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("host"); ap.add_argument("-p", default="1-1024")
    ap.add_argument("-t", type=float, default=0.5); ap.add_argument("-w", type=int, default=100)
    a = ap.parse_args()
    if not in_scope(a.host):
        raise SystemExit("خارج نطاق المختبر — تم الإيقاف.")
    with ThreadPoolExecutor(a.w) as ex:
        for port in filter(None, ex.map(lambda p: probe(a.host, p, a.t), parse_ports(a.p))):
            try: svc = socket.getservbyport(port)
            except OSError: svc = "?"
            print(f"{port}/tcp open {svc}")

if __name__ == "__main__":
    main()

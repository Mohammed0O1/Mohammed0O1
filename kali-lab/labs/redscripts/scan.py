#!/usr/bin/env python3
"""مسح استطلاعي سريع على هدف DMZ (web) داخل النطاق — يُطلق تنبيه Suricata «LAB Port scan».
الشبكة الداخلية (db/files) يحجبها الجدار الناري من المهاجم، فنمسح web فقط حتى لا يتعلّق nmap."""
import subprocess

TARGET = "10.20.10.20"  # web في DMZ
print("== استطلاع " + TARGET)
# -sS مسح SYN · -Pn بلا فحص حياة (ICMP قد يكون محجوباً) · حدود زمنية تُبقيه تحت مهلة المتحكّم
subprocess.run([
    "nmap", "-sS", "-T4", "-Pn",
    "--top-ports", "200",
    "--max-retries", "1",
    "--host-timeout", "8s",
    TARGET,
])
print("== انتهى الاستطلاع")

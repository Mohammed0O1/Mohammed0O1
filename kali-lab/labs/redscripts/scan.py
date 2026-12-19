#!/usr/bin/env python3
"""مسح سريع للأهداف داخل النطاق (نموذج يشغّله المتحكّم)."""
import subprocess, sys
TARGETS = ["10.20.10.20", "10.20.20.30", "10.20.20.40"]
for t in TARGETS:
    print("== " + t)
    subprocess.run(["nmap", "-sS", "-T4", "--top-ports", "50", t])

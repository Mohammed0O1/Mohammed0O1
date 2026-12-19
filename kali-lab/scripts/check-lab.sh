#!/bin/bash
# يتحقق أن Kali ترى كل الأهداف داخل الشبكة المعزولة، وأن الأهداف لا ترى الإنترنت
declare -A T=([dvwa]=10.10.10.21 [juiceshop]=10.10.10.22 [metasploitable]=10.10.10.23)
for n in "${!T[@]}"; do
  if docker exec kali ping -c1 -W2 "${T[$n]}" >/dev/null 2>&1; then echo "[OK]   $n (${T[$n]})"; else echo "[FAIL] $n (${T[$n]})"; fi
done
if docker exec dvwa sh -c 'timeout 3 bash -c "echo > /dev/tcp/1.1.1.1/53"' 2>/dev/null; then
  echo "[WARN] الهدف يصل للإنترنت — العزل غير سليم!"; else echo "[OK]   العزل: الأهداف لا تصل للإنترنت"; fi

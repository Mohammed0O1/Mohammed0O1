#!/usr/bin/env bash
# تحقّق تلقائي من المختبر على الخادم الحقيقي. الاستخدام:
#   make verify              # المستوى 2 (افتراضي)
#   make verify LEVEL=1
#   SKIP_UP=1 make verify    # لا تبنِ/تشغّل، افحص الحالة الحالية فقط
set -uo pipefail
cd "$(dirname "$0")/.."

LEVEL="${LEVEL:-2}"
DC="docker compose -f levels/level${LEVEL}/docker-compose.yml --env-file .env"
PASS=0; FAIL=0; WARN=0
if [ -t 1 ]; then G=$'\e[32m'; R=$'\e[31m'; Y=$'\e[33m'; B=$'\e[1m'; N=$'\e[0m'; else G=; R=; Y=; B=; N=; fi

say(){ printf '%s\n' "$*"; }
pass(){ PASS=$((PASS+1)); say "  ${G}[نجح]${N} $1"; }
fail(){ FAIL=$((FAIL+1)); say "  ${R}[فشل]${N} $1${2:+  — $2}"; }
warn(){ WARN=$((WARN+1)); say "  ${Y}[تنبيه]${N} $1${2:+  — $2}"; }
head(){ say ""; say "${B}== $1 ==${N}"; }
# check "الوصف" امر...  ← ينجح إذا رجع الأمر 0
check(){ local d="$1"; shift; if "$@" >/dev/null 2>&1; then pass "$d"; else fail "$d"; fi; }
dex(){ docker exec "$@"; }   # اختصار
running(){ docker ps --format '{{.Names}}' | grep -qx "$1"; }

# عناوين المستوى
if [ "$LEVEL" = 1 ]; then
  KALI=l1-kali; TARGETS="l1-dvwa:10.10.10.21 l1-juiceshop:10.10.10.22 l1-metasploitable:10.10.10.23 l1-blue-server:10.10.10.30"
  CTRS="l1-kali l1-blue-server l1-dvwa l1-juiceshop l1-metasploitable"; CTL=""
else
  KALI=l2-kali; TARGETS="l2-web:10.20.10.20 l2-db:10.20.20.30 l2-files:10.20.20.40"
  CTRS="l2-kali l2-firewall l2-sensor l2-web l2-db l2-files l2-controller l2-blue-console"
  CTL="l2-controller"
fi

say "${B}تحقّق مختبر Kali — المستوى ${LEVEL}${N}"

# 0) المتطلبات
head "المتطلبات"
check "Docker مثبّت" docker version
check "Docker Compose متاح" docker compose version
[ -f .env ] && pass "ملف .env موجود" || { cp .env.example .env && warn ".env غير موجود — نُسخ من .env.example (غيّر كلمة المرور)"; }
if [ "$LEVEL" = 2 ]; then
  [ -f servers/controller/tokens.json ] && pass "رموز المتحكّم موجودة" || fail "servers/controller/tokens.json مفقود" "cp servers/controller/tokens.example.json servers/controller/tokens.json ثم ضع رموزاً"
fi

# 1) التشغيل
head "التشغيل"
if [ "${SKIP_UP:-0}" = 1 ]; then
  warn "SKIP_UP=1 — تخطّي البناء/التشغيل، فحص الحالة الحالية"
else
  say "  بناء وتشغيل (قد يطول أول مرة)…"
  if $DC up -d --build >/tmp/lab-verify-up.log 2>&1; then pass "docker compose up"; else fail "docker compose up" "راجع /tmp/lab-verify-up.log"; fi
  printf "  انتظار جاهزية الحاويات"
  for i in $(seq 1 30); do
    up=$(docker ps --format '{{.Names}}' | grep -c -E "^($(echo $CTRS | tr ' ' '|'))$")
    printf "."; [ "$up" -ge "$(echo $CTRS | wc -w)" ] && break; sleep 3
  done; echo
fi

# 2) الحاويات تعمل
head "الحاويات"
for c in $CTRS; do
  if docker ps --format '{{.Names}}' | grep -qx "$c"; then pass "$c يعمل"; else fail "$c لا يعمل"; fi
done

# 3) الاتصال من Kali بالأهداف
head "الاتصال من Kali بالأهداف"
for t in $TARGETS; do
  name=${t%%:*}; ip=${t##*:}
  if dex $KALI ping -c1 -W2 "$ip" >/dev/null 2>&1; then pass "$KALI → $name ($ip)"; else
    if [ "$LEVEL" = 2 ]; then warn "$KALI → $name ($ip) لا يصل" "تأكد من ip_forward والمسارات على الخادم"; else fail "$KALI → $name ($ip) لا يصل"; fi
  fi
done

# 4) العزل عن الإنترنت (الأهداف يجب ألا تصل للخارج)
head "العزل عن الإنترنت"
iso_target=$([ "$LEVEL" = 1 ] && echo l1-dvwa || echo l2-web)
if ! running "$iso_target"; then warn "عزل $iso_target: الحاوية لا تعمل — تخطّي"
elif dex "$iso_target" sh -c 'timeout 3 sh -c "echo > /dev/tcp/1.1.1.1/53"' >/dev/null 2>&1; then
  fail "$iso_target معزول عن الإنترنت" "الهدف يصل للخارج — العزل غير سليم"
else pass "$iso_target لا يصل للإنترنت (معزول)"; fi

# 5) خاص بالمستوى 2: الجدار الناري والمستشعر
if [ "$LEVEL" = 2 ]; then
  head "الجدار الناري والتقسيم"
  check "ip_forward مفعّل على الجدار" sh -c 'docker exec l2-firewall sh -c "cat /proc/sys/net/ipv4/ip_forward" | grep -qx 1'
  check "سياسة FORWARD = DROP" sh -c 'docker exec l2-firewall iptables -S FORWARD | grep -q -- "-P FORWARD DROP"'
  # المهاجم لا يصل مباشرة للشبكة الداخلية (DB)
  if ! running l2-kali; then warn "حجب attack→internal: l2-kali لا يعمل — تخطّي"
  elif dex l2-kali sh -c 'timeout 3 sh -c "echo > /dev/tcp/10.20.20.30/3306"' >/dev/null 2>&1; then
    fail "الجدار يحجب attack→internal (DB:3306)" "المهاجم وصل مباشرة — يجب الحجب"
  else pass "الجدار يحجب attack→internal (DB:3306)"; fi

  head "المستشعر (Suricata)"
  check "Suricata يعمل في l2-sensor" docker exec l2-sensor pgrep -f suricata   # العملية تُسمّى Suricata-Main

  # 6) المتحكّم
  head "المتحكّم (API)"
  CTLPORT=$(grep -E '^L2_CTL=' .env 2>/dev/null | cut -d= -f2); CTLPORT=${CTLPORT:-8080}
  BASE="http://localhost:${CTLPORT}"
  printf "  انتظار جهوزية المتحكّم"
  for i in $(seq 1 30); do curl -fsS "$BASE/api/health" >/dev/null 2>&1 && break; printf "."; sleep 2; done; echo
  HEALTH=$(curl -fsS "$BASE/api/health" 2>/dev/null)
  if [ -n "$HEALTH" ]; then pass "صحة المتحكّم (/api/health)"; else fail "صحة المتحكّم (/api/health)" "تأكد أن المنفذ $CTLPORT منشور"; fi
  EXECMODE=$(printf '%s' "$HEALTH" | grep -qE '"execute":[[:space:]]*true' && echo 1 || echo 0)
  [ "$EXECMODE" = 1 ] && pass "المتحكّم في وضع التنفيذ الفعلي" || warn "المتحكّم في وضع تجريبي (LAB_EXECUTE=0)" "لن ينفّذ على الحاويات"
  check "اللوحة الحيّة تُخدَم (/live)" sh -c "curl -fsS \"$BASE/live\" | grep -q 'الأمن السيبراني'"
  check "الكونسول يُخدَم (/)" sh -c "curl -fsS \"$BASE/\" | grep -q 'متحكّم المختبر'"

  # رمز المدرّب من tokens.json (بلا jq)
  # ملاحظة: hed() دالة معرّفة أدناه تظلّل الأمر head، لذا نستخدم grep -m1 لأول تطابق
  ITOK=$(grep -m1 -oE '"[^"]+"[[:space:]]*:[[:space:]]*"instructor"' servers/controller/tokens.json 2>/dev/null | sed -E 's/^"([^"]+)".*/\1/')
  if [ -z "$ITOK" ]; then warn "لم يُعثر على رمز instructor في tokens.json" "تخطّي فحوص الـ API المصادَق عليها"; else
    AUTH="-H X-Lab-Token:$ITOK"
    check "المصادقة: رفض بلا رمز (401)" sh -c "[ \$(curl -s -o /dev/null -w '%{http_code}' \"$BASE/api/state\") = 401 ]"
    st_ok=0; st_code=0   # /api/state يقرأ العقد عبر docker exec (~2ث)؛ أعِد المحاولة
    for _ in 1 2 3 4 5; do
      st_code=$(curl -s -o /tmp/lab-state.json -w '%{http_code}' $AUTH "$BASE/api/state" 2>/dev/null)
      grep -q '"inventory"' /tmp/lab-state.json 2>/dev/null && { st_ok=1; break; }
      sleep 2
    done
    [ "$st_ok" = 1 ] && pass "الجرد الحيّ (/api/state)" || fail "الجرد الحيّ (/api/state)" "HTTP=$st_code"
    # 7) اختبار تنفيذ فعلي: نقل IP لـ web ثم إرجاعه
    if [ "$EXECMODE" = 1 ]; then
      TMP=10.20.10.210
      # انتظر جهوزية l2-web للتنفيذ (قد تكون أُعيد إنشاؤها للتوّ)
      for _ in $(seq 1 15); do dex l2-web ip -o addr show eth0 >/dev/null 2>&1 && break; sleep 1; done
      moved=0
      for _ in 1 2 3 4 5 6; do  # أعِد الإرسال نفسه — المتحكّم قد يكون بارداً بعد الإقلاع
        curl -fsS $AUTH -X POST -H 'Content-Type: application/json' -d "{\"type\":\"move_target\",\"args\":{\"node\":\"web\",\"ip\":\"$TMP\"}}" "$BASE/api/action" >/dev/null 2>&1
        sleep 1
        if dex l2-web ip -4 -o addr show eth0 2>/dev/null | grep -q "$TMP"; then moved=1; break; fi
      done
      [ "$moved" = 1 ] && pass "تنفيذ فعلي: نقل IP لـ web غيّر الحاوية" || fail "تنفيذ فعلي: نقل IP لم ينعكس على الحاوية"
      # إرجاع العنوان الأصلي
      dex l2-web sh -c 'ip -4 addr flush dev eth0; ip addr add 10.20.10.20/24 brd + dev eth0' >/dev/null 2>&1 && pass "أُرجع IP الأصلي لـ web" || warn "تعذّر إرجاع IP الأصلي لـ web" "أعد التشغيل: make reset LEVEL=2"
    else
      warn "تخطّي اختبار التنفيذ الفعلي (وضع تجريبي)"
    fi
  fi
fi

# الخلاصة
say ""
say "${B}== الخلاصة ==${N}"
say "  ${G}نجح: $PASS${N}   ${R}فشل: $FAIL${N}   ${Y}تنبيهات: $WARN${N}"
if [ "$FAIL" -eq 0 ]; then say "  ${G}المختبر جاهز.${N}"; exit 0; else say "  ${R}توجد إخفاقات — راجعها أعلاه.${N}"; exit 1; fi

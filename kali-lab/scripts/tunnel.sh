#!/usr/bin/env bash
# نفق عام آمن للوحة المختبر — للتدريب الافتراضي عن بُعد.
# يعطي رابطاً https://....trycloudflare.com يفتح من أي شبكة (بيت الطالب/5G)
# دون كشف شبكتك ودون أي إعداد في الراوتر. الاستخدام:
#   make tunnel            # يفتح نفقاً إلى لوحة المستوى 2
#   ./scripts/tunnel.sh
# أوقفه بـ Ctrl+C بعد انتهاء الحصّة.
set -uo pipefail
cd "$(dirname "$0")/.."

# --- المنفذ الذي يُنشر عليه المتحكّم (من .env أو الافتراضي 8080) ---
PORT="8080"
if [ -f .env ]; then
  v=$(grep -E '^L2_CTL=' .env | tail -1 | cut -d= -f2- | tr -d '"'"'"' ' || true)
  [ -n "${v:-}" ] && PORT="$v"
fi

# --- تأكّد أن اللوحة تعمل قبل فتح النفق ---
if ! curl -fsS "http://localhost:${PORT}/api/health" >/dev/null 2>&1; then
  echo "✗ اللوحة لا تستجيب على المنفذ ${PORT}." >&2
  echo "  شغّل المختبر أولاً:  make up LEVEL=2" >&2
  exit 1
fi
echo "✓ اللوحة تعمل على المنفذ ${PORT}" >&2

# --- ثبّت cloudflared إن لم يكن موجوداً ---
if ! command -v cloudflared >/dev/null 2>&1; then
  echo "» تنصيب cloudflared (مرّة واحدة) ..." >&2
  arch=$(dpkg --print-architecture 2>/dev/null || echo amd64)
  tmp=$(mktemp -d)
  if curl -fL --retry 4 --retry-delay 2 -o "$tmp/cloudflared.deb" \
      "https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-${arch}.deb"; then
    sudo dpkg -i "$tmp/cloudflared.deb" 2>/dev/null || sudo apt-get -f install -y
  else
    echo "✗ تعذّر تنزيل cloudflared. تحقّق من الإنترنت أو ثبّته يدوياً." >&2
    rm -rf "$tmp"; exit 1
  fi
  rm -rf "$tmp"
fi
echo "✓ cloudflared: $(cloudflared --version 2>/dev/null | head -1)" >&2

cat >&2 <<'NOTE'

────────────────────────────────────────────────────────────
  انتظر ظهور صندوق فيه رابط مثل:
      https://XXXX-XXXX.trycloudflare.com
  ثم شارك مع المتدرّبين الرابط مُضافاً إليه /live :
      https://XXXX-XXXX.trycloudflare.com/live
  • الرابط يفتح من أي شبكة في العالم.
  • لإيقاف النفق بعد الحصّة: اضغط Ctrl+C.
  • ملاحظة: الرابط يتغيّر في كل تشغيل (نفق سريع مجاني).
────────────────────────────────────────────────────────────

NOTE

exec cloudflared tunnel --no-autoupdate --url "http://localhost:${PORT}"

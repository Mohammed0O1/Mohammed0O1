#!/usr/bin/env bash
# يُنشئ أرشيف المصدر الكامل للمختبر (بدون أسرار) للتوزيع/النسخ الاحتياطي.
# الاستخدام:  ./scripts/pack-source.sh  [اسم-الملف.tar.gz]
set -euo pipefail
cd "$(dirname "$0")/.."
OUT="${1:-kali-lab-source.tar.gz}"
tar --exclude='.git' --exclude='.env' --exclude='*/tokens.json' \
    --exclude='__pycache__' --exclude='*.pyc' --exclude='*.tar.gz' \
    -czf "$OUT" -C .. "$(basename "$PWD")"
echo "✓ أُنشئ: $OUT"
echo "  يحوي كل الأكواد والوثائق، بدون .env ولا tokens.json (الأسرار)."

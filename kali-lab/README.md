# مختبر Kali: محاكاة الفريق الأحمر والأزرق

| المستوى | الوصف | التشغيل | الدليل |
|---|---|---|---|
| 1 مبتدئ | شبكة مسطحة، الأزرق يحمي خادماً | `make up LEVEL=1` | [level1](docs/level1.md) |
| 2 متقدم | DMZ + شبكة داخلية + جدار ناري + Suricata | `make up LEVEL=2` | [level2](docs/level2.md) |
| 3 محترف | خادم منفصل (قيد التخطيط) | — | [workflow](docs/WORKFLOW.md) |

```bash
cp .env.example .env     # غيّر كلمة المرور أولاً
make up LEVEL=1          # أو 2
make status LEVEL=1
make reset LEVEL=1       # تنظيف بين الجلسات
```
المتطلبات: Docker + Compose. المستوى 1: 8GB RAM، المستوى 2: 16GB. الأهداف معزولة عن الإنترنت (`internal`).
قبل الجلسة الأولى: [الميثاق](docs/charter.md) · المسار الكامل: [WORKFLOW](docs/WORKFLOW.md)

> للاستخدام التعليمي داخل هذا المختبر فقط.

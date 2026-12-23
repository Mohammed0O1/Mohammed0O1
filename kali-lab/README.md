# مختبر Kali: محاكاة الفريق الأحمر والأزرق

| المستوى | الوصف | التشغيل | الدليل |
|---|---|---|---|
| 1 مبتدئ | شبكة مسطحة، الأزرق يحمي خادماً | `make up LEVEL=1` | [level1](docs/level1.md) |
| 2 تمهيدي (وسيط) | DMZ + شبكة داخلية + جدار ناري + Suricata | `make up LEVEL=2` | [level2](docs/level2.md) |
| 3 متقدم | **جهاز منفصل أقوى**، سيناريو معقّد (قيد التصميم) | — | [workflow](docs/WORKFLOW.md) |

**توزيع الأجهزة:** الجهاز 1 = المستويان 1 و2 (التمهيديان). الجهاز 2 = المستوى المتقدم.

```bash
cp .env.example .env     # غيّر كلمة المرور أولاً
make up LEVEL=1          # أو 2
make status LEVEL=1
make reset LEVEL=1       # تنظيف بين الجلسات
```
**دليل التنصيب والتشغيل الكامل للجهاز الأول (خطوة بخطوة):** [docs/INSTALL.md](docs/INSTALL.md)
**تشغيله على VMware (تجربة حقيقية + لقطات):** [docs/VMWARE.md](docs/VMWARE.md)
**التدريب الافتراضي عن بُعد (وصول من أي شبكة عبر نفق آمن):** [docs/REMOTE.md](docs/REMOTE.md) — `make tunnel`

المتطلبات: Docker + Compose. المستوى 1: 8GB RAM، المستوى 2: 16GB. الأهداف معزولة عن الإنترنت (`internal`).
المتحكّم الحقيقي: [docs/controller.md](docs/controller.md) — الكونسول على `:8080/` واللوحة الحيّة على `:8080/live`.
تجربة اللوحة الافتراضية: افتح `dashboard/index.html` في المتصفح (بيانات محاكاة).
**سيناريو هجوم/دفاع كامل (أدوار + مراحل + توقيت ٤٥د→٦س):** [docs/scenario-l2.md](docs/scenario-l2.md)
قبل الجلسة الأولى: [الميثاق](docs/charter.md) · المسار الكامل: [WORKFLOW](docs/WORKFLOW.md)

تقرير التحقق الافتراضي: [docs/VERIFY.md](docs/VERIFY.md)

> للاستخدام التعليمي داخل هذا المختبر فقط.

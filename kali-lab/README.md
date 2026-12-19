# مختبر Kali Linux التعليمي

مختبر معزول للتدرّب على أدوات Kali داخل أهداف ضعيفة مقصودة.

```
الطالب ──SSH:2222──► kali (10.10.10.10) ──► dvwa .21 | juiceshop .22 | metasploitable .23
                         lab-net: معزولة عن الإنترنت
```

## تشغيل سريع
```bash
cp .env.example .env     # غيّر كلمة المرور
make up                  # بناء وتشغيل
make status              # تحقق
make shell               # دخول Kali (للمدرّب)
make reset               # تنظيف بين الجلسات
```
المتطلبات: Docker + Docker Compose، 8GB RAM، 20GB قرص.

**المسار الكامل (أحمر/أزرق، 3 مستويات):** [docs/WORKFLOW.md](docs/WORKFLOW.md)

> للاستخدام التعليمي داخل هذا المختبر فقط.

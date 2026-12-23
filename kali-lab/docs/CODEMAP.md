# فهرس الأكواد — خارطة المصدر

كل ملفات المختبر وما يفعله كلٌّ منها (~2234 سطراً). المصدر الكامل في المستودع، ونسخة
مؤرشفة قابلة للتنزيل تُنتَج بـ `scripts/pack-source.sh`.

## التنظيم العام
```
kali-lab/
├── Makefile              أوامر التشغيل (up/down/reset/verify/tunnel/shell/logs/status)
├── README.md             المدخل والجدول
├── .env.example          إعدادات (منافذ، LAB_EXECUTE) — انسخه إلى .env
├── levels/               ملفات docker-compose لكل مستوى
├── servers/              صور الخوادم (المتحكّم، الجدار، الاستشعار، الأهداف)
├── dashboard/            اللوحة الحيّة (واجهة الطلاب)
├── kali/                 صورة المهاجم (Kali)
├── labs/                 سكربتات بايثون التعليمية (هجوم + كشف)
├── scripts/              أدوات التشغيل والفحص
└── docs/                 كل الوثائق
```

## المتحكّم (قلب المختبر) — `servers/controller/`
| الملف | الوظيفة |
|---|---|
| `app.py` | خادم HTTP (stdlib)، التوجيه، المصادقة بالرموز، نقاط `/api/*`، يخدم `/` و`/live` |
| `actions.py` | تعريف الأدوار + allowlist الأفعال + منطق التنفيذ (docker exec آمن) |
| `console.html` | كونسول المدرّب (إدخال الرمز + التحكّم الكامل) |
| `tokens.example.json` | قالب الرموز (انسخه إلى `tokens.json` وغيّر القيم) |
| `Dockerfile` | بناء صورة المتحكّم |

## اللوحة الحيّة — `dashboard/`
| الملف | الوظيفة |
|---|---|
| `index.html` | واجهة RTL كاملة: وضع محاكاة + وضع حيّ، لوحات الأدوار الخمسة، الخط الزمني للهجوم |

## الجدار والاستشعار — `servers/firewall/` و`servers/sensor/`
| الملف | الوظيفة |
|---|---|
| `firewall/default-rules.sh` | قواعد iptables الأساسية + سياسة FORWARD DROP |
| `firewall/fw-apply.sh` | تطبيق/تعديل قواعد الحجب أثناء التمرين |
| `sensor/run.sh` | تشغيل Suricata |
| `sensor/local.rules` | قواعد الكشف المخصّصة (مسح، حقن، أوامر…) |

## الأهداف — `servers/`
| المجلد | الوظيفة |
|---|---|
| `l2-web/` | موقع ضعيف (PHP + `ping.php` لحقن الأوامر) في DMZ |
| `l2-db/` | قاعدة بيانات + `init.sql` (بيانات حسّاسة) في الداخلية |
| `l2-files/` | مشاركة SMB (`smb.conf`) + ملفات حسّاسة في الداخلية |
| `blue-server/` | خادم المستوى ١ المحمي (+ موقع PHP وأعلام) |
| `blue-console/` | طرفية فريق الأزرق |
| `route.sh` (في كلٍّ) | ضبط التوجيه عبر الجدار |

## المهاجم — `kali/`
| الملف | الوظيفة |
|---|---|
| `Dockerfile` + `entrypoint.sh` | صورة Kali بأدوات (nmap, nikto, …) + SSH للطلاب |

## السكربتات التعليمية — `labs/`
| الملف | الجانب | الوظيفة |
|---|---|---|
| `redscripts/scan.py` | أحمر | ماسح منافذ بايثون |
| `redscripts/arp_spoof.py` | أحمر | تزييف ARP تعليمي (داخل المختبر) |
| `python/level1/portscan.py` | — | مسح منافذ (تمرين) |
| `python/level1/auth_log_detector.py` | أزرق | كشف محاولات الدخول من السجلّ |
| `python/level2/eve_alerts.py` | أزرق | قراءة تنبيهات Suricata من eve.json |
| `python/level2/flow_anomaly.py` | أزرق | كشف شذوذ في التدفّق |

## أدوات التشغيل — `scripts/`
| الملف | الوظيفة |
|---|---|
| `verify.sh` | الفحص التلقائي (14/27 نقطة) |
| `check-lab.sh` | حالة سريعة للحاويات |
| `lab-ctl.sh` | أدوات تحكّم مساعدة |
| `tunnel.sh` | نفق عام للتدريب عن بُعد |

## الوثائق — `docs/`
`INSTALL` (تنصيب) · `VMWARE` · `REMOTE` (عن بُعد) · `MANUAL` (فحص فني) ·
`ARCHITECTURE` (مخطّط) · `CODEMAP` (هذا) · `scenario-l2` (سيناريو كامل) ·
`level1`/`level2`/`controller`/`WORKFLOW` · `charter` (الميثاق) · `VERIFY` (تقرير) ·
`COMMERCIAL` (خطة التسويق التجاري).

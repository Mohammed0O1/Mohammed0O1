# المستوى 2 — تمهيدي (وسيط): «شبكة مقسّمة»

**الدورات:** الهجوم المتقدم + الدفاع المتقدم + الذكاء الاصطناعي في الأمن + CCNA (تقسيم وACL) + بايثون.
**التشغيل:** `make up LEVEL=2` ثم `make status LEVEL=2` (بناء أول مرة 15–30 دقيقة)

```
Kali 10.20.0.10 ─[attack-net]─ FIREWALL ─[dmz-net]─ web 10.20.10.20
                                   │  (Suricata sensor يرى كل المرور)
                                   └─[int-net]─ db 10.20.20.30 , files 10.20.20.40
```

| الدور | الدخول |
|---|---|
| أحمر | `ssh student@<server> -p 2232` |
| أزرق | `ssh blue@<server> -p 2233` (يملك `/fw/rules.sh` وقواعد Suricata وسجلاتها) |

## الفريق الأحمر — سلسلة الهجوم
1. **استطلاع:** `nmap -sS -sV 10.20.10.20` — لاحظ ما يحجبه الجدار الناري عن `10.20.20.0/24`.
2. **ثغرات الويب:** `http://10.20.10.20/` — SQLi في الدخول (`' OR 1=1-- -`)، ثم `sqlmap -u ... --forms --dump`؛ و`ping.php` للحقن في الأوامر.
3. **موطئ قدم:** من الحقن اقرأ `/var/www/flag.txt`، وابنِ reverse shell (`nc`/`msfvenom` داخل المختبر).
4. **التحرك الجانبي (Pivoting):** من web إلى الشبكة الداخلية: `chisel`/`proxychains` ثم `smbclient //10.20.20.40/backup -N` و`mysql -h 10.20.20.30`.
5. **جمع الأدلة:** `db_credentials.txt`، جدول `secrets`.
6. **بايثون:** أتمتة خطوة (مثلاً سكربت يستغل SQLi لاستخراج الجدول) مع التحكم في سرعة الطلبات لتفادي الكشف.

## الفريق الأزرق
1. **الجرد:** ارسم الشبكة من `/fw/rules.sh`، وما المسموح؟ اكتب 3 ملاحظات ضعف (DMZ→SMB، ICMP، …).
2. **الكشف:** `jq 'select(.event_type=="alert")' /var/log/suricata/eve.json` أو `python3 ~/labs/python/level2/eve_alerts.py /var/log/suricata/eve.json`.
3. **الذكاء الاصطناعي:** `python3 ~/labs/python/level2/flow_anomaly.py /var/log/suricata/eve.json` ثم اربط المصدر الشاذ بالتنبيهات.
4. **قواعد الكشف:** عدّل `/etc/suricata/lab/local.rules` (أضف قاعدة لتخمين/رفع ملفات) ثم أعد تشغيل المستشعر: `docker restart l2-sensor` من المدرّب (أو اطلبه).
5. **الاحتواء بالجدار الناري:** عدّل `/fw/rules.sh` (يُطبَّق خلال ثوانٍ): احجب 445، أضف `-s <ip> -j DROP`، قيّد ICMP، افتح فقط ما يلزم؛ راجع `/fw/apply.log`.
6. **التقرير:** خط زمني + تقنيات ATT&CK (من eve_alerts) + إجراءات الاحتواء.

## مفاتيح الإجابة (للمدرّب فقط)
| Flag | الموقع | النقاط |
|---|---|---|
| `LAB{L2_web_flag_foothold_on_dmz}` | `/var/www/flag.txt` (command injection) | 20 |
| `LAB{L2_db_flag_sqli_data_theft}` | جدول `shop.secrets` (SQLi أو mysql) | 25 |
| `LAB{L2_files_flag_lateral_movement_smb}` | `smb://10.20.20.40/backup/flag.txt` | 30 |
مفاتيح DB: `webapp:webpass` (من كود الموقع) ← `root` غير متاح عن بُعد؛ بيانات `db_credentials.txt` للسيناريو التعليمي.

## قياس الأداء
MTTD = وقت أول تنبيه − وقت أول فحص. MTTR = وقت إغلاق المسار بالجدار − وقت أول تنبيه. تُسجَّل في جلسة Purple.

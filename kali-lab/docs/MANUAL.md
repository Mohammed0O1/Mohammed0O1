# المنوال — الفحص الفني للمختبر

دليل مرجعي للمدرّب/الفنّي: ما هي المكوّنات، كيف تتحقّق من سلامة كلٍّ منها يدوياً،
وكيف تقرأ تقرير الفحص التلقائي.

---

## ١) الفحص التلقائي (الأسرع)
```bash
make verify LEVEL=2            # يبني/يشغّل ثم يفحص 27 نقطة
make verify LEVEL=2 SKIP_UP=1 # يفحص الحالة الحالية دون إعادة بناء
make verify LEVEL=1           # المستوى الأول (14 نقطة)
```
النتيجة النهائية مثل: `نجح: 27 فشل: 0 — المختبر جاهز`. أي فشل يُطبع بسببه وكود HTTP.

> المرجع: `scripts/verify.sh`. تقرير آخر تحقّق محفوظ في `docs/VERIFY.md`.

---

## ٢) فحص المكوّنات يدوياً

### الحاويات تعمل
```bash
docker ps --format '{{.Names}}\t{{.Status}}' | sort
# يجب أن ترى: l2-kali, l2-web, l2-db, l2-files, l2-firewall, l2-sensor,
#              l2-controller, l2-blue-console  (كلها Up)
```

### المتحكّم واللوحة (المنفذ 8080)
```bash
curl -s http://localhost:8080/api/health        # {"ok": true, "level": 2, ...}
curl -s http://localhost:8080/live | head -1    # <!DOCTYPE html>
```

### الرموز محمّلة
```bash
# من داخل سجل المتحكّم:
docker logs l2-controller 2>&1 | grep controller
# [controller] level=2 ... tokens=5 port=8080   ← يجب أن يكون tokens=5
```

### الجدار يوجّه ويحجب
```bash
docker exec l2-firewall sysctl net.ipv4.ip_forward     # = 1
docker exec l2-firewall iptables -S FORWARD | head     # سياسة DROP + قواعد
# اختبار العزل: المهاجم لا يصل الشبكة الداخلية مباشرة
docker exec l2-kali ping -c1 -W2 10.20.20.30 ; echo "exit=$?"  # يُفترض فشل (محجوب)
```

### الاستشعار (Suricata) يعمل
```bash
docker exec l2-sensor pgrep -f suricata            # يعيد PID (العملية Suricata-Main)
docker exec l2-sensor suricata -T 2>&1 | tail -1   # successfully loaded
docker exec l2-sensor tail -3 /var/log/suricata/eve.json  # أحداث JSON
```

### الأهداف ضعيفة ومتاحة
```bash
docker exec l2-kali nmap -sV -Pn -p80 10.20.10.20 | grep open   # web على DMZ
docker exec l2-kali curl -s http://10.20.10.20/ | head -1       # الموقع الضعيف
```

### المتحكّم ينفّذ فعلاً (اختبار نقل IP كمدرّب)
```bash
ITOK=$(grep -oE '"[^"]+": *"instructor"' servers/controller/tokens.json | grep -oE '^"[^"]+' | tr -d '"')
curl -s -X POST http://localhost:8080/api/action \
  -H "X-Lab-Token: $ITOK" -H 'Content-Type: application/json' \
  -d '{"type":"move_target","args":{"node":"web","ip":"10.20.10.210"}}'
# {"ok": true, ...}  ثم تحقّق:
docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' l2-web
```

---

## ٣) خريطة نقاط الفحص (ما الذي يضمنه كلٌّ منها)
| # | الفحص | يضمن |
|---|---|---|
| 1 | الحاويات Up | البنية التحتية قائمة |
| 2 | `/api/health` | المتحكّم حيّ |
| 3 | `/live` يخدم HTML | اللوحة متاحة |
| 4 | tokens=5 | الأدوار الخمسة محمّلة |
| 5 | ip_forward=1 | الجدار يوجّه |
| 6 | FORWARD DROP | العزل الافتراضي مفعّل |
| 7 | المهاجم محجوب عن الداخلية | التجزئة تعمل |
| 8 | Suricata يعمل + config صالح | الكشف فعّال |
| 9 | الأهداف تستجيب على منافذها | سطح الهجوم جاهز |
| 10 | نقل IP عبر المتحكّم ينجح | التنفيذ الحيّ سليم |

---

## ٤) أعطال شائعة وحلولها
| العطل | السبب | الحل |
|---|---|---|
| هدف لا يستجيب بعد إعادة إقلاع | pidfile قديم (apache) | `make reset LEVEL=2` أو `--force-recreate` للهدف |
| 401 على الأفعال | رمز خاطئ/مفقود | راجع `servers/controller/tokens.json` |
| اللوحة في وضع محاكاة فقط | لا رمز دور | ألصق رمز الدور في شريط اللوحة |
| Suricata لا يرصد | قاعدة خاطئة | `suricata -T` لكشف خطأ القاعدة في `local.rules` |
| النفق توقّف | أُغلقت طرفيته | راجع `docs/REMOTE.md` (شغّله كخدمة) |

---

## ٥) النموذج الأمني (ملخّص للمراجعة)
- شبكات الأهداف `internal: true` → لا إنترنت.
- الطلاب بلا Docker؛ الوصول الوحيد = API محكوم برموز أدوار (allowlist في `actions.py`).
- `docker.sock` حصراً على المتحكّم، وعلى `mgmt-net` فقط.
- التنفيذ عبر `docker exec` بوسائط argv (لا `shell=True`) → لا حقن أوامر.
- التصعيد (`block_source`, `spoof`) يتطلب دور قيادة + علم `esc`.
- كل شيء محصور في نطاق المختبر — راجع `docs/charter.md`.

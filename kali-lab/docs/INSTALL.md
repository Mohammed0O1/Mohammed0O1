# دليل التنصيب والتشغيل — الجهاز الأول (المستويان ١ و٢)

هذا الدليل يشرح، خطوة بخطوة، كيف تجهّز حاسوباً واحداً كخادم للمختبر ليشغّل
**المستوى الأول (المبتدئ)** و**المستوى الثاني (التمهيدي/الوسيط)**. المستوى المتقدّم
على جهاز منفصل (لاحقاً). الطلاب لا يملكون Docker — يصلون عبر SSH أو عبر منفذ الـ API/اللوحة فقط.

---

## ٠) المواصفات والتهيئة المسبقة

**العتاد (الحد الأدنى لتشغيل المستويين معاً):**
- المعالج: 4 أنوية (8 أفضل).
- الذاكرة: 16 GB (المستوى الثاني + Suricata + الأهداف يستهلكان الذاكرة).
- القرص: 60 GB فارغة على الأقل (الصور كبيرة).
- الشبكة: منفذ إيثرنت على شبكة الصف، وإنترنت **عند التنصيب فقط** لبناء الصور.

**نظام التشغيل:** Ubuntu Server 22.04/24.04 LTS (موصى به) أو Debian 12.

> تشغّله على آلة افتراضية؟ راجع [VMWARE.md](VMWARE.md) لإنشاء الـ VM وإعداد الشبكة واللقطات، ثم تابع هنا.

**مهم:** يحتاج البناء أول مرة إلى إنترنت مفتوح لتنزيل الحزم (مرايا Debian/Kali/Alpine
وصور Docker Hub). بعد البناء يعمل المختبر دون إنترنت — شبكاته الداخلية معزولة عمداً.

---

## ١) تنصيب Docker و Compose

```bash
# أدوات أساسية
sudo apt-get update && sudo apt-get install -y ca-certificates curl git make

# مستودع Docker الرسمي
sudo install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo tee /etc/apt/keyrings/docker.asc >/dev/null
sudo chmod a+r /etc/apt/keyrings/docker.asc
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] \
https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo $VERSION_CODENAME) stable" \
 | sudo tee /etc/apt/sources.list.d/docker.list >/dev/null

sudo apt-get update
sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin

# شغّل Docker عند الإقلاع، وأضف مستخدمك لمجموعة docker (سجّل الخروج والدخول بعدها)
sudo systemctl enable --now docker
sudo usermod -aG docker "$USER"
newgrp docker   # أو أعد تسجيل الدخول

# تأكّد
docker version
docker compose version
```

**تفعيل التوجيه على المضيف** (يلزم الجدار الناري في المستوى الثاني لتمرير الحزم بين الشبكات):
```bash
echo 'net.ipv4.ip_forward=1' | sudo tee /etc/sysctl.d/99-lab.conf
sudo sysctl --system
cat /proc/sys/net/ipv4/ip_forward   # يجب أن يطبع 1
```

---

## ٢) إحضار المختبر وضبط الإعدادات

```bash
git clone https://github.com/Mohammed0O1/Mohammed0O1.git
cd Mohammed0O1/kali-lab

# نسخة الإعدادات
cp .env.example .env
nano .env        # غيّر STUDENT_PASSWORD إلى كلمة قوية، واترك المنافذ كما هي أو عدّلها
```

`.env` يضبط:

| المتغيّر | المعنى | الافتراضي |
|---|---|---|
| `STUDENT_PASSWORD` | كلمة مرور مستخدم `student` داخل Kali/الخوادم | **غيّرها** |
| `L1_KALI_SSH` / `L1_BLUE_SSH` | منفذا SSH للمستوى ١ (Kali / الخادم الأزرق) | 2222 / 2223 |
| `L2_KALI_SSH` / `L2_BLUE_SSH` | منفذا SSH للمستوى ٢ | 2232 / 2233 |
| `L2_CTL` | منفذ متحكّم المستوى ٢ (API + الكونسول + اللوحة الحيّة) | 8080 |
| `LAB_EXECUTE` | `1` = المتحكّم ينفّذ فعلياً، `0` = وضع تجريبي | 1 |

**رموز الأدوار (المستوى الثاني فقط):** المتحكّم يصادق بالرموز لا بكلمات المرور.
```bash
cp servers/controller/tokens.example.json servers/controller/tokens.json
nano servers/controller/tokens.json   # استبدل كل CHANGE-ME برموز سرّية عشوائية
```
مثال لتوليد رموز قوية:
```bash
for r in instructor red_leader red_member blue_leader blue_member; do
  printf '%s\t%s\n' "$r" "$(openssl rand -hex 12)"; done
```
ضع القيمة المولّدة مفتاحاً والدور قيمةً، هكذا:
```json
{ "a1b2c3...": "instructor", "d4e5f6...": "red_leader", "...": "red_member",
  "...": "blue_leader", "...": "blue_member" }
```
> `tokens.json` و`.env` مُستثنيان من Git (في `.gitignore`) — لا تُرفع الأسرار.

---

## ٣) تشغيل المستوى الأول (المبتدئ)

شبكة مسطّحة واحدة `10.10.10.0/24` معزولة عن الإنترنت. الأهداف: DVWA، Juice Shop، Metasploitable2، خادم أزرق.

```bash
make up LEVEL=1            # يبني ويشغّل (أول مرة يطول: تنزيل وبناء)
make status LEVEL=1        # فحص سريع للحاويات والاتصال
make verify LEVEL=1        # تحقّق تلقائي شامل + تقرير نجاح/فشل
```

**العناوين والوصول:**

| المكوّن | العنوان داخل المختبر | وصول الطالب |
|---|---|---|
| Kali (المهاجم/أداة التدريب) | 10.10.10.10 | `ssh student@<عنوان‑الخادم> -p 2222` |
| الخادم الأزرق | 10.10.10.30 | `ssh student@<عنوان‑الخادم> -p 2223` |
| DVWA | 10.10.10.21 | من داخل Kali: `http://10.10.10.21` |
| Juice Shop | 10.10.10.22 | من داخل Kali: `http://10.10.10.22:3000` |
| Metasploitable2 | 10.10.10.23 | من داخل Kali (منافذ متعددة) |

الطلاب يبدأون من Kali ويهاجمون الأهداف داخل الشبكة. راجع [level1.md](level1.md) للتمارين والأعلام.

---

## ٤) تشغيل المستوى الثاني (التمهيدي/الوسيط)

ثلاث شبكات مجزّأة خلف جدار ناري، مع مستشعر Suricata ومتحكّم المختبر واللوحة الحيّة:

```
attack-net 10.20.0.0/24  →  [firewall 10.20.x.254]  →  dmz-net 10.20.10.0/24  →  int-net 10.20.20.0/24
```

```bash
make up LEVEL=2
make verify LEVEL=2        # يتضمّن فحص الجدار، المستشعر، والمتحكّم في وضع التنفيذ
```

**العناوين والوصول:**

| المكوّن | العنوان | وصول الطالب |
|---|---|---|
| Kali | 10.20.0.10 (attack) | `ssh student@<الخادم> -p 2232` |
| الجدار الناري | 10.20.0.254 / .10.254 / .20.254 | — (بنية تحتية) |
| الخادم الويب (DMZ) | 10.20.10.20 | هدف داخلي |
| قاعدة البيانات (داخلي) | 10.20.20.30 | هدف داخلي |
| خادم الملفات/SMB (داخلي) | 10.20.20.40 | هدف داخلي |
| مستشعر Suricata | — | يغذّي تنبيهات اللوحة |
| كونسول الأزرق | mgmt | `ssh student@<الخادم> -p 2233` |
| **متحكّم المختبر** | mgmt + منفذ منشور | — |

**روابط المدرّب والفرق (من متصفّح على شبكة الصف):**
- اللوحة الحيّة (خمس لوحات بحسب الدور): `http://<عنوان‑الخادم>:8080/live`
- كونسول العمليات: `http://<عنوان‑الخادم>:8080/`
- الـ API: `http://<عنوان‑الخادم>:8080/api/…` (يتطلب ترويسة `X-Lab-Token`)

كل دور يستخدم رمزه من `tokens.json`. الطلاب **لا** يصلون إلى Docker؛ يصلون إلى
المتحكّم عبر المنفذ المنشور فقط. راجع [controller.md](controller.md) للأدوار والإجراءات،
و[level2.md](level2.md) للتمارين.

---

## ٥) تشغيل المستويين معاً

المنافذ والشبكات الفرعية مختلفة، فيمكن تشغيلهما في آن واحد على نفس الجهاز:
```bash
make up LEVEL=1
make up LEVEL=2
docker ps        # سترى حاويات l1-* و l2-*
```
انتبه للذاكرة — إن كانت 16 GB، الأفضل تشغيل مستوى واحد لكل حصة.

---

## ٦) الإدارة اليومية

```bash
make status LEVEL=2          # حالة الحاويات
make logs   LEVEL=2          # متابعة السجلات (Ctrl+C للخروج)
make shell  LEVEL=2          # صدفة داخل Kali كمستخدم student
make down   LEVEL=2          # إيقاف (يحفظ الحالة والأحجام)
make reset  LEVEL=2          # إعادة المستوى لحالته الأولى (يحذف الأحجام ويعيد البناء)
```
بين الحصص، لتصفير حالة المتحكّم (السجل، الطلبات، رفع الصلاحيات) دون إعادة بناء:
```bash
curl -X POST -H "X-Lab-Token: <رمز‑المدرّب>" http://localhost:8080/api/reset
```

> ⚠️ **بعد كل إعادة تشغيل للجهاز/الـ VM:** بعض صور الأهداف الجاهزة (مثل DVWA) لا تُقلع
> خدماتها نظيفةً بعد إعادة التشغيل (يبقى ملف PID قديم لـ Apache فيفشل المنفذ 80). الحل
> الموصى به: ارجع إلى **Snapshot نظيفة**، أو أعد إنشاء الأهداف:
> ```bash
> make reset LEVEL=1     # إعادة نظيفة كاملة
> # أو أسرع، إعادة إنشاء الأهداف الجاهزة فقط:
> docker compose -f levels/level1/docker-compose.yml --env-file .env up -d --force-recreate dvwa juiceshop metasploitable
> ```
> تحقّق أن الويب يستمع: `docker exec l1-dvwa ss -tlnp | grep :80`.

---

## ٧) تأمين الخادم في الصف

```bash
# افتح منافذ المختبر لشبكة الصف فقط (مثال: 192.168.50.0/24)، وامنع غيرها
sudo ufw allow from 192.168.50.0/24 to any port 2222,2223,2232,2233,8080 proto tcp
sudo ufw enable
```
- شبكات المختبر الهجومية **معزولة عن الإنترنت** بتصميمها (`internal: true`) — لا تفتحها.
- المتحكّم يملك مقبس Docker (صلاحية قوية) وهو محصور في شبكة `mgmt` ولا يُخدَم للطلاب إلا
  عبر منفذ الـ API. لا تنشر منفذ 8080 خارج شبكة الصف.
- بدّل `tokens.json` و`STUDENT_PASSWORD` لكل دفعة طلاب.

---

## ٨) حلّ المشكلات

| العرض | السبب والحل |
|---|---|
| فشل البناء على تنزيل حزم | لا إنترنت وقت البناء. وصّل الإنترنت وأعد `make up`. |
| `permission denied` على Docker | لم تُضف لمجموعة docker. `sudo usermod -aG docker $USER` ثم أعد الدخول. |
| `/api/health` لا يستجيب | تأكّد أن المنفذ `L2_CTL` منشور وأن الحاوية `l2-controller` تعمل: `docker ps`. |
| المتحكّم لا ينفّذ | `LAB_EXECUTE=1` في `.env`، وأعد `make up LEVEL=2`. |
| Kali لا يصل للأهداف (المستوى ٢) | تأكّد `ip_forward=1` على المضيف (الخطوة ١) ثم `make reset LEVEL=2`. |
| «لا مساحة على القرص» | `docker system prune -af` لحذف صور/حاويات غير مستخدمة. |
| اللوحة الحيّة لا تتصل | افتحها من `…:8080/live` (نفس أصل المتحكّم)، لا من ملف محلي. |

للتحقّق الشامل في أي وقت: `make verify LEVEL=1` و`make verify LEVEL=2` — يطبعان تقريراً
بعدد النجاح/الفشل. لمرجع كامل للمتحكّم والأدوار راجع [controller.md](controller.md)،
ولسير العمل التدريبي راجع [WORKFLOW.md](WORKFLOW.md).

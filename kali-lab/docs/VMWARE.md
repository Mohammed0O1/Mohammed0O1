# تشغيل المختبر على VMware (تجربة حقيقية)

الآلة الافتراضية = **الجهاز الأول**. كل مكوّنات المختبر تعمل كحاويات Docker داخل VM
واحدة بنظام Ubuntu Server. هذا الدليل يكمّل [INSTALL.md](INSTALL.md): هنا تجهيز الـ VM،
وهناك تنصيب Docker وتشغيل المستويين.

---

## ٠) قبل البدء

- **منتج VMware:** Workstation Pro أو Player (ويندوز/لينكس) أو Fusion (ماك Intel).
- **⚠️ ماك بمعالج Apple Silicon (M1/M2/M3):** Fusion يشغّل أنظمة ARM فقط، وصور الأهداف
  (DVWA/Juice Shop/Metasploitable) لا تعمل على ARM. استخدم جهاز **Intel/AMD (amd64)**.
- نزّل **Ubuntu Server LTS ISO** معمارية **amd64**: 22.04 أو 24.04.

---

## ١) إنشاء الآلة الافتراضية

في VMware: `File → New Virtual Machine → Typical`.

| الإعداد | القيمة |
|---|---|
| مصدر التثبيت | ملف الـ ISO لأوبونتو سيرفر |
| نظام التشغيل | Linux → Ubuntu 64-bit |
| القرص | **60 GB**، خزّنه كملف واحد (Single file) |
| الذاكرة (Memory) | **16384 MB** (16 GB)؛ الحد الأدنى 8192 لمستوى واحد |
| المعالجات (Processors) | **4** أنوية |
| محوّل الشبكة | **NAT** للتنصيب (نغيّره لاحقاً للصف) |

> **لا تفعّل** «Virtualize Intel VT-x/EPT» — المختبر حاويات Docker وليس أجهزة متداخلة،
> فلا حاجة إليه. فعّله فقط لو احتجت مستقبلاً تشغيل VM داخل الـ VM.

شغّل الـ VM وثبّت Ubuntu Server. أثناء التثبيت فعّل خيار **Install OpenSSH server** لتتمكّن
من الدخول عبر SSH لاحقاً.

---

## ٢) إعداد شبكة VMware

اختر النمط حسب حاجتك:

| النمط | متى تستخدمه | وصول الطلاب |
|---|---|---|
| **NAT** | التنصيب، أو مدرّب واحد على نفس المضيف | عبر إعادة توجيه المنافذ، أو من المضيف فقط |
| **Bridged** (موصى به للصف) | ليصل الطلاب من أجهزة الصف | الـ VM تأخذ عنواناً على شبكة الصف مباشرةً |

- للتنصيب وبناء الصور يكفي **NAT** (يوفّر إنترنت).
- للصف: أطفئ الـ VM، `VM → Settings → Network Adapter → Bridged`، ثم شغّلها.
- **شبكات المختبر الهجومية داخلية في Docker** (`internal`) ولا تظهر خارج الـ VM — لا تحتاج أي إعداد في VMware.

**معرفة عنوان الـ VM** (يحتاجه الطلاب للوصول للوحة/SSH):
```bash
hostname -I        # أو:  ip -4 addr show
```

---

## ٣) تنصيب المختبر داخل الـ VM

ادخل الـ VM (طرفية مباشرة أو SSH) ثم اتبع [INSTALL.md](INSTALL.md) كاملاً، باختصار:
```bash
# أدوات + Docker (راجع INSTALL.md للتفاصيل الكاملة)
sudo apt-get update && sudo apt-get install -y ca-certificates curl git make
# ... تنصيب Docker Engine + compose plugin ...
sudo systemctl enable --now docker
sudo usermod -aG docker "$USER" && newgrp docker
echo 'net.ipv4.ip_forward=1' | sudo tee /etc/sysctl.d/99-lab.conf && sudo sysctl --system

# إحضار المختبر وضبطه
git clone https://github.com/Mohammed0O1/Mohammed0O1.git
cd Mohammed0O1/kali-lab
cp .env.example .env            # غيّر STUDENT_PASSWORD
nano .env
cp servers/controller/tokens.example.json servers/controller/tokens.json
nano servers/controller/tokens.json   # ضع رموزاً سرّية

# تشغيل (ابدأ بمستوى واحد للتأكد من الموارد)
make up LEVEL=1 && make verify LEVEL=1
make up LEVEL=2 && make verify LEVEL=2
```

---

## ٤) اللقطات (Snapshots) — ميزة VMware الكبرى

بعد نجاح التنصيب وأول تشغيل، خذ لقطة نظيفة:

`VM → Snapshot → Take Snapshot…` وسمّها مثلاً **"lab-ready"**.

- **بين الحصص:** `VM → Snapshot → Revert` تعيد كل شيء لحالته الأصلية في ثوانٍ — أسرع وأضمن من `make reset`.
- خذ لقطة ثانية **"students-tokens"** بعد ضبط رموز الدفعة إن أردت.
- انسخ ملف الـ VM كاملاً لنقله إلى جهاز آخر أو كنسخة احتياطية.

---

## ٥) الوصول من أجهزة الصف (نمط Bridged)

بفرض عنوان الـ VM مثلاً `192.168.1.50`:

| الغرض | الرابط/الأمر |
|---|---|
| اللوحة الحيّة (المستوى ٢) | `http://192.168.1.50:8080/live` |
| كونسول العمليات | `http://192.168.1.50:8080/` |
| Kali المستوى ١ | `ssh student@192.168.1.50 -p 2222` |
| Kali المستوى ٢ | `ssh student@192.168.1.50 -p 2232` |

لتقييد الوصول لشبكة الصف فقط، طبّق قواعد UFW كما في [INSTALL.md](INSTALL.md) القسم ٧.

---

## ٦) حلّ مشكلات خاصة بـ VMware

| العرض | الحل |
|---|---|
| الـ VM بطيئة جداً | زِد الذاكرة/الأنوية؛ تأكّد أن قرص المضيف SSD؛ شغّل مستوى واحداً فقط. |
| صور الأهداف لا تعمل | المضيف ARM (Apple Silicon). استخدم جهاز amd64. |
| لا إنترنت داخل الـ VM | المحوّل ليس NAT/Bridged، أو الكيبل مفصول في الإعدادات. فعّل «Connect at power on». |
| الطلاب لا يصلون للـ VM | النمط NAT وليس Bridged؛ أو جدار المضيف يحجب؛ بدّل إلى Bridged. |
| «لا مساحة على القرص» | القرص 60 GB قد لا يكفي للمستويين + اللقطات؛ وسّع القرص أو `docker system prune -af`. |

بعد التأكد، المختبر على VMware يسلك تماماً كجهاز حقيقي — تجربة حقيقية كاملة.

const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const F = path.join(__dirname, 'node_modules/@fontsource');
const b64 = (p) => fs.readFileSync(p).toString('base64');
const face = (fam, file, w) => `@font-face{font-family:"${fam}";font-weight:${w};src:url(data:font/woff2;base64,${b64(file)}) format("woff2");}`;
const fonts = [400, 600, 700].flatMap((w) => ['arabic', 'latin'].map((s) => face('Plex', `${F}/ibm-plex-sans-arabic/files/ibm-plex-sans-arabic-${s}-${w}-normal.woff2`, w))).concat([face('Mono', `${F}/ibm-plex-mono/files/ibm-plex-mono-latin-500-normal.woff2`, 500)]).join('\n');
const LOGO = 'data:image/png;base64,' + fs.readFileSync(path.join(__dirname, 'logo.png')).toString('base64');
const stories = {
  'story-phishing': { tag: 'منشور جديد', h: 'هل هذه الرسالة <em>تصيّد؟</em>', sub: '4 علامات تكشف الرسالة المزيّفة في ثوانٍ', q: 'ما أغرب رسالة احتيال وصلتك؟' },
  'story-phone': { tag: 'منشور جديد', h: '3 علامات أن هاتفك <em>مخترق</em>', sub: 'وماذا تفعل إذا ظهرت إحداها', q: 'هل لاحظت إحدى هذه العلامات؟' },
  'story-subnetting': { tag: 'منشور جديد', h: 'Subnetting <em>بخدعة واحدة</em>', sub: 'احسب الشبكات الفرعية في ثوانٍ، دون جداول', q: 'هل تجد Subnetting صعبًا؟' },
  'story-port-scanner': { tag: 'منشور جديد', h: 'فاحص منافذ بـ<em>Python</em> في 10 أسطر', sub: 'افهم كيف تعمل أدوات الفحص من الداخل', q: 'هل كتبت أداة أمن بنفسك من قبل؟' },
  'story-wireshark': { tag: '', h: 'شاهد ما يمر في <em>شبكتك</em>', sub: 'أشهر أداة لتحليل حركة الشبكة، مجانية ومفتوحة المصدر', q: 'هل جرّبت Wireshark من قبل؟' },
  'story-soc': { tag: '', h: 'يوم في حياة <em>محلل SOC</em>', sub: 'ماذا يفعل حارس المؤسسة الرقمي طوال يومه؟', q: 'هل تتخيّل نفسك تعمل في SOC؟' },
  'story-courses-a': { small: 'تابع <bdi dir="ltr">@cy.ber.team</bdi> ولا تفوّت الإعلان', tag: '', h: 'دورات جديدة <em>قريبًا</em>', sub: '7 مسارات في الأمن السيبراني والشبكات والذكاء الاصطناعي', q: 'أي مسار تنتظره أكثر؟' },
  'story-courses-b': { small: 'تابع <bdi dir="ltr">@cy.ber.team</bdi> ولا تفوّت الإعلان', tag: '', h: 'الدفاع أم <em>الهجوم</em>؟', sub: 'مسارات الأمن السيبراني القادمة: أساسيات الجاهزية، والدفاع السيبراني، والأمن الهجومي', q: 'أي مسار يناسبك؟' },
  'story-courses-c': { small: 'تابع <bdi dir="ltr">@cy.ber.team</bdi> ولا تفوّت الإعلان', tag: '', h: 'الشبكات <em>والذكاء الاصطناعي</em>', sub: 'دورات قادمة في شبكات CCNA، والذكاء الاصطناعي في الأمن السيبراني، ولغة Python', q: 'فعّل الإشعارات ليصلك الإعلان أولًا' },
  'story-course-1': { small: 'تابع <bdi dir="ltr">@cy.ber.team</bdi> ولا تفوّت الإعلان', badge: 'دورات قادمة · المسار 1 من 7', tag: '', h: 'أساسيات <em>الجاهزية السيبرانية</em>', sub: 'مفاهيم الحماية الرقمية، وإدارة المخاطر، واكتشاف الثغرات. نقطة البداية لكل من يدخل المجال.', q: 'هل هذا المسار لك؟' },
  'story-course-2': { small: 'تابع <bdi dir="ltr">@cy.ber.team</bdi> ولا تفوّت الإعلان', badge: 'دورات قادمة · المسار 2 من 7', tag: '', h: 'الدفاع <em>السيبراني</em>', sub: 'المراقبة، وكشف الهجمات، والاستجابة للحوادث، وطريقة عمل مراكز SOC.', q: 'هل هذا المسار لك؟' },
  'story-course-3': { small: 'تابع <bdi dir="ltr">@cy.ber.team</bdi> ولا تفوّت الإعلان', badge: 'دورات قادمة · المسار 3 من 7', tag: '', h: 'الأمن <em>الهجومي</em>', sub: 'اختبار الاختراق الأخلاقي واستغلال الثغرات، في بيئات مختبرية وبإذن رسمي.', q: 'هل هذا المسار لك؟' },
  'story-course-4': { small: 'تابع <bdi dir="ltr">@cy.ber.team</bdi> ولا تفوّت الإعلان', badge: 'دورات قادمة · المسار 4 من 7', tag: '', h: 'Kali Linux <em>والأدوات السيبرانية</em>', sub: 'تطبيق عملي على أشهر أدوات الفحص والتحليل في المجال.', q: 'هل هذا المسار لك؟' },
  'story-course-5': { small: 'تابع <bdi dir="ltr">@cy.ber.team</bdi> ولا تفوّت الإعلان', badge: 'دورات قادمة · المسار 5 من 7', tag: '', h: 'Python <em>للأمن السيبراني</em>', sub: 'ابنِ أدوات الفحص والأتمتة بنفسك، خطوة بخطوة.', q: 'هل هذا المسار لك؟' },
  'story-course-6': { small: 'تابع <bdi dir="ltr">@cy.ber.team</bdi> ولا تفوّت الإعلان', badge: 'دورات قادمة · المسار 6 من 7', tag: '', h: 'شبكات <em>CCNA</em>', sub: 'أساسيات الشبكات والتوجيه والتبديل، الأساس المتين لكل مختص أمن وشبكات.', q: 'هل هذا المسار لك؟' },
  'story-course-7': { small: 'تابع <bdi dir="ltr">@cy.ber.team</bdi> ولا تفوّت الإعلان', badge: 'دورات قادمة · المسار 7 من 7', tag: '', h: 'الذكاء الاصطناعي <em>في الأمن السيبراني</em>', sub: 'كيف يستخدم المدافعون والمهاجمون الذكاء الاصطناعي، وكيف تستفيد منه.', q: 'هل هذا المسار لك؟' },
  'story-dns': { tag: '', h: 'ماذا يحدث عندما <em>تكتب عنوان موقع</em>؟', sub: 'رحلة DNS في أقل من ثانية، ولماذا تهمّ أمانك', q: 'هل تعرف ما هو DNS؟' },
  'story-quiz-ssh': { tag: '', badge: 'سؤال سريع', h: 'ما المنفذ الافتراضي لبروتوكول <em>SSH</em>؟', sub: '21 أم 22 أم 23؟', q: 'أرسل إجابتك في الرسائل', small: 'الإجابة في ستوري الساعة 10 مساءً' },
  'story-quiz-ssh-answer': { tag: '', badge: 'الإجابة', h: 'المنفذ <em>22</em>', sub: 'هو المنفذ الافتراضي لبروتوكول SSH. أما 21 فهو لبروتوكول FTP، و 23 لبروتوكول Telnet غير المشفّر.', q: 'هل أصبت الإجابة؟', small: 'تابع <bdi dir="ltr">@cy.ber.team</bdi> لمزيد من الأسئلة السريعة' },
  'story-launch': { badge: 'التسجيل مفتوح', tag: '', h: 'دورات <em>ديسمبر 2026</em>', sub: 'أساسيات الجاهزية السيبرانية<br>الشبكات المتقدمة CCNA<br>الأمن السيبراني بالذكاء الاصطناعي', q: 'التفاصيل والرسوم في رابط البايو', small: 'ورشة أدوات Kali Linux مجانية لمتدربي الدورات · واتساب <bdi dir="ltr">7999 5041</bdi>' },
  'story-ccna': { badge: 'التسجيل مفتوح', tag: '', h: 'الشبكات المتقدمة <em>CCNA</em>', sub: 'دورة ديسمبر 2026، بالعربي والإنجليزي<br>مختبرات عملية، مع ورشة Kali Linux مجانًا', q: 'التفاصيل والرسوم في رابط البايو', small: 'أو واتساب <bdi dir="ltr">7999 5041</bdi>' },
  'story-fund': { badge: 'التسجيل مفتوح', tag: '', h: 'أساسيات <em>الجاهزية السيبرانية</em>', sub: 'دورة ديسمبر 2026، بالعربي والإنجليزي<br>للمبتدئين، مع ورشة Kali Linux مجانًا', q: 'التفاصيل والرسوم في رابط البايو', small: 'أو واتساب <bdi dir="ltr">7999 5041</bdi>' },
  'story-osi': { tag: '', h: 'نموذج <em>OSI</em> في 30 ثانية', sub: '7 طبقات يحتاجها كل طالب CCNA، ونصيحة لحل أي مشكلة شبكة', q: 'أي طبقة تجدها الأصعب؟' },
  'story-ssh': { tag: '', h: 'مفاتيح <em>SSH</em> أم كلمة المرور؟', sub: 'أيهما أكثر أمانًا لدخول خوادمك، وكيف تنشئ مفتاحك بأمرين', q: 'هل تستخدم مفاتيح SSH في عملك؟' },
  'story-nmap': { tag: 'منشور جديد', h: '<em>Nmap</em> في 30 ثانية', sub: '4 أوامر تكفيك للبداية مع أشهر أداة في Kali Linux', q: 'أي أداة نشرحها بعدها؟' },
};
const html = (s) => `<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><style>${fonts}
*{box-sizing:border-box;margin:0;padding:0}html,body{width:1080px;height:1920px}
body{font-family:"Plex",sans-serif;background:#0E1A24;color:#F3EFE6;position:relative;overflow:hidden}
.grid{position:absolute;inset:0;background-image:linear-gradient(rgba(243,239,230,.045) 1px,transparent 1px),linear-gradient(90deg,rgba(243,239,230,.045) 1px,transparent 1px);background-size:90px 90px}
.band{position:absolute;top:0;right:0;width:18px;height:100%;background:#F2A541}
.page{position:absolute;inset:0;padding:300px 110px 340px 92px;display:flex;flex-direction:column;justify-content:center;gap:56px}
.tag{align-self:flex-start;background:#F2A541;color:#0E1A24;font-weight:700;font-size:40px;padding:10px 32px;border-radius:999px}
h1{font-size:124px;line-height:1.22;font-weight:700}h1 em{font-style:normal;color:#F2A541}
.sub{font-size:50px;line-height:1.55;color:#C9D4DB}
.q{border:3px solid #2F4657;border-radius:28px;padding:44px 48px;font-size:54px;font-weight:600;line-height:1.45}
.q small{display:block;font-size:36px;font-weight:400;color:#9FB2BF;margin-top:14px}
.h{font-family:"Mono",monospace;direction:ltr;font-size:36px;color:#9FB2BF;display:flex;align-items:center;justify-content:flex-end;gap:18px}.h img{width:120px;height:120px;background:#F3EFE6;border-radius:50%;padding:16px;box-sizing:border-box}
</style></head><body><div class="grid"></div><div class="band"></div><div class="page">
${s.badge ? `<div class="tag">${s.badge}</div>` : ""}<h1>${s.h}</h1><p class="sub">${s.sub}</p>
<div class="q">${s.q}<small>${s.small || 'شاهد المنشور على الحساب وشاركنا في التعليقات'}</small></div><div class="h">@cy.ber.team<img src="${LOGO}" alt=""></div></div></body></html>`;
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  fs.mkdirSync('out/stories', { recursive: true });
  for (const [n, s] of Object.entries(stories)) { await p.setContent(html(s)); await p.evaluate(() => document.fonts.ready); await p.screenshot({ path: `out/stories/${n}.jpg`, type: 'jpeg', quality: 92 }); }
  await b.close();
})();

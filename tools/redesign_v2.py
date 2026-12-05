# إعادة التصميم 2: إزالة الإيموجي، وأيقونات Lucide الخطية، ونظام تصميم هادئ ومهني
import re,sys
P='/home/claude/fawateer/web/src.html'
s=open(P,encoding='utf-8').read()
def SV(n,c=''): return f'<svg class="i {c}" aria-hidden="true"><use href="#i-{n}"/></svg>'
def rep(a,b,cnt=None):
  global s
  n=s.count(a)
  if n==0 or (cnt and n!=cnt): sys.exit(f'MISSING/COUNT {n}: {a[:90]}')
  s=s.replace(a,b)
def rrep(p,b,flags=0):
  global s
  s2,n=re.subn(p,b,s,flags=flags)
  if not n: sys.exit('RE MISSING '+p[:80])
  s=s2

# ---------- عناصر ثابتة في HTML ----------
rep('title="رجوع (Alt+←)">→ رجوع</button>',f'title="رجوع (Alt+←)">{SV("arrow-right")}<span class="lbl"> رجوع</span></button>')
rep('id="lockBtn" hidden title="قفل الآن">🔒</button>',f'id="lockBtn" hidden title="قفل الآن">{SV("lock")}</button>')
for e,n in [('🏠','house'),('📁','folder'),('🔎','search'),('🤲','hand-coins'),('☰','menu')]:
  rep(f'<span class="ic">{e}</span>',f'<span class="ic">{SV(n)}</span>',1 if e!='📁' and e!='🤲' else None)
rep('aria-label="إضافة">+</button>',f'aria-label="إضافة">{SV("plus")}</button>')
rep('<div style="font-size:46px">🔒</div>',f'<div class="lockic">{SV("lock")}</div>')

# ---------- مساعد الأيقونات في JS ----------
rep("'use strict';\n/* ================= أدوات عامة ================= */","'use strict';\n/* ================= أدوات عامة ================= */\nconst I=(n,c='')=>`<svg class=\"i ${c}\" aria-hidden=\"true\"><use href=\"#i-${n}\"/></svg>`;")

# ---------- قوائم الاختيار (بدون رموز) ----------
rep("(p.isPinned?'📌 ':'')+(p.isLocked?'🔒 ':'')+p.name","p.name+(p.isLocked?' (مقفل)':'')")
rep("(i.isPinned?'📌 ':'')+i.name","i.name")
# ---------- شارات وأيقونات صفوف ----------
rep('">🛡️ ضمان</span>','">ضمان</span>')
rep("'<span class=\"badge gray\">🔒</span>'","'<span class=\"badge gray\">مقفلة</span>'")
rep(":''}>🧾</div>",":''}>${I('receipt')}</div>")
rep(":''}>🤝</div>",":''}>${I('hand-coins')}</div>")
rep(":''}>🛡️</div>",":''}>${I('shield-check')}</div>")
rep('style="cursor:zoom-in"`:\'\'}>💵</div>','style="cursor:zoom-in"`:\'\'}>${I(\'banknote\')}</div>')
rep('data-fn="${esc(a.fileName)}">🖼️</div>','data-fn="${esc(a.fileName)}">${I(\'image\')}</div>')
rep('data-fn="${esc(a.fileName)}">📎</div>','data-fn="${esc(a.fileName)}">${I(\'paperclip\')}</div>')
# حالة المشاريع
rep("i:'○'","i:'circle-dot'");rep("i:'⛔'","i:'octagon-x'");rep("i:'⚠'","i:'triangle-alert'");rep("i:'✓'","i:'circle-check'")
rep('<span class="stl s${s.k}">${s.i} ${s.t}</span>','<span class="stl s${s.k}">${I(s.i)} ${s.t}</span>')
# عناصر «يحتاج انتباهك»
for e,n in [('🤲','hand-coins'),('🛡️','shield-check'),('⛔','octagon-x'),('💼','briefcase'),('📝','clipboard-list')]: rep(f"ic:'{e}'",f"ic:'{n}'")
rep('<span class="aic ${a.cls}">${a.ic}</span>','<span class="aic ${a.cls}">${I(a.ic)}</span>')
# تثبيت وقفل
rep("${p.isPinned?'📌 ':''}","${p.isPinned?I('pin','pinned'):''}")
rep("${it.isPinned?'📌 ':''}","${it.isPinned?I('pin','pinned'):''}")
rep("${p.isLocked?' 🔒':''}","${p.isLocked?I('lock','locked'):''}")
rep("${it.isPinned?'📍':'📌'}","${I(it.isPinned?'pin-off':'pin')}")
# أزرار أيقونية فقط
rep('">🗑️</button>','" title="حذف">${I(\'trash-2\')}</button>')
rep('">✏️</button>','" title="تعديل">${I(\'pencil\')}</button>')
rep('">✕</button>','">${I(\'x\')}</button>')
rep('title="قص تلقائي وتوضيح">✨</button>','title="قص تلقائي وتوضيح">${I(\'wand-sparkles\')}</button>')
rep('title="تدوير">↻</button>','title="تدوير">${I(\'rotate-cw\')}</button>')
rep('${masked()?\'👁️\':\'🙈\'}','${I(masked()?\'eye\':\'eye-off\')}')
rrep(r"\$\{([\w?.]+)\.role==='admin'\?'👑':'👤'\}",r"${I(\1.role==='admin'?'shield-check':'user')}")
rep("${l.type==='export'?'📤':'📥'}","${I(l.type==='export'?'upload':'download')}")
rep('font-size:17px">🔄</div>','font-size:17px">${I(\'refresh-cw\')}</div>')
rep('font-size:17px">☁️</div>','font-size:17px">${I(\'cloud\')}</div>')
rep('<div class="thumb">📱</div>','<div class="thumb">${I(\'smartphone\')}</div>')
rep('<div style="font-size:40px">🔗</div>','<div class="emptyic">${I(\'link\')}</div>')
rep('<div style="font-size:44px">🔒</div>','<div class="emptyic">${I(\'lock\')}</div>')
rep('<div class="authlogo">🧾</div>','<div class="authlogo">${I(\'receipt\')}</div>')
rep('⚙️ فلاتر</button>','${I(\'sliders-horizontal\')} فلاتر</button>')
rep('data-act="doPrint">🖨️ طباعة / حفظ PDF</button>','data-act="doPrint">${I(\'printer\')} طباعة / حفظ PDF</button>')
# قائمة المزيد
for e,n in [("'#/devices','☁️'","'#/devices','cloud'"),("'#/vendors','🤝'","'#/vendors','handshake'"),("'#/analytics','📊'","'#/analytics','chart-column'"),("'#/backup','📦'","'#/backup','package'"),("'#/trash','🗑️'","'#/trash','trash-2'"),("'#/settings','⚙️'","'#/settings','settings'")]: rep(e,n)
rep('<div class="li" data-act="open" data-h="${h}"><div class="thumb">${i}</div><div class="grow"><div class="t">${t}</div><div class="small muted">${d}</div></div><span class="muted">‹</span></div>',
    '<div class="li" data-act="open" data-h="${h}" tabindex="0"><div class="thumb">${I(i)}</div><div class="grow"><div class="t">${t}</div><div class="small muted">${d}</div></div><span class="muted">${I(\'chevron-left\')}</span></div>')
# التنقل الجانبي وشريط الأوامر
for e,n in [("'🏠'","'house'"),("'📁'","'folder'"),("'🔎'","'search'"),("'🤲'","'hand-coins'"),("'🤝'","'handshake'"),("'📊'","'chart-column'"),("'☁️'","'cloud'"),("'📦'","'package'"),("'⚙️'","'settings'")]:
  rrep(r"(\['\w+','[\w,]+',)"+re.escape(e),r"\1"+n)
rep('<span class="sn-i">${i}</span>','<span class="sn-i">${I(i)}</span>')
rep('<span class="sn-logo">🧾</span>','<span class="sn-logo">${I(\'receipt\')}</span>')
rep('title="طي القائمة (Ctrl+B)">☰</button>','title="طي القائمة (Ctrl+B)">${I(\'menu\')}</button>')
rep('title="Ctrl+N">＋ فاتورة جديدة</button>','title="Ctrl+N">${I(\'plus\')} فاتورة جديدة</button>')
rep('⚡<span class="lbl"> إدخال سريع','${I(\'zap\')}<span class="lbl"> إدخال سريع')
rep('🤲<span class="lbl"> دين جديد','${I(\'hand-coins\')}<span class="lbl"> دين جديد')
rep('<label class="cmd-search"><span>🔎</span>','<label class="cmd-search">${I(\'search\')}')
rep('🔄<span class="lbl"> مزامنة','${I(\'refresh-cw\')}<span class="lbl"> مزامنة')
rep('data-act="shortcuts" title="F1">⌨️</button>','data-act="shortcuts" title="اختصارات لوحة المفاتيح (F1)">${I(\'keyboard\')}</button>')
rep("CLOUD_STATE.s==='offline'?'📴 غير متصل':d?`⏳ ${d} بانتظار المزامنة`:'☁️ متزامن'","CLOUD_STATE.s==='offline'?'غير متصل':d?`${d} بانتظار المزامنة`:'متزامن'")

# ---------- رأس لوحة التحكم (بدل البطاقة المتدرجة) ----------
a=s.index(" <section class=\"hero\">\n  <div class=\"hero-top\">");b=s.index(" <div class=\"dgrid\">",a)
dash='''<div class="pagehead"><div><h2 class="ph-title">لوحة التحكم</h2><div class="ph-sub">${esc(dateTxt)}${USER&&USER.wsName?' · '+esc(USER.wsName):''}</div></div>
 <div class="ph-actions"><button class="btn pri" data-act="open" data-h="#/invform/new">${I('plus')} فاتورة جديدة</button><button class="btn" data-act="open" data-h="#/invform/new?mode=quick">${I('zap')} إدخال سريع</button></div></div>
 <div class="statusline ${CLOUD_STATE.s==='offline'?'off':dc?'pending':''}" data-act="open" data-h="#/devices"><span class="dot"></span>${CLOUD_STATE.s==='offline'?'غير متصل بالإنترنت'+(dc?` · ${dc} تغيير محفوظ على الجهاز`:''):dc?`${dc} تغيير بانتظار المزامنة`:'متزامن مع السحابة'}${S.settings.lastSyncAt?`<span class="muted"> · آخر مزامنة ${esc(new Date(S.settings.lastSyncAt).toLocaleTimeString('ar-OM-u-nu-latn',{hour:'2-digit',minute:'2-digit'}))}</span>`:''}<span style="margin-inline-start:auto">${I('chevron-left')}</span></div>
 ${UPD&&(UPD.webNew||UPD.shellNew)?`<div class="hint info" data-act="updModal" style="cursor:pointer;display:flex;align-items:center;gap:8px">${I('download')} يتوفر تحديث جديد للبرنامج (بناء ${num(UPD.f.web)}). اضغط للتحديث دون إعادة تثبيت.</div>`:''}
 <div class="kpis">
  <div class="kpi" data-act="open" data-h="#/archive"><div class="l"><span class="ico">${I('receipt')}</span>المصروف الفعلي · ${AR_MONTHS[now.getMonth()]}</div><div class="v">${fmt(monthSpent)}</div><div class="d ${delta==null?'muted':delta>0?'delta-up':'delta-down'}">${delta==null?'لا توجد بيانات للمقارنة':`${delta>=0?'▲':'▼'} ${Math.abs(delta).toFixed(0)}% عن نفس الفترة من الشهر الماضي`}</div></div>
  <div class="kpi" data-act="open" data-h="#/projects"><div class="l"><span class="ico">${I('chart-column')}</span>استهلاك الميزانيات</div><div class="v">${util==null?'—':Math.round(util)+'%'}</div>
   ${util==null?'<div class="d muted">لا توجد ميزانيات محددة</div>':`<div class="bar sm"><i class="${level(util)}" style="width:${Math.min(100,util)}%"></i></div><div class="d muted">${compact(totS)} من ${compact(totB)} ${esc(cur())}</div>`}</div>
  <div class="kpi" data-act="open" data-h="#/archive?status=commitment"><div class="l"><span class="ico">${I('hourglass')}</span>التزامات وعربون</div><div class="v">${fmt(committed)}</div><div class="d muted">لا تدخل في المصروف الفعلي</div></div>
  <div class="kpi" data-act="open" data-h="#/debts"><button class="eye" data-act="toggleMask" title="إخفاء/إظهار المبالغ">${I(masked()?'eye':'eye-off')}</button><div class="l"><span class="ico">${I('hand-coins')}</span>ديون مستحقة لي</div><div class="v">${masked()?'****':fmt(outstanding)}</div><div class="d muted">${masked()?'مخفية':`${openRecs().length} سجل مفتوح`}</div></div>
 </div>
'''
s=s[:a]+dash+s[b:]
# حالة فارغة
a=s.index("html:`<section class=\"hero\"><div class=\"hero-fig\"><div class=\"l\">مرحباً بك في فواتيري</div>");b=s.index("</section>`};",a)+len("</section>`};")
s=s[:a]+'''html:`<div class="pagehead"><div><h2 class="ph-title">مرحباً بك في فواتيري</h2><div class="ph-sub">ابدأ بإنشاء مشروع وبنوده، ثم أضف الفواتير مع صورها.</div></div></div>
 <div class="card empty"><div class="emptyic">${I('folder-open')}</div><h3>لا توجد بيانات بعد</h3><p class="small">أنشئ مشروعاً لتتبع ميزانيته، أو أضف فاتورة مباشرة، أو سجّل ديناً مستحقاً لك.</p>
 <div class="btns" style="justify-content:center"><button class="btn pri" data-act="newProject">${I('plus')} مشروع جديد</button><button class="btn" data-act="open" data-h="#/invform/new">فاتورة جديدة</button><button class="btn" data-act="open" data-h="#/debtform/new">تسجيل دين</button><button class="btn ghost" data-act="demo">تحميل بيانات تجريبية</button></div></div>`};'''+s[b:]
# التحية: بدون اسم مع رموز
rrep(r"const h=now\.getHours\(\),greet=\(h<12\?'صباح الخير':h<18\?'نهارك سعيد':'مساء الخير'\)\+\(USER\?'، '\+USER\.displayName\.split\(' '\)\[0\]:''\);","")

# ---------- إزالة بقية الإيموجي (نصوص الأزرار والرسائل والعناوين) ----------
E='[\U0001F300-\U0001FAFF☀-➿⬀-⯿＋⏩-⏺⌚⌛↩↪⤴⤵⬅-⬇]'
KEEP=set('▲▼✓←→↑↓●○')
s=re.sub('('+E+')️? ?',lambda m:m.group(0) if m.group(1) in KEEP else '',s)
s=s.replace('️','')
left=[c for c in re.findall(E,s) if c not in KEEP]
if left: sys.exit('LEFT '+''.join(sorted(set(left))))
open(P,'w',encoding='utf-8').write(s);print('icons/emoji pass ok')

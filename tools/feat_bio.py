#!/usr/bin/env python3
# واجهة ترحيبية (شرائح تعريفية لأول مرة + شاشة ترحيب عند الفتح) والدخول بالبصمة أو الوجه في تطبيق الهاتف
import sys
P = 'web/src.html'
s = open(P, encoding='utf8').read()

def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        sys.exit(f'expected {count} got {n}: {old[:100]!r}')
    s = s.replace(old, new)

rep('<div id="auth" class="authscr"></div>', '<div id="auth" class="authscr"></div><div id="welcome" class="welcomescr" role="dialog" aria-modal="true" aria-label="الترحيب"></div>')
rep("'seqResetV15','seqResetV16'];", "'seqResetV15','seqResetV16','bioLock','welcomeSeen'];")

MOD = r"""
/* ================= الترحيب والدخول بالبصمة أو الوجه ================= */
/* البصمة/الوجه تفتح قفل التطبيق على هذا الجهاز فقط (لا تُستخدم كلمة مرور الحساب). يُقبل الوجه لأن أندرويد يصنّفه «ضعيفاً»
   في أغلب هواتف سامسونج، ويُسمح برمز قفل الهاتف بديلاً حتى لا يُحبس المستخدم خارج التطبيق. */
const BIO=()=>PLAT==='mobile'?CAP('BiometricAuthNative'):null;
let BIO_OK_AT=0;
async function bioInfo(){const B=BIO();if(!B)return null;try{return await B.checkBiometry()}catch(_){return null}}
async function bioAuth(reason){const B=BIO();if(!B)return{ok:false,code:'unavailable'};
 try{await B.internalAuthenticate({reason:reason||'تحقق من هويتك لفتح فواتيري',androidTitle:'فتح فواتيري',androidSubtitle:'البصمة أو الوجه',cancelTitle:'إلغاء',allowDeviceCredential:true,androidConfirmationRequired:false,androidMaxAttempts:5,androidBiometryStrength:0});BIO_OK_AT=Date.now();return{ok:true}}
 catch(e){return{ok:false,code:e&&e.code,msg:e&&e.message}}}
const appLockOn=()=>!!(S.settings.appPinHash||(PLAT==='mobile'&&S.settings.bioLock&&BIO()));
const greet=()=>{const h=new Date().getHours();return h<12?'صباح الخير':'مساء الخير'};
const longDate=()=>new Intl.DateTimeFormat('ar-OM-u-nu-latn',{weekday:'long',day:'numeric',month:'long',year:'numeric'}).format(new Date());
function unlockGate(){return new Promise(async res=>{const bio=PLAT==='mobile'&&S.settings.bioLock&&BIO(),pin=!!S.settings.appPinHash;
 if(!bio){await pinPrompt('فواتيري مقفل','appPinHash',{cancelable:false,sub:'أدخل رمز PIN لفتح التطبيق'});return res(true)}
 if(Date.now()-BIO_OK_AT<5000)return res(true);
 const w=$('#welcome');const nm=String((USER&&(USER.displayName||USER.name))||'').trim().split(/\s+/)[0]||'';
 w.className='welcomescr open';
 w.innerHTML=`<div class="wl-top"><div class="wl-logo">${I('receipt-text')}</div><div class="wl-app">فواتيري</div></div>
 <div class="wl-mid"><div class="wl-hi">${greet()}${nm?'، '+esc(nm):''}</div><div class="wl-date">${esc(longDate())}</div></div>
 <div class="wl-bot"><button class="wl-bio" id="wlBio" aria-label="افتح بالبصمة أو الوجه">${I('fingerprint')}</button><div class="wl-hint" id="wlHint" aria-live="polite">افتح بالبصمة أو الوجه</div>
 ${pin?'<button class="wl-link" id="wlPin">استخدم رمز PIN</button>':''}</div>`;
 const done=()=>{w.className='welcomescr';w.innerHTML='';res(true)};
 let busy=false;
 const tryBio=async()=>{if(busy)return;busy=true;const h=$('#wlHint');if(h)h.textContent='جارٍ التحقق…';const r=await bioAuth();busy=false;if(r.ok)return done();
  const h2=$('#wlHint');if(h2)h2.textContent=r.code==='biometryLockout'?'توقّفت البصمة مؤقتاً بعد محاولات كثيرة. اضغط الرمز واستخدم رمز قفل الهاتف':/cancel/i.test(r.code||'')?'اضغط الرمز لفتح التطبيق':'تعذّر التحقق. اضغط الرمز للمحاولة مرة أخرى'};
 $('#wlBio').onclick=tryBio;
 if(pin)$('#wlPin').onclick=async()=>{w.classList.remove('open');const ok=await pinPrompt('فواتيري مقفل','appPinHash',{cancelable:true,sub:'أدخل رمز PIN لفتح التطبيق'});if(ok)done();else w.classList.add('open')};
 setTimeout(tryBio,400)})}
function introSlides(){return new Promise(async res=>{const inf=await bioInfo();const canBio=!!(inf&&inf.isAvailable);const w=$('#welcome');let i=0;
 const SL=[{ic:'receipt-text',t:'أهلاً بك في فواتيري',d:'كل فواتيرك ومصروفاتك في مكان واحد. صوّر الفاتورة، ويحفظها البرنامج مرتبة حسب المشروع والبند.'},
  {ic:'chart-column',t:'مشاريعك تحت السيطرة',d:'تابع الصرف على كل مشروع وبند، مع تنبيه قبل تجاوز الميزانية، ومقارنة أسعار المواد بين الموردين.'},
  {ic:'calendar-check',t:'الإيجارات والفواتير الشهرية',d:'اعرف من دفع الإيجار ومن تأخر، وما المستحق عليك هذا الشهر، وأرسل التذكير عبر واتساب بضغطة.'},
  {ic:canBio?'fingerprint':'shield-check',t:'آمن ومتزامن',d:canBio?'بياناتك محفوظة في حسابك وتتزامن بين الهاتف والكمبيوتر، ويُفتح التطبيق ببصمتك أو وجهك.':'بياناتك محفوظة في حسابك وتتزامن بين الهاتف والكمبيوتر، مع نسخ احتياطي تلقائي على هاتفك.'}];
 w.className='welcomescr intro open';
 w.innerHTML=`<div class="in-skip"><button class="wl-link" id="inSkip">تخطي</button></div>
 <div class="in-view"><div class="in-track" id="inTrack">${SL.map((x,k)=>`<section class="in-slide" aria-hidden="${k?'true':'false'}"><div class="in-art">${I(x.ic)}</div><h2>${x.t}</h2><p>${x.d}</p></section>`).join('')}</div></div>
 <div class="in-dots" id="inDots">${SL.map((_,k)=>`<i class="${k?'':'on'}"></i>`).join('')}</div><div class="in-act" id="inAct"></div>`;
 const finish=async()=>{S.settings.welcomeSeen=true;await saveSettings();w.className='welcomescr';w.innerHTML='';res(true)};
 const go2=k=>{i=Math.max(0,Math.min(SL.length-1,k));$('#inTrack').style.transform=`translateX(${i*100}%)`;$$('#inDots i').forEach((d,j)=>d.classList.toggle('on',j===i));$$('#inTrack .in-slide').forEach((d,j)=>d.setAttribute('aria-hidden',j===i?'false':'true'));
  $('#inSkip').style.visibility=i<SL.length-1?'visible':'hidden';const last=i===SL.length-1;
  $('#inAct').innerHTML=!last?'<button class="btn pri big" id="inNext">التالي</button>':canBio&&!S.settings.bioLock?`<button class="btn pri big" id="inBio">${I('fingerprint')} تفعيل الدخول بالبصمة أو الوجه</button><button class="wl-link dark" id="inDone">ليس الآن</button>`:'<button class="btn pri big" id="inDone">ابدأ الآن</button>';
  const n=$('#inNext');if(n)n.onclick=()=>go2(i+1);const d=$('#inDone');if(d)d.onclick=finish;
  const b=$('#inBio');if(b)b.onclick=async()=>{const r=await bioAuth('أكّد هويتك لتفعيل الدخول بالبصمة أو الوجه');if(r.ok){S.settings.bioLock=true;toast('تم تفعيل الدخول بالبصمة أو الوجه');finish()}else toast('لم يكتمل التحقق. يمكنك تفعيلها لاحقاً من الإعدادات')}};
 $('#inSkip').onclick=finish;
 let x0=null;const v=w.querySelector('.in-view');v.addEventListener('touchstart',e=>{x0=e.touches[0].clientX},{passive:true});
 v.addEventListener('touchend',e=>{if(x0==null)return;const dx=e.changedTouches[0].clientX-x0;x0=null;if(dx>45)go2(i+1);else if(dx<-45)go2(i-1)});
 go2(0)})}
"""
rep("\n/* ================= الإيجارات (المداخيل) ================= */", MOD + "\n/* ================= الإيجارات (المداخيل) ================= */")

# ---------- القفل والإقلاع ----------
rep("async function lockApp(){if(!S.settings.appPinHash||appLocked)return;appLocked=true;recUnlocked=false;closeModal();await pinPrompt('فواتيري مقفل','appPinHash',{cancelable:false,sub:'أدخل رمز PIN لفتح التطبيق'});appLocked=false;render(true)}",
    "async function lockApp(){if(!appLockOn()||appLocked)return;appLocked=true;recUnlocked=false;closeModal();await unlockGate();appLocked=false;render(true)}")
rep("async function unlockRec(){const ok=", "async function unlockRec(){if(PLAT==='mobile'&&S.settings.bioLock&&BIO()){const r=await bioAuth('افتح قسم الديون');if(r.ok){recUnlocked=true;render(true);return true}}const ok=")
rep(" await ensureLogin();buildSideNav();\n if(S.settings.appPinHash){appLocked=true;$('#view').innerHTML='';await pinPrompt('فواتيري مقفل','appPinHash',{cancelable:false,sub:'أدخل رمز PIN لفتح التطبيق'});appLocked=false}",
    " if(PLAT==='mobile'&&!S.settings.welcomeSeen)await introSlides();\n await ensureLogin();buildSideNav();\n if(appLockOn()){appLocked=true;$('#view').innerHTML='';await unlockGate();appLocked=false}")
rep("$('#lockBtn').hidden=!(S.settings.appPinHash||(S.settings.recPinHash&&recUnlocked));", "$('#lockBtn').hidden=!(appLockOn()||(S.settings.recPinHash&&recUnlocked));")
rep("lockNow:()=>{recUnlocked=false;if(S.settings.appPinHash)lockApp();", "lockNow:()=>{recUnlocked=false;if(appLockOn())lockApp();")

# ---------- الإعدادات ----------
rep("""<div class="card"><h3>الأمان والخصوصية</h3>
 <div class="li" style="cursor:default"><div class="grow"><b>قفل التطبيق العام (PIN)</b>""",
    """<div class="card"><h3>الأمان والخصوصية</h3>
 ${PLAT==='mobile'?`<div class="li" style="cursor:default"><div class="thumb">${I('fingerprint')}</div><div class="grow"><b>الدخول بالبصمة أو الوجه</b><div class="small muted">${BIO()?'يُطلب عند فتح التطبيق وبعد دقيقة من مغادرته، ويفتح قسم الديون المحمي. إن تعذّرت البصمة يمكنك استخدام رمز قفل الهاتف.':'تحتاج تحديث التطبيق نفسه إلى الإصدار 1.6 من «التحديثات».'}</div></div>${s.bioLock?'<button class="btn sm danger" data-act="bioToggle">إيقاف</button>':`<button class="btn sm pri" data-act="bioToggle" ${BIO()?'':'disabled'}>تفعيل</button>`}</div>`:''}
 <div class="li" style="cursor:default"><div class="grow"><b>قفل التطبيق العام (PIN)</b>""")
rep(" lockNow:()=>{", r""" bioToggle:async()=>{if(S.settings.bioLock){if(!await ask('إيقاف الدخول بالبصمة أو الوجه؟ سيفتح التطبيق دون تحقق إلا إذا فعّلت رمز PIN.',{ok:'إيقاف',danger:true}))return;S.settings.bioLock=false;await saveSettings();toast('أُوقف الدخول بالبصمة');return rerender()}
  if(!BIO())return toast('هذه الميزة تحتاج تحديث التطبيق نفسه إلى الإصدار 1.6');
  const inf=await bioInfo();if(inf&&!inf.isAvailable){await ask(inf.deviceIsSecure?'لم تُسجَّل بصمة أو وجه في الهاتف بعد.<br><br>سجّلها من: <b>الإعدادات ← الأمان والخصوصية ← المقاييس الحيوية</b>، ثم عُد وفعّل الميزة.':'الهاتف لا يحتوي قفل شاشة.<br><br>فعّل قفل الشاشة والبصمة أو الوجه من: <b>الإعدادات ← الأمان والخصوصية ← المقاييس الحيوية</b>.',{ok:'حسناً'});return}
  const r=await bioAuth('أكّد هويتك لتفعيل الدخول بالبصمة أو الوجه');if(!r.ok)return toast('لم يكتمل التحقق، فلم تُفعَّل الميزة');
  S.settings.bioLock=true;await saveSettings();toast('تم تفعيل الدخول بالبصمة أو الوجه');rerender()},
 showIntro:async()=>{await introSlides();rerender()},
 lockNow:()=>{""")
# رابط لإعادة عرض الشرائح من «المزيد» (للهاتف)
rep("فواتيري 1.5 · بناء ${APP_BUILD}", "فواتيري 1.6 · بناء ${APP_BUILD}${PLAT==='mobile'?' · <a href=\"javascript:void 0\" data-act=\"showIntro\">جولة تعريفية</a>':''}")

CSS = r"""
/* ===== الترحيب والبصمة ===== */
.welcomescr{position:fixed;inset:0;z-index:145;display:none;flex-direction:column;color:#fff;background:linear-gradient(165deg,#0f766e 0%,#0b5650 60%,#083b37 100%);padding:calc(env(safe-area-inset-top,0px) + 18px) 24px calc(env(safe-area-inset-bottom,0px) + 22px);overflow:hidden;user-select:none}
.welcomescr.open{display:flex}
.wl-top{display:flex;align-items:center;gap:12px;justify-content:center;margin-top:7vh}
.wl-logo{width:54px;height:54px;border-radius:15px;background:rgba(255,255,255,.12);border:1px solid rgba(255,255,255,.18);display:grid;place-items:center}.wl-logo .i{width:28px;height:28px}
.wl-app{font-size:23px;font-weight:700;letter-spacing:.2px}
.wl-mid{flex:1;display:flex;flex-direction:column;justify-content:center;text-align:center}
.wl-hi{font-size:27px;font-weight:700}.wl-date{opacity:.78;margin-top:8px;font-size:15px}
.wl-bot{display:flex;flex-direction:column;align-items:center;gap:12px;margin-bottom:5vh}
.wl-bio{width:86px;height:86px;border-radius:50%;border:1.5px solid rgba(255,255,255,.35);background:rgba(255,255,255,.08);color:#fff;display:grid;place-items:center;cursor:pointer;transition:background .15s}
.wl-bio .i{width:44px;height:44px;stroke-width:1.5}.wl-bio:active{background:rgba(255,255,255,.2)}
.wl-hint{font-size:14px;opacity:.85;min-height:22px;text-align:center;max-width:300px}
.wl-link{background:none;border:0;color:#fff;opacity:.9;font:inherit;font-size:14.5px;padding:10px;cursor:pointer;text-decoration:underline;text-underline-offset:5px}
.welcomescr.intro{background:var(--bg);color:var(--ink)}.welcomescr.intro .wl-link{color:var(--muted);text-decoration:none}
.in-skip{display:flex;justify-content:flex-end;min-height:44px}
.in-view{flex:1;overflow:hidden;display:flex;align-items:center}
.in-track{display:flex;width:100%;transition:transform .35s cubic-bezier(.2,.7,.2,1)}
.in-slide{flex:0 0 100%;display:flex;flex-direction:column;align-items:center;text-align:center;padding:0 6px}
.in-art{width:136px;height:136px;border-radius:38px;background:var(--pri2);color:var(--pri);display:grid;place-items:center;margin-bottom:30px}
.in-art .i{width:64px;height:64px;stroke-width:1.5}
.in-slide h2{font-size:23px;margin:0 0 12px}.in-slide p{color:var(--muted);line-height:1.85;margin:0;max-width:340px;font-size:15.5px}
.in-dots{display:flex;gap:6px;justify-content:center;margin:20px 0 22px}.in-dots i{width:7px;height:7px;border-radius:99px;background:var(--line2);transition:width .25s,background .25s}.in-dots i.on{width:24px;background:var(--pri)}
.in-act{display:flex;flex-direction:column;gap:6px;align-items:stretch;min-height:104px}
.btn.big{height:52px;font-size:16px;justify-content:center;border-radius:10px}
html.dark .welcomescr.intro .btn.pri{color:#06201d}
"""
i = s.index('</style>'); s = s[:i] + CSS + s[i:]
open(P, 'w', encoding='utf8').write(s)
print('ok bio')

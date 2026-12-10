#!/usr/bin/env python3
# 1.8 (1ج): تقارير الأعطال التلقائية + صفحة «فحص الجهاز»
import sys
P='web/src.html';s=open(P,encoding='utf8').read()
def rep(o,n,c=1):
    global s
    k=s.count(o)
    if k!=c: sys.exit(f'expected {c} got {k}: {o[:100]!r}')
    s=s.replace(o,n)
rep("f(f){e.preventDefault();try{Promise.resolve(f(el,e)).catch(err=>{console.error(err);toast(''+(err&&err.message||err))})}catch(err){console.error(err);toast(''+(err&&err.message||err))}",
    "f(f){e.preventDefault();try{Promise.resolve(f(el,e)).catch(err=>{console.error(err);reportErr(err,'act:'+el.dataset.act);toast(''+(err&&err.message||err))})}catch(err){console.error(err);reportErr(err,'act:'+el.dataset.act);toast(''+(err&&err.message||err))}")
rep("case 'cheques':v=vCheques(q);break;", "case 'cheques':v=vCheques(q);break;case 'diag':v=vDiag();break;")
MOD=r"""
/* ================= تقارير الأعطال (بلا بيانات مالية) ================= */
const ERRQ=[],ERRSEEN=new Set();let ERRT=null;
function reportErr(e,ctx){try{if(S.settings&&S.settings.errReports===false)return;const msg=String((e&&(e.message||e.reason))||e||'').slice(0,500);if(!msg||/ResizeObserver|Script error|AbortError|NetworkError|Failed to fetch|cancel/i.test(msg))return;
 const stack=String((e&&e.stack)||'').slice(0,2000);const sig=msg+'|'+stack.split('\n')[1];if(ERRSEEN.has(sig))return;ERRSEEN.add(sig);
 ERRQ.push({msg:(ctx?ctx+' · ':'')+msg,stack,route:String(location.hash||'').replace(/[0-9a-f]{8}-[0-9a-f-]{20,}/gi,':id').replace(/=[^&]*/g,'=').slice(0,120),build:String(APP_BUILD),plat:PLAT,ua:navigator.userAgent.slice(0,160)});
 clearTimeout(ERRT);ERRT=setTimeout(flushErr,4000)}catch(_){}}
async function flushErr(){if(!ERRQ.length||!navigator.onLine)return;const rows=ERRQ.splice(0,20);try{await rpc('fw_report',{p_token:(typeof cloudTok==='function'&&cloudTok())||'',p_rows:rows},{timeout:15000})}catch(_){}}
window.addEventListener('error',e=>reportErr(e.error||e.message));window.addEventListener('unhandledrejection',e=>reportErr(e.reason));

/* ================= فحص الجهاز ================= */
async function diagRun(){const R=[];const row=(name,st,txt,act)=>R.push({name,st,txt,act});const el=$('#diagBox');
 row('الإصدار',['ok'],`واجهة بناء ${APP_BUILD} · ${PLAT==='mobile'?'تطبيق أندرويد':PLAT==='desktop'?'برنامج وندوز':'متصفح'}`);
 if(PLAT==='mobile'){try{const i=await CAP('App').getInfo();row('التطبيق الأصلي',[num(i.build)>=170?'ok':'warn'],`الإصدار ${i.version} (${i.build})${num(i.build)<170?' · ثبّت أحدث APK لتعمل الإشعارات والصوت':''}`)}catch(_){row('التطبيق الأصلي',['warn'],'تعذّرت القراءة')}}
 if(PLAT==='desktop'){try{const u=await window.fawateerDesktop.updCheck();row('البرنامج الأصلي',['ok'],'الإصدار '+((u&&u.desktop&&u.desktop.current)||NET?.version||'—'))}catch(_){row('البرنامج الأصلي',['ok'],'الإصدار '+(NET?.version||'—'))}
  row('النسخ التلقائي',[window.fawateerDesktop.bkSave?'ok':'warn'],window.fawateerDesktop.bkSave?'متاح':'يحتاج تحديث البرنامج إلى 1.5 أو أحدث')}
 try{const e=await navigator.storage.estimate();row('التخزين',['ok'],`المستخدم ${fsize(e.usage||0)} من ${fsize(e.quota||0)}`)}catch(_){}
 row('البيانات',['ok'],COLLS.filter(c=>c!=='users').map(c=>`${L.coll[c]||c}: ${live(c).length}`).join(' · '));
 if(cloudTok()){const t0=performance.now();try{await rpc('fw_ping',{},{timeout:15000});row('السحابة',['ok'],`متصلة · زمن الاستجابة ${Math.round(performance.now()-t0)} ملّي ثانية · آخر مزامنة ${S.settings.lastSyncAt?dt16(S.settings.lastSyncAt):'—'}`)}catch(e){row('السحابة',['bad'],'لا تستجيب: '+(e.message||e))}}
 else row('السحابة',['warn'],'غير مسجّل في حساب سحابي');
 if(PLAT==='mobile'){
  const bi=await bioInfo();row('البصمة أو الوجه',[!BIO()?'warn':bi&&bi.isAvailable?'ok':'warn'],!BIO()?'غير متاحة في هذا الإصدار':bi&&bi.isAvailable?`متاحة${S.settings.bioLock?' · مفعّلة':' · غير مفعّلة'}`:'لم تُسجَّل بصمة أو وجه في الهاتف',BIO()?['diagBio','تجربة']:null);
  const N=LN();if(N){let p='—',pend=0;try{p=(await N.checkPermissions()).display;pend=((await N.getPending()).notifications||[]).length}catch(_){}row('الإشعارات',[p==='granted'&&S.settings.notifs?'ok':'warn'],p==='granted'?`مسموحة · ${pend} تذكير مجدول${S.settings.notifs?'':' · التذكيرات موقوفة'}`:'غير مسموحة',['notifTest','تجربة'])}else row('الإشعارات',['warn'],'غير متاحة في هذا الإصدار');
  const SP=SRN();if(SP){let a=false,p='—';try{a=(await SP.available()).available;p=(await SP.checkPermissions()).speechRecognition}catch(_){}row('الإدخال بالصوت',[a?'ok':'bad'],a?`متاح · إذن الميكروفون: ${p==='granted'?'مسموح':'لم يُطلب بعد'}`:'غير متاح: ثبّت تطبيق Google أو حدّثه',a?['voice','تجربة']:null)}else row('الإدخال بالصوت',['warn'],'غير متاح في هذا الإصدار');
  try{const Fs=CAP('Filesystem');await Fs.writeFile({path:'diag.txt',data:'ok',directory:'DATA',encoding:'utf8'});const r=await Fs.readFile({path:'diag.txt',directory:'DATA',encoding:'utf8'});row('ملفات التطبيق',[r.data==='ok'?'ok':'bad'],r.data==='ok'?'القراءة والكتابة تعمل':'خلل')}catch(e){row('ملفات التطبيق',['bad'],String(e.message||e))}}
 row('النسخ الاحتياطي',[backupAgeDays()<=14?'ok':'warn'],backupAgeDays()>=9999?'لم تُنشأ نسخة بعد':`آخر نسخة قبل ${backupAgeDays()} يوم`);
 window._diag=R;if(el)el.innerHTML=R.map(x=>`<div class="li" style="cursor:default"><span class="dg ${x.st[0]}">${I(x.st[0]==='ok'?'circle-check':x.st[0]==='bad'?'octagon-x':'triangle-alert')}</span><div class="grow"><div class="t">${esc(x.name)}</div><div class="small muted">${esc(x.txt)}</div></div>${x.act?`<button class="btn sm" data-act="${x.act[0]}">${x.act[1]}</button>`:''}</div>`).join('')}
function vDiag(){setTimeout(diagRun,0);return{title:'فحص الجهاز',back:true,tab:'more',html:`<div class="hint info small">يفحص هذا الجهاز وميزاته. إن ظهرت مشكلة، اضغط «نسخ التقرير» وأرسله لمن يدعمك فنياً. لا يحتوي التقرير على أي بيانات مالية.</div>
 <div class="card" id="diagBox"><div class="small muted">جارٍ الفحص…</div></div>
 <div class="btns"><button class="btn" data-act="diagAgain">${I('refresh-cw')} إعادة الفحص</button><button class="btn pri" data-act="diagCopy">${I('copy')} نسخ التقرير</button></div>
 <div class="card"><label class="chk" style="margin:0"><input type="checkbox" id="st_err" ${S.settings.errReports===false?'':'checked'}> إرسال تقارير الأعطال تلقائياً لتحسين البرنامج (نص الخطأ وموضعه فقط، دون أي بيانات مالية)</label></div>`}}
"""
rep("\n/* ================= إشعارات الهاتف المحلية ================= */", MOD+"\n/* ================= إشعارات الهاتف المحلية ================= */")
rep(" voice:()=>{", r""" diagAgain:()=>{$('#diagBox').innerHTML='<div class="small muted">جارٍ الفحص…</div>';diagRun()},
 diagCopy:async()=>{const t='فحص جهاز فواتيري · '+nowISO()+'\n'+(window._diag||[]).map(x=>`${x.st[0]==='ok'?'✔':x.st[0]==='bad'?'✘':'!'} ${x.name}: ${x.txt}`).join('\n');try{await navigator.clipboard.writeText(t);toast('نُسخ التقرير')}catch(_){window._stmt=t;openModal(`<h3>تقرير الفحص</h3><textarea style="min-height:240px" readonly>${esc(t)}</textarea><div class="btns"><button class="btn" data-act="close">إغلاق</button></div>`)}},
 diagBio:async()=>{const r=await bioAuth('تجربة البصمة أو الوجه');toast(r.ok?'نجح التحقق':'لم يكتمل: '+(r.code||''))},
 voice:()=>{""")
rep(" if(t.id==='st_nh'){", " if(t.id==='st_err'){S.settings.errReports=t.checked;await saveSettings();return}\n if(t.id==='st_nh'){")
rep("'notifs','notifHour','notifAsked','dismissedAlerts'];", "'notifs','notifHour','notifAsked','dismissedAlerts','errReports'];")
# روابط: المزيد + الإعدادات
rep("""['#/forecast','trending-up','توقّع السيولة و«ماذا لو»',""", """['#/diag','shield-check','فحص الجهاز','يتأكد من عمل البصمة والإشعارات والصوت والسحابة والنسخ'],['#/forecast','trending-up','توقّع السيولة و«ماذا لو»',""")
CSS=r"""
.dg{width:34px;height:34px;border-radius:8px;display:grid;place-items:center;flex:none}.dg .i{width:19px;height:19px}.dg.ok{color:var(--ok);background:#ecfdf3}.dg.warn{color:var(--warn);background:#fffaeb}.dg.bad{color:var(--bad);background:#fef3f2}
html.dark .dg.ok{background:#0f2e22}html.dark .dg.warn{background:#33240f}html.dark .dg.bad{background:#3a1712}
"""
i=s.index('</style>');s=s[:i]+CSS+s[i:]
open(P,'w',encoding='utf8').write(s);print('ok diag')

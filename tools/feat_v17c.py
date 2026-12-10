#!/usr/bin/env python3
# 1.7 (ج): إشعارات الهاتف المحلية + الإدخال بالصوت (أو بجملة مكتوبة) مع محلل عربي للمبالغ والجهات
import sys
P = 'web/src.html'
s = open(P, encoding='utf8').read()

def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        sys.exit(f'expected {count} got {n}: {old[:110]!r}')
    s = s.replace(old, new)

# ---------- أزرار الدخول ----------
rep('<div id="cmdHost"></div><button data-act="lockNow" id="lockBtn"',
    '<div id="cmdHost"></div><button data-act="voice" id="micBtn" hidden title="إدخال بالصوت" aria-label="إدخال بالصوت"><svg class="i " aria-hidden="true"><use href="#i-mic"/></svg></button><button data-act="lockNow" id="lockBtn"')
rep("""<button class="btn sm" data-act="open" data-h="#/debtform/new" title="Ctrl+D">${I('hand-coins')}<span class="lbl"> دين جديد</span></button>""",
    """<button class="btn sm" data-act="open" data-h="#/debtform/new" title="Ctrl+D">${I('hand-coins')}<span class="lbl"> دين جديد</span></button><button class="btn sm" data-act="voice" title="إدخال بجملة (Ctrl+J)">${I('message-circle')}<span class="lbl"> إدخال بجملة</span></button>""")
rep("$('#lockBtn').hidden=!(appLockOn()||(S.settings.recPinHash&&recUnlocked));",
    "$('#lockBtn').hidden=!(appLockOn()||(S.settings.recPinHash&&recUnlocked));const mb=$('#micBtn');if(mb)mb.hidden=!(PLAT==='mobile'||voiceOK())||isDesk();")
rep("['Ctrl+D','دين جديد'],", "['Ctrl+D','دين جديد'],['Ctrl+J','إدخال بجملة'],")
# اختصار Ctrl+J
rep("if(e.altKey&&/^[0-9]$/.test(k)){stop();", "if((e.ctrlKey||e.metaKey)&&!e.shiftKey&&(k==='j'||k==='J'||e.code==='KeyJ')){stop();return ACT.voice()}\n if(e.altKey&&/^[0-9]$/.test(k)){stop();")

# ---------- الحفظ يعيد جدولة الإشعارات ----------
rep("await persist(coll,obj);if(touch&&coll!=='users'&&typeof scheduleSync==='function')scheduleSync();return obj}",
    "await persist(coll,obj);if(touch&&coll!=='users'&&typeof scheduleSync==='function')scheduleSync();if(typeof scheduleNotifs==='function'&&['rentals','recurring','cheques','receivables','contracts','invoices'].includes(coll))scheduleNotifs();return obj}")

# ---------- تعبئة نموذج الفاتورة من الجملة ----------
rep(" const pid=q.p||S.settings.lastProjectId||'';", """ if(window._prefill){const x=window._prefill;window._prefill=null;const f=newForm({...q});return{...f,vendorName:x.vendorName||'',category:x.category||'',totalAmount:x.amount?String(x.amount):'',paymentMethod:x.method||f.paymentMethod,notes:x.note||'',
  items:x.item?[{name:x.item,qty:'',unit:'',price:''}]:[],allocations:[{projectId:x.projectId||f.allocations[0].projectId,budgetItemId:'',amount:''}]}}
 const pid=q.p||S.settings.lastProjectId||'';""")

MOD = r"""
/* ================= إشعارات الهاتف المحلية ================= */
const LN=()=>PLAT==='mobile'?CAP('LocalNotifications'):null;
const nid=k=>{let h=7;for(const ch of k)h=(h*31+ch.charCodeAt(0))|0;return Math.abs(h)%2000000000+1};
function notifPlan(){const H=num(S.settings.notifHour??9)||9;const out=[];const now=Date.now(),lim=now+21*864e5;
 const at=(d,off=0)=>{const x=new Date((d||today())+'T00:00:00');x.setDate(x.getDate()+off);x.setHours(H,0,0,0);return x};
 const add=(key,w,title,body,h)=>{const t=w.getTime();if(t>now+60000&&t<lim)out.push({key,at:w,title,body,h})};
 for(const r of live('rentals')){if(r.endedAt)continue;const c=rentCalc(r);
  for(const x of c.cov){if(x.paid>=c.amt-0.0005)continue;if(dayDiff(x.d)>22)break;const left=r3(c.amt-x.paid);
   if(live('cheques').some(q=>q.rentalId===r.id&&q.dueDate===x.d&&q.status!=='bounced'&&q.status!=='cancelled'))continue;
   add('r1'+r.id+x.d,at(x.d,-1),'إيجار يستحق غداً',`${r.tenantName} · ${rentUnit(r)} · ${mt(left)}`,'#/rent/'+r.id);add('r0'+r.id+x.d,at(x.d),'إيجار مستحق اليوم',`${r.tenantName} · ${rentUnit(r)} · ${mt(left)}`,'#/rent/'+r.id)}
  if(c.status==='late')add('rl'+r.id+today().slice(0,7)+Math.floor(new Date().getDate()/7),at(today(),1),'إيجار متأخر',`${r.tenantName} · متأخرات ${mt(c.arrears)} منذ ${c.lateDays} يوم`,'#/rent/'+r.id)}
 const ms=fcMonths().slice(0,2);for(const r of live('recurring')){if(r.active===false)continue;for(const m of ms){const p=billPeriod(r,m);if(p&&p.st!=='paid'&&p.date>=today())add('b'+r.id+p.date,at(p.date,-1),'فاتورة تستحق غداً',`${r.name} · ${mt(p.amt)}`,'#/bills')}}
 for(const c of live('cheques')){if(!chqOpen(c))continue;if(c.dir==='out')add('qo'+c.id+c.dueDate,at(c.dueDate,-2),'شيك صادر يُصرف بعد يومين',`${c.party} · رقم ${c.number} · ${mt(num(c.amount))} · تأكد من الرصيد`,'#/cheques?dir=out');
  else if(c.status==='held')add('qi'+c.id+c.dueDate,at(c.dueDate),'موعد إيداع شيك',`${c.party} · رقم ${c.number}${c.bank?' · '+c.bank:''} · ${mt(num(c.amount))}`,'#/cheques')}
 for(const r of live('receivables')){if(r.status==='written_off')continue;const c=recCalc(r);if(c.remaining>0&&c.nextDue)add('d'+r.id+c.nextDue,at(c.nextDue),'قسط مستحق لك اليوم',`${r.debtorName} · ${mt(c.nextAmt)}`,'#/debt/'+r.id)}
 for(const k of live('contracts')){const c=kCalc(k);if(c.releaseDate&&!k.retentionReleased)add('k'+k.id+c.releaseDate,at(c.releaseDate,-7),'افحص أعمال المقاول',`تنتهي فترة الصيانة لـ${k.contractor} بعد أسبوع. افحص العيوب قبل الإفراج عن ${mt(c.retHeld)}`,'#/contract/'+k.id)}
 return out.sort((a,b)=>a.at-b.at).slice(0,60)}
let NT_T=null;function scheduleNotifs(){if(!LN())return;clearTimeout(NT_T);NT_T=setTimeout(runNotifs,2500)}
async function runNotifs(){const N=LN();if(!N||S.settings.notifs===false)return 0;try{const p=await N.checkPermissions();if(p.display!=='granted')return 0;
 const pend=await N.getPending();if(pend&&pend.notifications&&pend.notifications.length)await N.cancel({notifications:pend.notifications.map(n=>({id:n.id}))});
 const plan=notifPlan();if(plan.length)await N.schedule({notifications:plan.map(x=>({id:nid(x.key),title:x.title,body:x.body,largeBody:x.body,schedule:{at:x.at,allowWhileIdle:true},extra:{h:x.h},smallIcon:'ic_stat_fawateer',iconColor:'#0F766E'}))});return plan.length}catch(e){console.warn('notifs',e);return 0}}
async function notifPerm(){const N=LN();if(!N)return false;try{let p=await N.checkPermissions();if(p.display!=='granted')p=await N.requestPermissions();return p.display==='granted'}catch(_){return false}}
async function notifBoot(){const N=LN();if(!N)return;try{N.addListener('localNotificationActionPerformed',ev=>{const h=ev&&ev.notification&&ev.notification.extra&&ev.notification.extra.h;if(h)setTimeout(()=>{location.hash=h},300)})}catch(_){}
 if(!S.settings.notifAsked&&S.settings.notifs!==false){S.settings.notifAsked=true;await saveSettings();
  if(await ask(`${I('bell')} <b>تذكيرات حتى والتطبيق مغلق</b><br><br>هل تريد أن يذكّرك فواتيري بمواعيد الإيجارات والفواتير الشهرية والشيكات والأقساط؟ تصلك التذكيرات الساعة 9 صباحاً، ويمكنك تغيير ذلك من الإعدادات.`,{ok:'نعم، فعّل التذكيرات'})){S.settings.notifs=await notifPerm();await saveSettings();if(S.settings.notifs)toast('تم تفعيل التذكيرات')}else{S.settings.notifs=false;await saveSettings()}}
 runNotifs()}
function notifCard(s){if(PLAT!=='mobile')return '';const ok=!!LN();
 return `<div class="li" style="cursor:default"><div class="thumb">${I('bell')}</div><div class="grow"><b>تذكيرات الهاتف</b><div class="small muted">${ok?'الإيجارات والفواتير الشهرية والشيكات والأقساط ومواعيد الضمان، حتى والتطبيق مغلق.':'تحتاج تحديث التطبيق نفسه إلى الإصدار 1.7.'}</div>
 ${ok&&s.notifs?`<div class="row" style="margin-top:6px;align-items:center"><span class="small">وقت التذكير</span><select id="st_nh" style="width:auto;min-width:150px">${opts({'7':'7 صباحاً','8':'8 صباحاً','9':'9 صباحاً','10':'10 صباحاً','12':'12 ظهراً','18':'6 مساءً','20':'8 مساءً'},String(s.notifHour??9))}</select><button class="btn sm" data-act="notifTest">تجربة</button></div>`:''}</div>
 ${s.notifs?'<button class="btn sm danger" data-act="notifToggle">إيقاف</button>':`<button class="btn sm pri" data-act="notifToggle" ${ok?'':'disabled'}>تفعيل</button>`}</div>`}

/* ================= الإدخال بالصوت أو بجملة ================= */
const SRN=()=>PLAT==='mobile'?CAP('SpeechRecognition'):null;
const webSR=()=>PLAT==='browser'?(window.SpeechRecognition||window.webkitSpeechRecognition||null):null;
const voiceOK=()=>!!(SRN()||webSR());
async function listen(){const P=SRN();
 if(P){const a=await P.available();if(!a||!a.available)throw new Error('التعرّف على الكلام غير متاح في هذا الهاتف. تأكد من تثبيت تطبيق Google وتحديثه.');
  let p=await P.checkPermissions();if(p.speechRecognition!=='granted')p=await P.requestPermissions();if(p.speechRecognition!=='granted')throw new Error('اسمح لفواتيري باستخدام الميكروفون من إعدادات الهاتف ← التطبيقات ← فواتيري ← الأذونات');
  const r=await P.start({language:'ar-OM',maxResults:5,prompt:'قل مثلاً: دفعت ٤٥ ريال كهرباء البيت',partialResults:false,popup:true});return(r&&r.matches)||[]}
 const W=webSR();if(W)return new Promise((res,rej)=>{const r=new W();r.lang='ar-OM';r.maxAlternatives=5;r.interimResults=false;r.onresult=e=>res([...e.results[0]].map(x=>x.transcript));r.onerror=e=>rej(new Error(e.error==='not-allowed'?'اسمح للمتصفح باستخدام الميكروفون':'تعذّر التعرّف على الكلام'));r.start()});
 throw new Error('الإدخال بالصوت غير متاح هنا. اكتب الجملة بدلاً من ذلك.')}
const AR_DIG='٠١٢٣٤٥٦٧٨٩',FA_DIG='۰۱۲۳۴۵۶۷۸۹';
function normAr(t){return String(t||'').replace(/[ً-ْـ]/g,'').replace(/[٠-٩]/g,d=>AR_DIG.indexOf(d)).replace(/[۰-۹]/g,d=>FA_DIG.indexOf(d)).replace(/(\d)[٫,](\d)/g,'$1.$2').replace(/[أإآ]/g,'ا').replace(/ى/g,'ي').replace(/ة/g,'ه').replace(/ؤ/g,'و').replace(/[؟?!،,.:؛]+(?!\d)/g,' ').replace(/\s+/g,' ').trim()}
const NW=(()=>{const m={};const set=(ks,v,t)=>ks.split(' ').forEach(k=>m[k]={v,t});
 set('واحد وحده واحده',1,'u');set('اثنين اثنان ثنين اتنين',2,'u');set('ثلاث ثلاثه تلات تلاته',3,'u');set('اربع اربعه',4,'u');set('خمس خمسه',5,'u');set('ست سته',6,'u');set('سبع سبعه',7,'u');set('ثمان ثمانيه ثماني ثمن',8,'u');set('تسع تسعه',9,'u');
 set('عشر عشره',10,'x');set('احدعش حدعش احدعشر',11,'u');set('اثنعش اطنعش اثناعشر',12,'u');
 [['ثلاث',13],['ثلث',13],['تلت',13],['اربع',14],['خمس',15],['ست',16],['سبع',17],['ثمن',18],['ثمان',18],['تسع',19]].forEach(([p,v])=>set(p+'طعش '+p+'تعش',v,'u'));
 set('عشرين',20,'u');set('ثلاثين تلاتين',30,'u');set('اربعين',40,'u');set('خمسين',50,'u');set('ستين',60,'u');set('سبعين',70,'u');set('ثمانين',80,'u');set('تسعين',90,'u');
 set('ميه مئه مائه مية',100,'h');set('ميتين مئتين مائتين ميتان',200,'H');
 [['ثلاث',3],['ثلث',3],['تلت',3],['اربع',4],['خمس',5],['ست',6],['سبع',7],['ثمان',8],['ثمن',8],['تسع',9]].forEach(([p,v])=>set(p+'ميه '+p+'مئه '+p+'مائه',v*100,'H'));
 set('الف',1000,'k');set('الفين',2000,'K');set('الاف',1000,'k');set('نص نصف',.5,'half');set('ربع',.25,'quarter');return m})();
function nwOf(w){if(NW[w])return NW[w];for(const p of ['و','ب','وب'])if(w.startsWith(p)&&NW[w.slice(p.length)])return NW[w.slice(p.length)];return null}
const CURW=/^(و?ريال|ريالات|ر\.?ع|روبيه|بيسه|بيسات|بيزه|درهم)$/;
function parseAmount(t){const tk=t.split(' ');const seqs=[];
 for(let i=0;i<tk.length;i++){let tot=0,cur=0,used=0,last=null,j=i;
  for(;j<tk.length;j++){const w=tk[j];if((w==='و')&&used)continue;const dg=(w.replace(/^و/,'')).match(/^\d+(\.\d+)?$/);
   if(dg){if(used)break;cur=parseFloat(dg[0]);used++;last='d';continue}
   const n=nwOf(w);if(!n)break;if(n.t==='half'||n.t==='quarter'){if(!used)break;cur+=last==='h'||last==='H'?n.v*100:last==='k'||last==='K'?n.v*1000:n.v;used++;j++;break}
   used++;if(n.t==='u')cur+=n.v;else if(n.t==='x')cur=cur>0&&cur<10?cur+10:cur+10;else if(n.t==='h')cur=cur>0&&cur<10?cur*100:cur+100;else if(n.t==='H')cur+=n.v;else if(n.t==='k'){tot+=(cur||1)*1000;cur=0}else if(n.t==='K'){tot+=2000}last=n.t}
  if(used){let v=tot+cur;let k=j;let unit='';if(tk[k]&&CURW.test(tk[k])){unit=tk[k];k++}
   if(!unit&&tk[k]==='و'&&(tk[k+1]==='نص'||tk[k+1]==='نصف')){v+=.5;k+=2}else if(unit&&/ريال/.test(unit)&&(tk[k]==='ونص'||tk[k]==='ونصف'||(tk[k]==='و'&&(tk[k+1]==='نص'||tk[k+1]==='نصف')))){v+=.5;k+=tk[k]==='و'?2:1}
   if(/بي[سز]/.test(unit))v=v/1000;seqs.push({v,unit,i,end:k});i=j-1}}
 if(!seqs.length){const m=t.match(/(^| )ريال (و ?نص|و ?نصف)( |$)/);if(m)return 1.5;if(/(^| )(ريال واحد|بريال)( |$)/.test(t))return 1;return null}
 /* «خمس ريالات و ٥٠٠ بيسه» */
 for(let a=0;a<seqs.length-1;a++)if(/ريال|ر\.?ع/.test(seqs[a].unit)&&/بي[سز]/.test(seqs[a+1].unit)){seqs[a].v+=seqs[a+1].v;seqs.splice(a+1,1)}
 const ok=seqs.filter(x=>!(x.v>=1900&&x.v<=2100&&!x.unit)&&x.v<10000000);const pick=ok.find(x=>x.unit)||ok.sort((a,b)=>b.v-a.v)[0];return pick?r3(pick.v):null}
const BILL_KW={electricity:['كهرباء','كهربا','الكهرباء','الكهربا'],water:['ماء','مويه','مياه','الماء','المويه'],internet:['انترنت','نت','الانترنت','النت','وايفاي','فايبر'],phone:['هاتف','جوال','موبايل','تلفون','فون','رصيد'],gas:['غاز','الغاز'],fuel:['بنزين','ديزل','وقود','بترول','البنزين'],tv:['اشتراك'],rent:['ايجار','الايجار'],loan:['قسط','القسط']};
const INCOME_V=['استلمت','قبضت','دفع لي','دفعلي','سدد','حول لي','حولي','وصلني','عطاني','اعطاني'];
function hasW(t,w){return (' '+t+' ').includes(' '+w+' ')||(' '+t+' ').includes(' ال'+w+' ')||(' '+t+' ').includes(' و'+w+' ')||(' '+t+' ').includes(' ب'+w+' ')||(' '+t+' ').includes(' لل'+w.replace(/^ال/,'')+' ')}
function parseSentence(raw){const t=normAr(raw);const res={raw,t,amount:parseAmount(t),method:null,kind:'expense'};
 res.method=/(نقد|كاش|نقدا)/.test(t)?'cash':/(تحويل|حولت|حواله)/.test(t)?'bank_transfer':/(بطاقه|كارد|فيزا|ماستر)/.test(t)?'card':/شيك/.test(t)?'cheque':null;
 const income=INCOME_V.some(v=>t.includes(v));
 /* مستأجر */
 let bestR=null,bs=0;for(const r of live('rentals').filter(r=>!r.endedAt)){let sc=0;const tn=normAr(r.tenantName);if(tn&&t.includes(tn))sc+=3;else if(tn&&tn.split(' ')[0].length>2&&hasW(t,tn.split(' ')[0]))sc+=2;const un=normAr(r.unitName);if(un&&t.includes(un))sc+=2;const pn=normAr(r.propertyName);if(pn&&t.includes(pn))sc+=1;if(sc>bs){bs=sc;bestR=r}}
 if(bestR&&(income||(bs>=2&&/ايجار/.test(t)))){res.kind='rent';res.rental=bestR;if(!res.amount)res.amount=rentCalc(bestR).arrears||rentCalc(bestR).amt;return res}
 /* فاتورة شهرية */
 const types=Object.entries(BILL_KW).filter(([k,ws])=>ws.some(w=>hasW(t,w))).map(([k])=>k);let bestB=null,bb=0;
 for(const r of live('recurring').filter(r=>r.active!==false)){let sc=0;if(types.includes(r.billType))sc+=2;for(const w of normAr(r.name).split(' '))if(w.length>2&&hasW(t,w.replace(/^ال/,'')))sc+=1;if(sc>bb){bb=sc;bestB=r}}
 if(bestB&&bb>=2&&!income){res.kind='bill';res.bill=bestB;const per=[0,-1,1].map(k=>billPeriod(bestB,addMonths(today(),k).slice(0,7))).find(p=>p&&p.st!=='paid');res.period=per||null;if(!res.amount&&!bestB.variable)res.amount=r3(num(bestB.amount));return res}
 /* مصروف عام */
 const vs=live('vendors').filter(v=>{const n=normAr(v.name);if(n.length>=3&&t.includes(n))return true;const w=n.split(' ');return w.length>=3&&t.includes(w.slice(0,2).join(' '))}).sort((a,b)=>b.name.length-a.name.length);if(vs[0]){res.vendor=vs[0];res.category=vs[0].defaultCategory||''}
 const ps=live('projects').filter(p=>!p.isLocked&&normAr(p.name).length>=3&&t.includes(normAr(p.name).replace(/^ال/,''))).sort((a,b)=>b.name.length-a.name.length);if(ps[0])res.project=ps[0];
 const it=itemNames().filter(n=>normAr(n).length>=3&&t.includes(normAr(n))).sort((a,b)=>b.length-a.length)[0];if(it)res.item=it;
 if(!res.category&&types[0])res.category=BILL_T[types[0]][0];
 if(!res.vendor){const rw=String(raw||'').replace(/[\u064B-\u0652\u0640]/g,'').replace(/[،,.؟?!]/g,' ').replace(/\s+/g,' ');const m=rw.match(/(?:^| )(?:من|عند)\s+((?:محل|شركة|مؤسسة|مكتب|معرض)\s+)?([^\d\s]{2,}(?:\s+[^\d\s]{2,})?)/);
  if(m){const w0=normAr(m[2].split(' ')[0]);if(!nwOf(w0)&&!CURW.test(w0)&&!['ال','اجل','شان'].includes(w0)&&!live('rentals').some(r=>normAr(r.tenantName).startsWith(w0)))res.vendorName=((m[1]||'')+m[2]).trim()}}
 return res}
function voiceResHTML(r){if(!r||!r.t)return '<div class="small muted">اكتب أو قل جملة مثل: «دفعت 45 ريال كهرباء البيت»، «استلمت إيجار أحمد 300»، «اشتريت أسمنت بـ 90 ريال من مؤسسة الأفق لمشروع البيت».</div>';
 const chip=(ic,t)=>`<span class="vchip">${I(ic)}${t}</span>`;const chips=[];
 chips.push(r.amount?chip('banknote',M(r.amount)):`<span class="vchip warn">${I('circle-alert')}لم أتعرّف على المبلغ</span>`);
 if(r.kind==='rent')chips.push(chip('key-round','إيجار: '+esc(r.rental.tenantName)+' · '+esc(rentUnit(r.rental))));
 if(r.kind==='bill')chips.push(chip(billIc(r.bill),'فاتورة شهرية: '+esc(r.bill.name)+(r.period?' · '+esc(r.period.date):'')));
 if(r.vendor||r.vendorName)chips.push(chip('handshake',esc(r.vendor?r.vendor.name:r.vendorName)));if(r.project)chips.push(chip('folder',esc(r.project.name)));if(r.item)chips.push(chip('tag',esc(r.item)));
 if(r.category&&r.kind==='expense')chips.push(chip('receipt-text',esc(r.category)));if(r.method)chips.push(chip('wallet',esc(L.pay[r.method])));
 const act=r.kind==='rent'?`<button class="btn pri" data-act="vcDo" ${r.amount?'':'disabled'}>${I('check')} تسجيل دفعة إيجار ${r.amount?M(r.amount):''}</button>`
  :r.kind==='bill'?(r.period?`<button class="btn pri" data-act="vcDo" ${r.amount?'':'disabled'}>${I('check')} تسجيل دفع ${esc(r.bill.name)}</button>`:'<div class="small muted">لا توجد فترة غير مدفوعة لهذه الفاتورة حالياً.</div>')
  :`<button class="btn pri" data-act="vcDo" ${r.amount?'':'disabled'}>${I('save')} حفظ كمصروف مدفوع</button><button class="btn" data-act="vcForm">فتح النموذج للتعديل</button>`;
 return `<div class="vchips">${chips.join('')}</div><div class="btns" style="margin-top:10px">${act}</div>`}
let VC=null;
function voiceModal(text){VC=parseSentence(text||'');const mic=PLAT==='mobile'?!!SRN():voiceOK();
 openModal(`<h3>${I(mic?'mic':'message-circle')} ${mic?'إدخال بالصوت':'إدخال بجملة'}</h3>
 <div class="vin"><textarea id="vcTxt" rows="2" placeholder="مثال: دفعت 45 ريال كهرباء البيت نقداً">${esc(text||'')}</textarea>${mic?`<button class="vmic" data-act="vcListen" title="تحدّث" aria-label="تحدّث">${I('mic')}</button>`:''}</div>
 <div id="vcRes" aria-live="polite">${voiceResHTML(VC)}</div>`);setTimeout(()=>{const x=$('#vcTxt');if(x&&!text&&!mic)x.focus()},60)}
async function vcListen(){try{const m=await listen();if(!m.length)return toast('لم أسمع شيئاً، حاول مرة أخرى');
  const best=m.map(x=>({x,r:parseSentence(x)})).sort((a,b)=>(!!b.r.amount-!!a.r.amount)||((b.r.kind!=='expense')-(a.r.kind!=='expense')))[0];
  if($('#vcTxt')){$('#vcTxt').value=best.x;VC=best.r;$('#vcRes').innerHTML=voiceResHTML(VC)}else voiceModal(best.x)}
 catch(e){const msg=String(e&&e.message||e);if(!/cancel/i.test(msg))toast(msg)}}
async function vcDo(){const r=VC;if(!r||!r.amount)return;
 if(r.kind==='rent'){const x=clone(r.rental);const p={id:uid('rpay'),date:today(),amount:r.amount,paymentMethod:r.method||'cash',notes:'بالصوت'};x.payments=[...(x.payments||[]),p];await commit('rentals',x,`تم تسجيل دفعة ${mt(r.amount)}`);closeModal();rerender();receiptModal(byId('rentals',x.id),p);return}
 if(r.kind==='bill'&&r.period){const inv0=await ensureBillInv(r.bill,r.period.date);if(!inv0)return;const inv=clone(inv0);const lr=lockReason(inv.date,inv.allocations);if(lr)return toast(lr);
  Object.assign(inv,{totalAmount:r.amount,exchangeRate:1,currency:S.settings.currency,status:'paid',estimated:false,paidAt:today(),paymentMethod:r.method||r.bill.paymentMethod||inv.paymentMethod});if((inv.allocations||[]).length===1)inv.allocations[0].amount=r.amount;
  await commit('invoices',inv,`سُجّلت ${r.bill.name} مدفوعة · ${mt(r.amount)}`);closeModal();rerender();return}
 const al=r.project?[{projectId:r.project.id,budgetItemId:null,amount:r.amount}]:[];const lr=lockReason(today(),al);if(lr)return toast(lr);
 let v=r.vendor||null;const vn=v?v.name:(r.vendorName||'');if(!v&&vn){v=live('vendors').find(x=>norm(x.name)===norm(vn));if(!v){v={id:uid('vendor'),name:vn,phone:'',defaultCategory:r.category||'',contractTotal:0,notes:''};await save('vendors',v)}}
 const inv={id:uid('inv'),vendorId:v?v.id:null,vendorName:vn,category:r.category||'',invoiceNumber:'',date:today(),totalAmount:r.amount,subtotalAmount:null,taxAmount:null,currency:S.settings.currency,exchangeRate:1,paymentMethod:r.method||'cash',status:'paid',needsReview:!vn&&!r.category,
  tags:['إدخال صوتي'],pettyCashId:null,allocations:al,items:r.item?[{name:r.item,qty:1,unit:'',price:r.amount}]:[],warranty:{hasWarranty:false},attachments:[],notes:r.raw};
 await commit('invoices',inv,'تم حفظ المصروف');closeModal();location.hash='#/inv/'+inv.id}
"""
rep("\n/* ================= التنبيهات الذكية ================= */", MOD + "\n/* ================= التنبيهات الذكية ================= */")

# ---------- معالجات ----------
rep(" dismissAlert:async el=>{", r""" voice:()=>{const mic=PLAT==='mobile'?!!SRN():voiceOK();voiceModal('');if(mic)setTimeout(vcListen,250)},vcListen:()=>vcListen(),vcDo:()=>vcDo(),
 vcForm:()=>{const r=VC;window._prefill={vendorName:r.vendor?r.vendor.name:(r.vendorName||''),category:r.category,amount:r.amount,method:r.method,projectId:r.project?.id,item:r.item,note:r.raw};closeModal();location.hash='#/invform/new?v='+Date.now()},
 notifToggle:async()=>{if(S.settings.notifs){S.settings.notifs=false;await saveSettings();const N=LN();try{const p=await N.getPending();if(p.notifications.length)await N.cancel({notifications:p.notifications.map(n=>({id:n.id}))})}catch(_){}toast('أُوقفت التذكيرات');return rerender()}
  const ok=await notifPerm();if(!ok){await ask('لم يُسمح بالإشعارات.<br><br>فعّلها من: <b>إعدادات الهاتف ← التطبيقات ← فواتيري ← الإشعارات</b>، ثم عُد واضغط «تفعيل».',{ok:'حسناً'});return}
  S.settings.notifs=true;await saveSettings();const n=await runNotifs();toast(n?`تم تفعيل التذكيرات · ${n} تذكير مجدول`:'تم تفعيل التذكيرات');rerender()},
 notifTest:async()=>{const N=LN();if(!N)return;try{await N.schedule({notifications:[{id:999001,title:'فواتيري',body:'هكذا تصلك التذكيرات. اضغط لفتح الفواتير الشهرية.',schedule:{at:new Date(Date.now()+5000),allowWhileIdle:true},extra:{h:'#/bills'},smallIcon:'ic_stat_fawateer',iconColor:'#0F766E'}]});toast('سيصلك إشعار تجريبي بعد 5 ثوانٍ')}catch(e){toast('تعذّر: '+(e.message||e))}},
 dismissAlert:async el=>{""")
rep(" if(t.id&&t.id.startsWith('wf_')){wifRead();return}", """ if(t.id&&t.id.startsWith('wf_')){wifRead();return}
 if(t.id==='st_nh'){S.settings.notifHour=num(t.value)||9;await saveSettings();await runNotifs();toast('تم تغيير وقت التذكير');return}""")
rep("else if(t.id==='ptq')renderPT();", "else if(t.id==='vcTxt'){clearTimeout(window._vcT);window._vcT=setTimeout(()=>{VC=parseSentence(t.value);const e=$('#vcRes');if(e)e.innerHTML=voiceResHTML(VC)},200)}else if(t.id==='ptq')renderPT();")
# الإعدادات
rep(""" ${PLAT==='mobile'?`<div class="li" style="cursor:default"><div class="thumb">${I('fingerprint')}</div><div class="grow"><b>الدخول بالبصمة أو الوجه</b>""",
    """ ${notifCard(s)}
 ${PLAT==='mobile'?`<div class="li" style="cursor:default"><div class="thumb">${I('fingerprint')}</div><div class="grow"><b>الدخول بالبصمة أو الوجه</b>""")
# الإقلاع
rep(" render();maybeNotify();startCloud();", " render();maybeNotify();startCloud();if(PLAT==='mobile')setTimeout(notifBoot,3500);")
rep("async function bgJobs(){try{await runRecurring()}catch(_){}", "async function bgJobs(){try{await runRecurring()}catch(_){}try{await runNotifs()}catch(_){}")
rep("فواتيري 1.6 · بناء ${APP_BUILD}", "فواتيري 1.7 · بناء ${APP_BUILD}")

CSS = r"""
/* ===== الإدخال بالصوت ===== */
#micBtn{background:none;border:0;color:var(--ink2);width:40px;height:40px;border-radius:8px;display:grid;place-items:center;cursor:pointer}#micBtn:active{background:var(--line)}
.vin{display:flex;gap:8px;align-items:stretch}.vin textarea{flex:1;font-size:16px;line-height:1.6;resize:vertical}
.vmic{width:56px;border-radius:12px;border:0;background:var(--pri);color:#fff;display:grid;place-items:center;cursor:pointer;flex:none}.vmic .i{width:26px;height:26px}.vmic:active{filter:brightness(.9)}
.vchips{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px}.vchip{display:inline-flex;align-items:center;gap:6px;padding:5px 10px;border-radius:8px;background:var(--pri2);color:var(--ink);font-size:13.5px}.vchip .i{width:15px;height:15px;color:var(--pri)}
.vchip.warn{background:#fffaeb;color:var(--warn)}.vchip.warn .i{color:var(--warn)}html.dark .vchip.warn{background:#33240f}
"""
i = s.index('</style>'); s = s[:i] + CSS + s[i:]
open(P, 'w', encoding='utf8').write(s)
print('ok v17c')

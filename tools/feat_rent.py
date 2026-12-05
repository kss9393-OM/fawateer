#!/usr/bin/env python3
# متابعة الإيجارات (المداخيل): عقارات ووحدات، عقود مستأجرين، جدول استحقاق، دفعات، متأخرات، إيصالات وتذكير
import sys
P = 'web/src.html'
s = open(P, encoding='utf8').read()

def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        sys.exit(f'expected {count} got {n}: {old[:100]!r}')
    s = s.replace(old, new)

# ---------- النموذج ----------
rep("const COLLS=['projects','budgetItems','vendors','invoices','receivables','pettyCash','recurring','users'];",
    "const COLLS=['projects','budgetItems','vendors','invoices','receivables','pettyCash','recurring','rentals','users'];")
rep("pettyCash:[],recurring:[],users:[],syncLog:[],", "pettyCash:[],recurring:[],rentals:[],users:[],syncLog:[],")
rep("indexedDB.open('fawateer_db',4)", "indexedDB.open('fawateer_db',5)")
rep("recurring:'المصروفات المتكررة',users:'المستخدمون'}", "recurring:'المصروفات المتكررة',rentals:'عقود الإيجار',users:'المستخدمون'}")
rep("recurring:F_?S.recurring:[]}}", "recurring:F_?S.recurring:[],rentals:F_?S.rentals:[]}}")
rep("'autoBackupInfo','seqResetV15'];", "'autoBackupInfo','seqResetV15','seqResetV16'];")
rep("if(!S.settings.seqResetV15){S.settings.seqResetV15=1;", "if(!S.settings.seqResetV16){S.settings.seqResetV15=1;S.settings.seqResetV16=1;")
# الصور المرتبطة بالعقود والدفعات (حتى لا تُحذف كصور يتيمة، وتدخل في النسخ والمزامنة)
rep("for(const p of r.repayments||[])if(p.attachmentFileName)s.add(p.attachmentFileName)}return s}",
    "for(const p of r.repayments||[])if(p.attachmentFileName)s.add(p.attachmentFileName)}\n for(const r of S.rentals||[])if(!r.purged){for(const a of r.attachments||[])s.add(a.fileName);for(const p of r.payments||[])if(p.attachmentFileName)s.add(p.attachmentFileName)}return s}")
rep("for(const p of r.repayments||[])if(p.attachmentFileName)s.add(p.attachmentFileName)}return[...s]}",
    "for(const p of r.repayments||[])if(p.attachmentFileName)s.add(p.attachmentFileName)}for(const r of data.rentals||[]){for(const a of r.attachments||[])s.add(a.fileName);for(const p of r.payments||[])if(p.attachmentFileName)s.add(p.attachmentFileName)}return[...s]}")
rep("const TRASH_NAME=(c,r)=>c==='invoices'?", "const TRASH_NAME=(c,r)=>c==='rentals'?`عقد: ${r.tenantName||''} · ${r.propertyName||''} ${r.unitName||''}`:c==='invoices'?")

# ---------- الموجّه والتنقل ----------
rep("case 'recurring':v=vRecurring();break;default:v=vHome()}}",
    "case 'recurring':v=vRecurring();break;case 'rents':v=vRents(q);break;case 'rent':v=vRent(parts[1]);break;default:v=vHome()}}")
rep("""['debts','debts,debt,debtform','hand-coins','الديون المستحقة لي','4'],
 ['vendors','vendors','handshake','الجهات والعُهد','5'],['analytics','analytics,prices,recurring','chart-column','التحليلات والأسعار','6'],['devices','devices','cloud','المزامنة والأجهزة','7'],['backup','backup,trash','package','النسخ والتصدير','8'],['settings','settings,more','settings','الإعدادات','9']];""",
    """['debts','debts,debt,debtform','hand-coins','الديون المستحقة لي','4'],
 ['rents','rents,rent','key-round','الإيجارات','5'],['vendors','vendors','handshake','الجهات والعُهد','6'],['analytics','analytics,prices,recurring','chart-column','التحليلات والأسعار','7'],['devices','devices','cloud','المزامنة والأجهزة','8'],['backup','backup,trash','package','النسخ والتصدير','9'],['settings','settings,more','settings','الإعدادات','0']];""")
rep("if(e.altKey&&/^[1-9]$/.test(k)){stop();const n=NAV[+k-1];", "if(e.altKey&&/^[0-9]$/.test(k)){stop();const n=NAV[k==='0'?9:+k-1];")
rep("['Alt+1 … Alt+9','التنقل بين الأقسام']", "['Alt+1 … Alt+0','التنقل بين الأقسام']")
rep(""" <a href="#/debts" data-tab="debts"><span class="ic"><svg class="i " aria-hidden="true"><use href="#i-hand-coins"/></svg></span>الديون لي</a>""",
    """ <a href="#/debts" data-tab="debts"><span class="ic"><svg class="i " aria-hidden="true"><use href="#i-hand-coins"/></svg></span>الديون لي</a>
 <a href="#/rents" data-tab="rents"><span class="ic"><svg class="i " aria-hidden="true"><use href="#i-key-round"/></svg></span>الإيجارات</a>""")
rep("""['#/recurring','refresh-cw','المصروفات المتكررة',""",
    """['#/rents','key-round','الإيجارات والمداخيل','عقود المستأجرين، الدفعات، المتأخرات، والإيصالات'],['#/recurring','refresh-cw','المصروفات المتكررة',""")

# ---------- لوحة التحكم ----------
rep(""" const bkAge=backupAgeDays();""",
    """ for(const x of live('rentals').map(r=>({r,c:rentCalc(r)})).filter(x=>x.c.status==='late'||x.c.status==='due').sort((a,b)=>b.c.lateDays-a.c.lateDays).slice(0,4))att.push({d:-x.c.lateDays,ic:'key-round',cls:x.c.status==='late'?'r':'o',h:'#/rent/'+x.r.id,t:esc(x.r.tenantName),s:`إيجار ${esc(rentUnit(x.r))} · متأخرات ${M(x.c.arrears)}`,chip:x.c.lateDays>0?`متأخر ${x.c.lateDays} يوم`:'مستحق اليوم'});
 for(const r of live('rentals').filter(r=>!r.endedAt&&r.endDate)){const d=dayDiff(r.endDate);if(d!=null&&d>=0&&d<=60)att.push({d:d+100,ic:'calendar',cls:'o',h:'#/rent/'+r.id,t:esc(r.tenantName),s:`ينتهي عقد ${esc(rentUnit(r))}`,chip:`بعد ${d} يوم`})}
 const bkAge=backupAgeDays();""")

MOD = r"""
/* ================= الإيجارات (المداخيل) ================= */
const rentUnit=r=>[r.propertyName,r.unitName].filter(Boolean).join(' · ')||'وحدة';
const RENT_ST={late:['متأخر','bad'],due:['مستحق','warn'],soon:['يستحق قريباً','vio'],ok:['منتظم','ok'],ended:['منتهٍ','gray']};
function rentBase(r){return r.firstDueDate||r.startDate}
function rentPeriodsN(r,n){const b=rentBase(r),st=freqOf(r)[1],out=[];for(let i=0;i<n;i++){const d=addMonths(b,st*i);if(r.endDate&&d>r.endDate)break;if(r.endedAt&&d>r.endedAt)break;out.push(d)}return out}
function rentCalc(r){const td=today(),amt=r3(num(r.rentAmount)),grace=r.graceDays==null||r.graceDays===''?5:num(r.graceDays);
 if(!rentBase(r)||!(amt>0))return{amt,due:[],sched:[],paid:0,arrears:0,dueTotal:0,status:r.endedAt?'ended':'ok',lateDays:0,payCover:{},next:null,advance:0};
 const all=rentPeriodsN(r,600);const stop=r.endedAt&&r.endedAt<td?r.endedAt:td;const due=all.filter(d=>d<=stop);
 const pays=[...(r.payments||[])].sort((a,b)=>(a.date||'').localeCompare(b.date||''));const paid=r3(pays.reduce((t,p)=>t+num(p.amount),0));
 /* توزيع الدفعات على الفترات بالأقدم أولاً، وتمتد للفترات القادمة إن كان الدفع مقدماً */
 const cov=all.map(d=>({d,amt,paid:0}));const payCover={};let i=0;
 for(const p of pays){let left=r3(num(p.amount));const pc=payCover[p.id]=[];while(left>0.0005&&i<cov.length){const take=r3(Math.min(left,amt-cov[i].paid));cov[i].paid=r3(cov[i].paid+take);left=r3(left-take);pc.push({d:cov[i].d,part:cov[i].paid<amt-0.0005});if(cov[i].paid>=amt-0.0005)i++}
  if(left>0.0005)pc.push({extra:left})}
 const sched=cov.slice(0,Math.max(due.length,0)).map(x=>({...x,st:x.paid>=amt-0.0005?'paid':x.paid>0?'partial':'due',late:dayDiff(x.d)<-grace}));
 const dueTotal=r3(due.length*amt),arrears=r3(dueTotal-paid);const firstUnpaid=sched.find(x=>x.st!=='paid');
 const lateDays=firstUnpaid?Math.max(0,-dayDiff(firstUnpaid.d)):0;
 const nextIdx=Math.max(i,due.length);const next=r.endedAt?null:(all[nextIdx]||null);
 const paidThrough=i>0?cov[i-1].d:null;const advance=arrears<0?r3(-arrears):0;
 let status='ok';if(r.endedAt)status=arrears>0.0005?'late':'ended';else if(arrears>0.0005)status=lateDays>grace?'late':'due';else if(next&&dayDiff(next)<=7)status='soon';
 return{amt,due,sched,paid,arrears:Math.max(0,arrears),dueTotal,status,lateDays,payCover,next,advance,paidThrough,firstUnpaid,grace}}
function coverTxt(pc){if(!pc||!pc.length)return '';return pc.map(x=>x.extra?`رصيد إضافي ${mt(x.extra)}`:`${x.d}${x.part?' (جزئي)':''}`).join('، ')}
const rentSt=c=>`<span class="badge ${RENT_ST[c.status][1]}">${RENT_ST[c.status][0]}${c.status==='late'?` ${c.lateDays} يوم`:''}</span>`;
let RNF='all';
function vRents(q){const all=live('rentals');const calc=all.map(r=>({r,c:rentCalc(r)}));const act=calc.filter(x=>!x.r.endedAt);
 const monthly=act.reduce((t,x)=>t+x.c.amt/freqOf(x.r)[1],0),arrears=calc.reduce((t,x)=>t+x.c.arrears,0);
 const mk=today().slice(0,7),yr=today().slice(0,4);const pays=all.flatMap(r=>(r.payments||[]).map(p=>({...p,r})));
 const colM=pays.filter(p=>(p.date||'').startsWith(mk)).reduce((t,p)=>t+num(p.amount),0),colY=pays.filter(p=>(p.date||'').startsWith(yr)).reduce((t,p)=>t+num(p.amount),0);
 const now=new Date();const months=[];for(let k=11;k>=0;k--){const x=new Date(now.getFullYear(),now.getMonth()-k,1);const key=mKey(x);months.push({k:key,label:AR_MONTHS[x.getMonth()],y:x.getFullYear(),v:r3(pays.filter(p=>(p.date||'').startsWith(key)).reduce((t,p)=>t+num(p.amount),0))})}
 window._rentMonths=months;
 const cnt=f=>calc.filter(x=>rentFilt(x,f)).length;const list=calc.filter(x=>rentFilt(x,RNF));
 const groups={};for(const x of list){const g=x.r.propertyName||'بدون عقار';(groups[g]=groups[g]||[]).push(x)}
 const order={late:0,due:1,soon:2,ok:3,ended:4};
 return{title:'الإيجارات والمداخيل',fab:false,tab:'rents',html:`
 <div class="grid"><div class="stat"><div class="l">الدخل الشهري المتوقع</div><div class="v">${M(r3(monthly))}</div><div class="small muted">${act.length} عقد ساري</div></div>
 <div class="stat"><div class="l">المحصّل هذا الشهر</div><div class="v" style="color:var(--ok)">${M(r3(colM))}</div></div>
 <div class="stat"><div class="l">المحصّل هذا العام</div><div class="v">${M(r3(colY))}</div></div>
 <div class="stat"><div class="l">المتأخرات</div><div class="v" style="color:${arrears>0?'var(--bad)':'var(--ink)'}">${M(r3(arrears))}</div><div class="small muted">${calc.filter(x=>x.c.arrears>0).length} مستأجر</div></div></div>
 <div class="btns" style="margin:0 0 12px"><button class="btn pri" data-act="newRent">${I('plus')} عقد إيجار جديد</button>${all.length?`<button class="btn" data-act="rentsXlsx">${I('file-spreadsheet')} Excel</button><button class="btn" data-act="rentsPdf">${I('printer')} تقرير</button>`:''}</div>
 ${all.length?`<div class="panel" style="margin-bottom:12px"><div class="ph"><div><h3>التحصيل الشهري</h3><div class="sub">آخر 12 شهراً · الإجمالي ${M(r3(months.reduce((t,m)=>t+m.v,0)))}</div></div></div><div class="chart" id="chRent" role="img" aria-label="رسم أعمدة لتحصيل الإيجارات الشهري"></div></div>
 <div class="chips scroll">${[['all','الكل'],['late','متأخرة'],['due','مستحقة'],['ok','منتظمة'],['ended','منتهية']].map(([k,t])=>`<button class="chip ${RNF===k?'on':''}" data-act="rentFilter" data-v="${k}">${t} (${cnt(k)})</button>`).join('')}</div>
 ${Object.keys(groups).length?Object.entries(groups).sort((a,b)=>a[0].localeCompare(b[0],'ar')).map(([g,xs])=>`<div class="card"><div class="hdr"><h3>${esc(g)}</h3><span class="small muted">${xs.length} وحدة · ${M(r3(xs.filter(x=>!x.r.endedAt).reduce((t,x)=>t+x.c.amt/freqOf(x.r)[1],0)))} شهرياً</span></div>
  ${xs.sort((a,b)=>order[a.c.status]-order[b.c.status]||(a.r.unitName||'').localeCompare(b.r.unitName||'','ar')).map(({r,c})=>`<div class="li" data-act="open" data-h="#/rent/${r.id}" tabindex="0"><div class="thumb">${I('key-round')}</div>
  <div class="grow"><div class="t">${esc(r.unitName||'وحدة')} · ${esc(r.tenantName)}</div><div class="small muted">${M(c.amt)} ${freqOf(r)[0]}${c.next?` · الاستحقاق القادم ${esc(c.next)}`:''}${c.arrears?` · <b style="color:var(--bad)">متأخرات ${M(c.arrears)}</b>`:c.advance?` · مدفوع مقدماً ${M(c.advance)}`:''}</div></div>${rentSt(c)}</div>`).join('')}</div>`).join(''):'<div class="card empty">لا توجد عقود في هذا التصنيف</div>'}`
 :`<div class="card empty"><div class="emptyic">${I('key-round')}</div><h3>لا توجد عقود إيجار بعد</h3><p class="small">سجّل كل وحدة مؤجرة مع المستأجر ومبلغ الإيجار وموعده، وسيتابع البرنامج الدفعات والمتأخرات ويذكّرك بها.</p><button class="btn pri" data-act="newRent">${I('plus')} عقد إيجار جديد</button></div>`}`,
 after:()=>{if($('#chRent'))barChart($('#chRent'),window._rentMonths,0)}}}
function rentFilt(x,f){return f==='all'||(f==='ok'?['ok','soon'].includes(x.c.status):x.c.status===f)}
function vRent(id){const r=byId('rentals',id);if(!r)return null;const c=rentCalc(r);const pays=[...(r.payments||[])].sort((a,b)=>(b.date||'').localeCompare(a.date||''));
 const upcoming=c.next?rentPeriodsN(r,600).filter(d=>d>today()).slice(0,3):[];
 const sched=[...c.sched.slice(-12).reverse()];
 return{title:r.tenantName,back:true,tab:'rents',html:`
 <div class="card"><div class="hdr"><h2>${esc(r.tenantName)}</h2>${rentSt(c)}</div>
 <div class="small muted">${esc(rentUnit(r))}${r.tenantPhone?` · <bdi dir="ltr">${esc(r.tenantPhone)}</bdi>`:''}</div>
 <div class="grid" style="margin:10px 0 4px"><div class="stat"><div class="l">الإيجار</div><div class="v">${M(c.amt)}</div><div class="small muted">${freqOf(r)[0]}</div></div>
 <div class="stat"><div class="l">إجمالي المحصّل</div><div class="v" style="color:var(--ok)">${M(c.paid)}</div><div class="small muted">من ${M(c.dueTotal)} مستحق حتى اليوم</div></div>
 <div class="stat"><div class="l">${c.advance?'رصيد مقدم':'المتأخرات'}</div><div class="v" style="color:${c.arrears?'var(--bad)':'var(--ok)'}">${M(c.arrears||c.advance)}</div>${c.firstUnpaid?`<div class="small muted">منذ ${esc(c.firstUnpaid.d)}</div>`:c.paidThrough?`<div class="small muted">مسدد حتى فترة ${esc(c.paidThrough)}</div>`:''}</div></div>
 <dl class="kv" style="margin-top:10px"><dt>بداية العقد</dt><dd>${esc(r.startDate||'—')}</dd><dt>نهاية العقد</dt><dd>${esc(r.endDate||'مفتوح')}${r.endDate&&!r.endedAt&&dayDiff(r.endDate)<=60&&dayDiff(r.endDate)>=0?` <span class="badge warn">بعد ${dayDiff(r.endDate)} يوم</span>`:''}</dd>
 ${c.next?`<dt>الاستحقاق القادم</dt><dd>${esc(c.next)}</dd>`:''}<dt>مهلة السداد</dt><dd>${c.grace} أيام بعد الاستحقاق</dd>
 ${num(r.deposit)?`<dt>التأمين المستلم</dt><dd>${M(num(r.deposit))}</dd>`:''}${r.endedAt?`<dt>أُنهي العقد</dt><dd>${esc(r.endedAt)}</dd>`:''}${r.notes?`<dt>ملاحظات</dt><dd>${esc(r.notes)}</dd>`:''}</dl>
 <div class="btns"><button class="btn pri" data-act="rentPay" data-id="${r.id}">${I('banknote')} تسجيل دفعة</button>
 ${c.arrears?contactBtns(r.tenantPhone,rentReminder(r,c),'تذكير واتساب'):contactBtns(r.tenantPhone,'')}
 <button class="btn" data-act="rentStmt" data-id="${r.id}">${I('printer')} كشف حساب</button>
 <button class="btn" data-act="editRent" data-id="${r.id}">تعديل</button>
 ${r.endedAt?`<button class="btn" data-act="rentEnd" data-id="${r.id}" data-v="0">إعادة تفعيل</button>`:`<button class="btn" data-act="rentEnd" data-id="${r.id}" data-v="1">إنهاء العقد</button>`}
 <button class="btn danger" data-act="delRent" data-id="${r.id}" title="حذف">${I('trash-2')}</button></div></div>
 <div class="card"><div class="hdr"><h3>صور العقد والمستندات</h3><label class="btn sm">${I('paperclip')} إضافة<input type="file" accept="image/*" multiple data-rentimg="${r.id}" hidden></label></div>
 ${(r.attachments||[]).length?`<div class="imgs">${r.attachments.map(a=>`<div class="im"><div class="thumb big" data-thumb="${esc(a.fileName)}" data-act="view" data-fn="${esc(a.fileName)}">${I('paperclip')}</div><div class="tools"><button class="btn sm danger" data-act="rentRmImg" data-id="${r.id}" data-fn="${esc(a.fileName)}" title="حذف">${I('x')}</button></div></div>`).join('')}</div>`:'<div class="small muted">أرفق صورة عقد الإيجار وبطاقة المستأجر ليسهل الرجوع إليها.</div>'}</div>
 <div class="card"><h3>جدول الاستحقاق</h3>${sched.length||upcoming.length?`<div class="scrollx"><table class="t"><tr><th>الفترة</th><th>المبلغ</th><th>المدفوع</th><th>الحالة</th></tr>
 ${upcoming.slice().reverse().map(d=>`<tr><td>${esc(d)}</td><td>${M(c.amt)}</td><td>—</td><td><span class="badge gray">قادم</span></td></tr>`).join('')}
 ${sched.map(x=>`<tr><td>${esc(x.d)}</td><td>${M(x.amt)}</td><td>${x.paid?M(x.paid):'—'}</td><td>${x.st==='paid'?'<span class="badge ok">مدفوع</span>':x.st==='partial'?`<span class="badge warn">جزئي · باقي ${M(r3(x.amt-x.paid))}</span>`:x.late?'<span class="badge bad">متأخر</span>':'<span class="badge warn">مستحق</span>'}</td></tr>`).join('')}</table></div>${c.sched.length>12?`<div class="small muted">تُعرض آخر 12 فترة من ${c.sched.length}. الكشف الكامل في «كشف حساب».</div>`:''}`:'<div class="small muted">لم يحن أول استحقاق بعد.</div>'}</div>
 <div class="card"><h3>الدفعات المستلمة (${pays.length})</h3>${pays.length?pays.map(p=>`<div class="li" style="cursor:default"><div class="thumb" ${p.attachmentFileName?`data-thumb="${esc(p.attachmentFileName)}" data-act="view" data-fn="${esc(p.attachmentFileName)}" style="cursor:zoom-in"`:''}>${I('banknote')}</div>
 <div class="grow"><div class="t">${M(p.amount)}</div><div class="small muted">${esc(p.date)} · ${esc(L.pay[p.paymentMethod]||'')}${coverTxt(c.payCover[p.id])?' · عن: '+esc(coverTxt(c.payCover[p.id])):''}${p.notes?' · '+esc(p.notes):''}</div></div>
 <div class="btns" style="margin:0"><button class="btn sm" data-act="rentReceipt" data-id="${r.id}" data-pid="${p.id}" title="إيصال استلام">${I('receipt-text')} إيصال</button><button class="btn sm" data-act="rentPay" data-id="${r.id}" data-pid="${p.id}" title="تعديل">${I('pencil')}</button><button class="btn sm danger" data-act="rentDelPay" data-id="${r.id}" data-pid="${p.id}" title="حذف">${I('trash-2')}</button></div></div>`).join(''):'<div class="small muted">لم تُسجَّل دفعات بعد.</div>'}</div>
 <div class="small muted">أُنشئ ${esc(dt16(r.createdAt))} · آخر تعديل ${esc(dt16(r.updatedAt))}</div>`}}
function rentReminder(r,c){return `السلام عليكم ${r.tenantName}،\nتذكير ودي بإيجار ${rentUnit(r)} المستحق${c.firstUnpaid?` منذ ${c.firstUnpaid.d}`:''}.\nالمبلغ المتأخر: ${mt(c.arrears)}.\nشاكرين لكم حسن تعاونكم.`}
function rentReceiptText(r,p){const c=rentCalc(r);return `إيصال استلام إيجار\nالتاريخ: ${p.date}\nاستلمنا من: ${r.tenantName}\nمبلغاً وقدره: ${mt(num(p.amount))}${L.pay[p.paymentMethod]?' ('+L.pay[p.paymentMethod]+')':''}\nعن إيجار: ${rentUnit(r)}\n${coverTxt(c.payCover[p.id])?'الفترة: '+coverTxt(c.payCover[p.id])+'\n':''}${p.notes?'ملاحظة: '+p.notes+'\n':''}————————\nالرصيد الحالي: ${c.arrears?'متأخرات '+mt(c.arrears):c.advance?'رصيد مقدم '+mt(c.advance):'لا يوجد مبلغ مستحق'}`}
function rentModal(r){r=r||{};const props=[...new Set(live('rentals').map(x=>x.propertyName).filter(Boolean))];
 openModal(`<h3>${r.id?'تعديل عقد الإيجار':'عقد إيجار جديد'}</h3>
 <div class="fg"><label class="f"><span>العقار / المبنى *</span><input id="rn_prop" list="dl_props" value="${esc(r.propertyName)}" placeholder="مثال: بناية الخوض"><datalist id="dl_props">${props.map(p=>`<option value="${esc(p)}">`).join('')}</datalist></label>
 <label class="f"><span>الوحدة</span><input id="rn_unit" value="${esc(r.unitName)}" placeholder="مثال: شقة 3"></label>
 <label class="f"><span>اسم المستأجر *</span><input id="rn_ten" value="${esc(r.tenantName)}"></label>
 <label class="f"><span>هاتف المستأجر</span><input id="rn_ph" inputmode="tel" value="${esc(r.tenantPhone)}"></label>
 <label class="f"><span>مبلغ الإيجار (${esc(cur())}) *</span><input id="rn_amt" inputmode="decimal" value="${esc(r.rentAmount??'')}"></label>
 <label class="f"><span>يُدفع</span><select id="rn_freq">${opts(Object.fromEntries(Object.entries(FREQ).map(([k,v])=>[k,v[0]])),r.frequency||'monthly')}</select></label>
 <label class="f"><span>بداية العقد *</span><input type="date" id="rn_start" value="${esc(r.startDate||today())}"></label>
 <label class="f"><span>أول استحقاق</span><input type="date" id="rn_first" value="${esc(r.firstDueDate||'')}" title="اتركه فارغاً ليكون تاريخ بداية العقد"></label>
 <label class="f"><span>نهاية العقد</span><input type="date" id="rn_end" value="${esc(r.endDate||'')}"></label>
 <label class="f"><span>مهلة السداد (أيام)</span><input id="rn_grace" inputmode="numeric" value="${esc(r.graceDays??5)}"></label>
 <label class="f"><span>التأمين المستلم</span><input id="rn_dep" inputmode="decimal" value="${esc(r.deposit??'')}"></label></div>
 <label class="f"><span>ملاحظات</span><input id="rn_notes" value="${esc(r.notes)}"></label>
 ${r.id?'':'<div class="small muted">إن كان العقد قديماً وسُدّدت فتراته السابقة، سجّل دفعة بمجموعها بعد الحفظ، أو اجعل «أول استحقاق» الشهر الحالي.</div>'}
 <div class="btns"><button class="btn pri" data-act="saveRent" data-id="${esc(r.id||'')}">حفظ</button><button class="btn" data-act="close">إلغاء</button></div>`);setTimeout(()=>{const x=$('#rn_prop');if(x&&document.activeElement===document.body)x.focus()},50)}
function rentPayModal(r,p){window._rentImg=null;const c=rentCalc(r);const def=p?p.amount:(c.arrears||c.amt);
 openModal(`<h3>${p?'تعديل دفعة':'تسجيل دفعة إيجار'}: ${esc(r.tenantName)}</h3>
 <div class="small muted" style="margin-bottom:8px">${esc(rentUnit(r))} · ${c.arrears?`المتأخرات ${M(c.arrears)}`:c.advance?`رصيد مقدم ${M(c.advance)}`:'لا متأخرات'}${c.next?` · الاستحقاق القادم ${esc(c.next)}`:''}</div>
 <div class="fg"><label class="f"><span>المبلغ المستلم *</span><input id="rtp_amt" inputmode="decimal" value="${esc(def)}"></label>
 <label class="f"><span>تاريخ الاستلام</span><input type="date" id="rtp_date" value="${esc(p?.date||today())}"></label>
 <label class="f"><span>طريقة الاستلام</span><select id="rtp_pay">${opts({cash:'نقداً',bank_transfer:'تحويل بنكي',cheque:'شيك',card:'بطاقة'},p?.paymentMethod||'bank_transfer')}</select></label></div>
 <label class="f"><span>ملاحظة (مثل رقم الشيك أو التحويل)</span><input id="rtp_notes" value="${esc(p?.notes)}"></label>
 <div class="row" style="align-items:center"><div id="rtpImg" class="thumb" ${p?.attachmentFileName?`data-thumb="${esc(p.attachmentFileName)}"`:''}>${I('receipt-text')}</div><label class="btn">صورة الإيصال أو الشيك<input type="file" accept="image/*" id="rtp_file" hidden></label></div>
 <div class="small muted" style="margin-top:6px">تُوزَّع الدفعة تلقائياً على أقدم فترة غير مدفوعة، والزائد يُحتسب مقدماً للفترات القادمة.</div>
 <div class="btns"><button class="btn pri" data-act="rentPaySave" data-id="${r.id}" data-pid="${p?.id||''}">حفظ الدفعة</button><button class="btn" data-act="close">إلغاء</button></div>`);setTimeout(()=>{const x=$('#rtp_amt');if(x&&document.activeElement===document.body)x.select()},50)}
function receiptModal(r,p){const t=rentReceiptText(r,p);window._stmt=t;openModal(`<h3>إيصال استلام</h3><textarea id="stTxt" style="min-height:220px;font-size:13px" readonly>${esc(t)}</textarea>
 <div class="btns"><button class="btn pri" data-act="copyStmt">نسخ النص</button>${String(r.tenantPhone||'').replace(/\D/g,'')?`<a class="btn" href="${esc(waLink(r.tenantPhone,t))}" target="_blank" rel="noopener">${I('message-circle')} إرسال عبر واتساب</a>`:''}<button class="btn" data-act="rentReceiptPdf" data-id="${r.id}" data-pid="${p.id}">PDF</button><button class="btn" data-act="close">إغلاق</button></div>`)}
async function printRentReceipt(r,p){const c=rentCalc(r);
 await openReport(`<h1>إيصال استلام إيجار</h1><div class="muted">رقم ${esc(p.id.slice(-6).toUpperCase())} · ${esc(p.date)}</div>
 <table class="t" style="margin-top:14px"><tr><th>استلمنا من</th><td>${esc(r.tenantName)}</td></tr><tr><th>المبلغ</th><td><b>${M(num(p.amount))}</b></td></tr><tr><th>طريقة الدفع</th><td>${esc(L.pay[p.paymentMethod]||'—')}</td></tr>
 <tr><th>عن إيجار</th><td>${esc(rentUnit(r))}</td></tr>${coverTxt(c.payCover[p.id])?`<tr><th>الفترة</th><td>${esc(coverTxt(c.payCover[p.id]))}</td></tr>`:''}${p.notes?`<tr><th>ملاحظة</th><td>${esc(p.notes)}</td></tr>`:''}
 <tr><th>الرصيد الحالي</th><td>${c.arrears?'متأخرات '+M(c.arrears):c.advance?'رصيد مقدم '+M(c.advance):'لا يوجد مبلغ مستحق'}</td></tr></table>
 <div style="display:flex;justify-content:space-between;margin-top:48px"><div>توقيع المستلم: ..................</div><div>التاريخ: ${esc(p.date)}</div></div>`,'إيصال إيجار '+r.tenantName)}
async function printRentStmt(r){const c=rentCalc(r);const ev=[...c.sched.map(x=>({d:x.d,t:'استحقاق إيجار',dr:x.amt})),...(r.payments||[]).map(p=>({d:p.date||'',t:'دفعة مستلمة'+(L.pay[p.paymentMethod]?' ('+L.pay[p.paymentMethod]+')':'')+(p.notes?' · '+p.notes:''),cr:num(p.amount)}))].sort((a,b)=>a.d.localeCompare(b.d)||((a.dr?0:1)-(b.dr?0:1)));let bal=0;
 await openReport(`<h1>كشف حساب مستأجر</h1><div class="muted">${esc(r.tenantName)} · ${esc(rentUnit(r))} · بتاريخ ${today()}</div>
 <div class="grid" style="margin-top:14px"><div class="stat"><div class="l">المستحق حتى اليوم</div><div class="v">${M(c.dueTotal)}</div></div><div class="stat"><div class="l">المحصّل</div><div class="v">${M(c.paid)}</div></div><div class="stat"><div class="l">${c.advance?'رصيد مقدم':'المتأخرات'}</div><div class="v">${M(c.arrears||c.advance)}</div></div></div>
 <table class="t"><tr><th>التاريخ</th><th>البيان</th><th>مستحق</th><th>مدفوع</th><th>الرصيد</th></tr>${ev.map(e=>{bal=r3(bal+(e.dr||0)-(e.cr||0));return `<tr><td>${esc(e.d)}</td><td>${esc(e.t)}</td><td>${e.dr?M(e.dr):''}</td><td>${e.cr?M(e.cr):''}</td><td>${M(bal)}</td></tr>`}).join('')}
 <tr style="font-weight:700"><td colspan="4">الرصيد (موجب = متأخرات، سالب = مقدم)</td><td>${M(bal)}</td></tr></table>`,'كشف مستأجر '+r.tenantName)}
async function printRents(){const rs=live('rentals').map(r=>({r,c:rentCalc(r)}));let h=`<h1>تقرير الإيجارات</h1><div class="muted">بتاريخ ${today()}</div><div class="scrollx"><table class="t" style="margin-top:12px"><tr><th>العقار / الوحدة</th><th>المستأجر</th><th>الإيجار</th><th>المحصّل</th><th>المتأخرات</th><th>الاستحقاق القادم</th><th>الحالة</th></tr>`;
 let a=0,b=0;for(const {r,c} of rs.sort((x,y)=>rentUnit(x.r).localeCompare(rentUnit(y.r),'ar'))){a+=c.paid;b+=c.arrears;h+=`<tr><td>${esc(rentUnit(r))}</td><td>${esc(r.tenantName)}</td><td>${M(c.amt)} <span class="small">${freqOf(r)[0]}</span></td><td>${M(c.paid)}</td><td>${c.arrears?M(c.arrears):'—'}</td><td>${esc(c.next||'—')}</td><td>${RENT_ST[c.status][0]}</td></tr>`}
 h+=`<tr style="font-weight:700"><td colspan="3">الإجمالي</td><td>${M(r3(a))}</td><td>${M(r3(b))}</td><td colspan="2"></td></tr></table></div>`;await openReport(h,'تقرير الإيجارات')}
function rentSheets(){const rs=live('rentals');const A=[['العقار','الوحدة','المستأجر','الهاتف','الإيجار','التكرار','بداية العقد','نهاية العقد','المستحق حتى اليوم','المحصّل','المتأخرات','رصيد مقدم','الاستحقاق القادم','الحالة']];
 const B=[['التاريخ','العقار','الوحدة','المستأجر','المبلغ','طريقة الدفع','عن الفترة','ملاحظة']];
 for(const r of rs){const c=rentCalc(r);A.push([r.propertyName||'',r.unitName||'',r.tenantName,r.tenantPhone||'',c.amt,freqOf(r)[0],r.startDate||'',r.endDate||'',c.dueTotal,c.paid,c.arrears,c.advance,c.next||'',RENT_ST[c.status][0]]);
  for(const p of r.payments||[])B.push([p.date||'',r.propertyName||'',r.unitName||'',r.tenantName,num(p.amount),L.pay[p.paymentMethod]||'',coverTxt(c.payCover[p.id]),p.notes||''])}
 return[{name:'عقود الإيجار',rows:A},{name:'دفعات الإيجار',rows:B}]}
"""
rep("\n/* ================= المصروفات المتكررة ================= */", MOD + "\n/* ================= المصروفات المتكررة ================= */")

# ---------- معالجات ----------
rep(" addItem:()=>{", r""" newRent:()=>rentModal(),editRent:el=>rentModal(byId('rentals',el.dataset.id)),
 rentFilter:el=>{RNF=el.dataset.v;rerender()},
 saveRent:async el=>{const prop=$('#rn_prop').value.trim(),ten=$('#rn_ten').value.trim(),amt=r3(num($('#rn_amt').value)),start=$('#rn_start').value;
  if(!prop||!ten||!(amt>0)||!start)return toast('أدخل العقار والمستأجر والمبلغ وبداية العقد');const end=$('#rn_end').value,first=$('#rn_first').value;
  if(end&&end<start)return toast('نهاية العقد قبل بدايته');if(first&&end&&first>end)return toast('أول استحقاق بعد نهاية العقد');
  const old=el.dataset.id?byId('rentals',el.dataset.id):null;
  const r={...(old||{id:uid('rent'),payments:[],attachments:[]}),propertyName:prop,unitName:$('#rn_unit').value.trim(),tenantName:ten,tenantPhone:$('#rn_ph').value.trim(),rentAmount:amt,frequency:$('#rn_freq').value,
   startDate:start,firstDueDate:first||'',endDate:end||'',graceDays:$('#rn_grace').value===''?5:num($('#rn_grace').value),deposit:r3(num($('#rn_dep').value)),notes:$('#rn_notes').value.trim()};
  await commit('rentals',r,'تم حفظ عقد الإيجار');closeModal();go('#/rent/'+r.id);rerender()},
 rentPay:el=>{const r=byId('rentals',el.dataset.id);rentPayModal(r,el.dataset.pid?(r.payments||[]).find(p=>p.id===el.dataset.pid):null)},
 rentPaySave:async el=>{const r=clone(byId('rentals',el.dataset.id));const amt=r3(num($('#rtp_amt').value));if(!(amt>0))return toast('أدخل مبلغاً صحيحاً');
  const ps=r.payments=r.payments||[];let p=el.dataset.pid?ps.find(x=>x.id===el.dataset.pid):null;if(!p){p={id:uid('rpay')};ps.push(p)}
  Object.assign(p,{date:$('#rtp_date').value||today(),amount:amt,paymentMethod:$('#rtp_pay').value,notes:$('#rtp_notes').value.trim()});
  if(window._rentImg){const fn=`${p.id}_receipt.jpg`;await persistImage(fn,window._rentImg);urlCache.delete(fn);urlCache.delete(fn+'#t');p.attachmentFileName=fn}
  await commit('rentals',r,`تم تسجيل دفعة ${mt(amt)}`);closeModal();rerender();receiptModal(byId('rentals',r.id),byId('rentals',r.id).payments.find(x=>x.id===p.id))},
 rentDelPay:async el=>{if(!await ask('حذف هذه الدفعة؟',{ok:'حذف',danger:true}))return;const r=clone(byId('rentals',el.dataset.id));r.payments=(r.payments||[]).filter(p=>p.id!==el.dataset.pid);await commit('rentals',r,'تم حذف الدفعة');rerender()},
 rentReceipt:el=>{const r=byId('rentals',el.dataset.id);receiptModal(r,(r.payments||[]).find(p=>p.id===el.dataset.pid))},
 rentReceiptPdf:el=>{closeModal();const r=byId('rentals',el.dataset.id);printRentReceipt(r,(r.payments||[]).find(p=>p.id===el.dataset.pid))},
 rentStmt:el=>printRentStmt(byId('rentals',el.dataset.id)),rentsPdf:()=>printRents(),
 rentsXlsx:async()=>{const blob=await buildXlsx(rentSheets());const name=`rentals_${stamp()}.xlsx`;await addLog('export',name,'تقرير الإيجارات');deliver(blob,name)},
 rentEnd:async el=>{const r={...byId('rentals',el.dataset.id)};if(el.dataset.v==='1'){const d=await ask('تاريخ إنهاء العقد (لا تُحتسب استحقاقات بعده):',{ok:'إنهاء العقد',input:{type:'date',value:today()}});if(d==null)return;r.endedAt=d||today()}else r.endedAt=null;
  await commit('rentals',r,r.endedAt?'تم إنهاء العقد':'أُعيد تفعيل العقد');rerender()},
 delRent:async el=>{if(!await ask('حذف عقد الإيجار مع دفعاته؟ يمكنك استعادته من سلة المحذوفات خلال 30 يوماً.',{ok:'حذف',danger:true}))return;await softDelete('rentals',el.dataset.id,'تم حذف العقد');go('#/rents')},
 rentRmImg:async el=>{if(!await ask('حذف هذه الصورة من العقد؟',{ok:'حذف',danger:true}))return;const r=clone(byId('rentals',el.dataset.id));r.attachments=(r.attachments||[]).filter(a=>a.fileName!==el.dataset.fn);await commit('rentals',r,'تم حذف الصورة');rerender()},
 addItem:()=>{""")

rep(" if(t.id==='rc_p'){", r""" if(t.id==='rtp_file'&&t.files[0]){window._rentImg=await processImage(t.files[0],{doc:true});$('#rtpImg').innerHTML=`<img src="${URL.createObjectURL(window._rentImg)}" alt="">`;return}
 if(t.dataset.rentimg){const r=clone(byId('rentals',t.dataset.rentimg));const files=[...t.files];t.value='';if(!files.length||!r)return;toast('جارٍ معالجة الصور…');r.attachments=r.attachments||[];
  for(const f of files){const fn=`${r.id}_${Math.random().toString(36).slice(2,8)}.jpg`;await persistImage(fn,await processImage(f,{doc:true}));r.attachments.push({id:uid('att'),type:'contract',fileName:fn})}
  await commit('rentals',r,'تمت إضافة الصور');rerender();return}
 if(t.id==='rc_p'){""")

# ---------- أنماط: ستة تبويبات في الهاتف ----------
CSS = "\n.tabs a{min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}\n@media (max-width:380px){.tabs a{font-size:10.5px}}\n"
i = s.index('</style>'); s = s[:i] + CSS + s[i:]

open(P, 'w', encoding='utf8').write(s)
print('ok rent')

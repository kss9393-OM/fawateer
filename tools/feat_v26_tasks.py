#!/usr/bin/env python3
# 2.6: مهام الشراء داخل العُهدة: المدير يحدد ما يُشترى وكميته ومشروعه، وصاحب العُهدة يفتح المهمة ويسجّل المبلغ والفاتورة والكمية الفعلية، ثم تُعتمد
import sys
P = 'web/src.html'
s = open(P, encoding='utf8').read()

def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        sys.exit(f'expected {count} got {n}: {old[:110]!r}')
    s = s.replace(old, new)

# دمج المهام بين الأجهزة كقائمة فرعية
rep("pettyCash:['topups'],", "pettyCash:['topups','tasks'],")

# ---------- صفحة العُهدة: بطاقة المهام ----------
rep("""${adm||lvl('pettyCash')>=3?`<div class="btns"><button class="btn sm" data-act="topup" data-id="${pc.id}">""",
    """${tasksCard(pc)}${adm||lvl('pettyCash')>=3?`<div class="btns"><button class="btn sm" data-act="topup" data-id="${pc.id}">""")
# نموذج المصروف: تنفيذ مهمة
rep("function hhAddModal(pc,inv){window._repImg=null;", "function hhAddModal(pc,inv,tk){window._repImg=null;tk=tk||(inv&&inv.taskId?(pc.tasks||[]).find(t=>t.id===inv.taskId):null);")
rep("""const CL=pcCats(pc);const cat0=inv&&CL.some(x=>x[0]===inv.category)?inv.category:CL[0][0];""",
    """const CL=pcCats(pc);const cat0=inv&&CL.some(x=>x[0]===inv.category)?inv.category:tk&&CL.some(x=>x[0]===tk.cat)?tk.cat:CL[0][0];""")
rep("""openModal(`<h3>${inv?'تعديل مصروف':'مصروف جديد'}: ${esc(pc.name)}</h3>""",
    """openModal(`<h3>${inv?'تعديل مصروف':tk?'تنفيذ مهمة':'مصروف جديد'}: ${esc(tk?tk.title:pc.name)}</h3>${tk?`<div class="hint info small">${I('clipboard-list')} المطلوب: <b>${esc(tk.title)}</b>${num(tk.qty)?` · ${fi(num(tk.qty))} ${esc(tk.unit||'')}`:''}${num(tk.est)?` · التقدير ${M(num(tk.est))}`:''}${tk.notes?` · ${esc(tk.notes)}`:''}</div>`:''}""")
rep("""<label class="f"><span>ملاحظة</span><input id="hh_note" value="${esc(inv?inv.notes:'')}"></label></div>""",
    """<label class="f"><span>ملاحظة</span><input id="hh_note" value="${esc(inv?inv.notes:'')}"></label>${tk?`<label class="f"><span>الكمية المشتراة فعلاً${tk.unit?' ('+esc(tk.unit)+')':''}</span><input id="hh_qty" inputmode="decimal" value="${esc(inv&&(inv.items||[])[0]?inv.items[0].qty:(tk.qty??''))}"></label>`:''}</div>""")
rep("""<button class="btn pri" data-act="hhAddSave" data-id="${pc.id}" data-inv="${inv?inv.id:''}">حفظ</button>""",
    """<button class="btn pri" data-act="hhAddSave" data-id="${pc.id}" data-inv="${inv?inv.id:''}" data-task="${tk?tk.id:''}">${tk&&!inv?'حفظ وإرسال للاعتماد':'حفظ'}</button>""")
rep(" hhAddSave:async el=>{const pc=byId('pettyCash',el.dataset.id);const amt=r3(num($('#hh_amt').value));if(!(amt>0))return toast('أدخل المبلغ');const cat=($('#hh_cats .chip.on')||{}).dataset?.v||'أخرى';",
    " hhAddSave:async el=>{const pc=byId('pettyCash',el.dataset.id);const amt=r3(num($('#hh_amt').value));if(!(amt>0))return toast('أدخل المبلغ');const cat=($('#hh_cats .chip.on')||{}).dataset?.v||'أخرى';\n  const tk=el.dataset.task?(pc.tasks||[]).find(t=>t.id===el.dataset.task):null;const tq=tk?(num(($('#hh_qty')||{}).value)||num(tk.qty)||0):0;const tItems=tk?[{name:tk.title,qty:tq||'',unit:tk.unit||'',price:tq?r3(amt/tq):''}]:null;")
rep("notes:$('#hh_note').value.trim()});if(PERMS()&&!pc.household){o.approval='pending';delete o.rejectReason}",
    "notes:$('#hh_note').value.trim()});if(tItems)o.items=tItems;if(PERMS()&&!pc.household){o.approval='pending';delete o.rejectReason}")
rep("allocations:[],items:[],warranty:{hasWarranty:false},attachments:atts,notes:$('#hh_note').value.trim(),...(PERMS()&&!pc.household?{approval:'pending'}:{})},",
    "allocations:[],items:tItems||[],...(tk?{taskId:tk.id}:{}),warranty:{hasWarranty:false},attachments:atts,notes:$('#hh_note').value.trim(),...(PERMS()&&!pc.household?{approval:'pending'}:{})},")

# الاعتماد: المشروع والبند من المهمة
rep("function apModal(i){const pc=byId('pettyCash',i.pettyCashId)||{};const pid=((i.allocations||[])[0]||{}).projectId||pc.projectId||'';",
    "function apModal(i){const pc=byId('pettyCash',i.pettyCashId)||{};const tk=i.taskId?(pc.tasks||[]).find(t=>t.id===i.taskId):null;const al=(i.allocations||[])[0]||{};const pid=al.projectId||(tk&&tk.projectId)||pc.projectId||'';window._apItem=al.budgetItemId||(tk&&tk.budgetItemId)||'';")
rep("box.innerHTML=its.length?`<label class=\"f\"><span>البند</span><select id=\"ap_item\">${opts(Object.fromEntries(its.map(b=>[b.id,b.name])),'','— بدون بند —')}</select></label>`:''}",
    "box.innerHTML=its.length?`<label class=\"f\"><span>البند</span><select id=\"ap_item\">${opts(Object.fromEntries(its.map(b=>[b.id,b.name])),its.some(b=>b.id===window._apItem)?window._apItem:'','— بدون بند —')}</select></label>`:''}")
rep("""<div class="small muted">${esc(pc.name||'')} · <span class="nw">${esc(i.date)}</span>${i.createdBy?' · سجّلها '+esc(i.createdBy):''}${i.notes?' · '+esc(i.notes):''}</div></div></div>""",
    """<div class="small muted">${esc(pc.name||'')} · <span class="nw">${esc(i.date)}</span>${i.createdBy?' · سجّلها '+esc(i.createdBy):''}${i.notes?' · '+esc(i.notes):''}</div>${tk?`<div class="small">${I('clipboard-list')} مهمة: ${esc(tk.title)}${num(tk.qty)?` · المطلوب ${fi(num(tk.qty))} ${esc(tk.unit||'')}`:''}${(i.items||[])[0]&&num(i.items[0].qty)?` · المشترى ${fi(num(i.items[0].qty))} ${esc(i.items[0].unit||'')}${num(i.items[0].price)?' بسعر '+mt(num(i.items[0].price)):''}`:''}${num(tk.est)?` · التقدير ${M(num(tk.est))}`:''}</div>`:''}</div></div>""")

# الرئيسية لصاحب العُهدة: المهام المفتوحة
rep("""<div class="grid"><div class="stat" data-act="open" data-h="#/household?id=${pc.id}" style="cursor:pointer"><div class="l">${c.bud?'المتبقي هذا الشهر':'مصروف هذا الشهر'}</div>""",
    """${tkOpenList(pc,3)}<div class="grid"><div class="stat" data-act="open" data-h="#/household?id=${pc.id}" style="cursor:pointer"><div class="l">${c.bud?'المتبقي هذا الشهر':'مصروف هذا الشهر'}</div>""")
# بطاقة العُهدة في الجهات: عدد المهام المفتوحة
rep("""return n?`<div class="small" style="margin-top:6px"><a href="#/approvals"><span class="badge warn">${n} فاتورة بانتظار اعتمادك</span></a></div>`:''})()}""",
    """const ot=(pc.tasks||[]).filter(t=>tkState(pc,t)[0]==='open').length;return n||ot?`<div class="small" style="margin-top:6px">${n?`<a href="#/approvals"><span class="badge warn">${n} فاتورة بانتظار اعتمادك</span></a> `:''}${ot?`<span class="badge gray">${ot} مهمة شراء مفتوحة</span>`:''}</div>`:''})()}""")

# تنبيهات: مهمة مستحقة (لصاحبها وللمدير)
rep(" /* فواتير العُهد بانتظار الاعتماد */", """ /* مهام الشراء المستحقة */
 if(lvl('pettyCash')>=1)for(const pc of live('pettyCash'))for(const t of pc.tasks||[]){if(tkState(pc,t)[0]!=='open'||!t.dueDate)continue;const d=dayDiff(t.dueDate);if(d<=2)push({k:'tk_'+t.id+'_'+t.dueDate,d:d<0?-7:2,ic:'clipboard-list',cls:d<0?'r':'o',h:'#/household?id='+pc.id,t:`مهمة شراء: ${esc(t.title)}${num(t.qty)?' · '+fi(num(t.qty))+' '+esc(t.unit||''):''}`,s:esc(pc.name)+(pc.holderName&&!PERMS()?' · '+esc(pc.holderName):''),chip:d<0?`متأخرة ${-d} يوم`:d===0?'اليوم':`بعد ${d} يوم`})}
 /* فواتير العُهد بانتظار الاعتماد */""")

# إشعار صاحب العُهدة بمهمة جديدة وصلت بالمزامنة
rep("for(const d of data.invoices||[])if(USER&&d._owner&&d._owner!==USER.id&&!d.deletedAt&&!byIdAny('invoices',d.id))(window._others=window._others||[]).push(d);",
    "for(const d of data.invoices||[])if(USER&&d._owner&&d._owner!==USER.id&&!d.deletedAt&&!byIdAny('invoices',d.id))(window._others=window._others||[]).push(d);if(PERMS())for(const d of data.pettyCash||[]){const o=byIdAny('pettyCash',d.id);if(o)for(const t of d.tasks||[])if(!t._del&&!(o.tasks||[]).some(x=>x.id===t.id))(window._newTasks=window._newTasks||[]).push(t)}")
rep("S.settings.cloudSeq=seq;S.settings.permsPulledFor=pk;await saveSettings();othersNotify();",
    "S.settings.cloudSeq=seq;S.settings.permsPulledFor=pk;await saveSettings();othersNotify();tasksNotify();")

# المعالجات
ACTS = r""" tkNew:el=>tkModal(byId('pettyCash',el.dataset.id)),tkEdit:el=>{const pc=byId('pettyCash',el.dataset.id);tkModal(pc,(pc.tasks||[]).find(t=>t.id===el.dataset.t))},
 tkDo:el=>{const pc=byId('pettyCash',el.dataset.id);const t=(pc.tasks||[]).find(x=>x.id===el.dataset.t);const inv=tkInv(t);inv?hhAddModal(pc,inv,t):hhAddModal(pc,null,t)},
 tkSave:async el=>{const title=$('#tk_title').value.trim();if(!title)return toast('اكتب ما المطلوب شراؤه');const pc=clone(byId('pettyCash',el.dataset.id));pc.tasks=pc.tasks||[];let t=el.dataset.t?pc.tasks.find(x=>x.id===el.dataset.t):null;if(!t){t={id:uid('tk'),createdAt:nowISO(),createdBy:(USER&&USER.displayName)||''};pc.tasks.push(t)}
  const pid=$('#tk_proj')?$('#tk_proj').value:'';Object.assign(t,{title,qty:$('#tk_qty').value.trim()===''?'':r3(num($('#tk_qty').value)),unit:$('#tk_unit').value.trim(),cat:$('#tk_cat').value,projectId:pid,projectLabel:pid?projName(pid):'',budgetItemId:($('#tk_item')||{}).value||'',est:$('#tk_est').value.trim()===''?'':r3(num($('#tk_est').value)),dueDate:$('#tk_due').value,notes:$('#tk_notes').value.trim()});
  await commit('pettyCash',pc,el.dataset.t?'تم تعديل المهمة':'أُرسلت المهمة إلى '+(pc.holderName||'صاحب العُهدة'));closeModal();rerender()},
 tkDel:async el=>{if(!await ask('حذف مهمة الشراء؟ لا تتأثر الفاتورة إن كانت سُجّلت.',{ok:'حذف',danger:true}))return;const pc=clone(byId('pettyCash',el.dataset.id));pc.tasks=(pc.tasks||[]).filter(t=>t.id!==el.dataset.t);await commit('pettyCash',pc,'تم حذف المهمة');rerender()},
 apOpen:el=>"""
rep(" apOpen:el=>", ACTS)
rep("apOpen:['*'],", "apOpen:['*'],tkNew:['pettyCash+'],tkEdit:['pettyCash+'],tkSave:['pettyCash+'],tkDel:['pettyCash+'],tkDo:['pettyCash'],")
rep("else if(t.id==='ap_proj')apItems();", "else if(t.id==='ap_proj')apItems();else if(t.id==='tk_proj')tkItems();")

MOD = r"""
/* ================= مهام الشراء في العُهدة ================= */
const TK_UNITS=['كيس','طن','متر','متر مكعب','حبة','لوح','لتر','نقلة','كرتون','رول'];
const TK_ITEMS=['إسمنت','حديد تسليح','رمل','بلوك','طابوق','بحص','خشب','أنابيب','أسلاك كهرباء','دهان','بلاط','وقود السيارة'];
const tkInv=t=>t&&live('invoices').find(i=>i.taskId===t.id);
function tkState(pc,t){const i=tkInv(t);if(!i)return['open',t.dueDate&&dayDiff(t.dueDate)<0?`متأخرة ${-dayDiff(t.dueDate)} يوم`:'مفتوحة',t.dueDate&&dayDiff(t.dueDate)<0?'bad':'gray'];
 return i.approval==='approved'?['approved','معتمدة','ok',i]:i.approval==='rejected'?['rejected','مرفوضة، صحّحها','bad',i]:pc.household?['done','تمت','ok',i]:['done','نُفّذت، بانتظار الاعتماد','warn',i]}
function tkRow(pc,t,mini){const [st,lab,cls,inv]=tkState(pc,t);const owner=!PERMS()||lvl('pettyCash')>=3;const holder=PERMS()&&lvl('pettyCash')>=2;
 return `<div class="li" style="cursor:default"><div class="thumb">${I(catIc(t.cat))}</div><div class="grow"><div class="t">${esc(t.title)}${num(t.qty)?` · ${fi(num(t.qty))} ${esc(t.unit||'')}`:''}</div>
 <div class="small muted"><span class="badge ${cls}">${lab}</span>${t.dueDate?` · قبل <span class="nw">${esc(t.dueDate)}</span>`:''}${!mini&&t.projectLabel?' · '+esc(t.projectLabel):''}${!mini&&num(t.est)?' · التقدير '+M(num(t.est)):''}${inv?' · '+M(loc(inv)):''}${!mini&&t.notes?' · '+esc(t.notes):''}</div></div>
 ${holder&&(st==='open'||st==='rejected')?`<button class="btn sm pri" data-act="tkDo" data-id="${pc.id}" data-t="${t.id}">${st==='open'?'تنفيذ':'تصحيح'}</button>`:''}
 ${!PERMS()&&inv&&inv.approval==='pending'?`<button class="btn sm pri" data-act="apOpen" data-inv="${inv.id}">اعتماد</button>`:''}
 ${owner&&!mini?`<button class="btn sm ghost" data-act="tkEdit" data-id="${pc.id}" data-t="${t.id}" title="تعديل" aria-label="تعديل">${I('pencil')}</button><button class="btn sm ghost" data-act="tkDel" data-id="${pc.id}" data-t="${t.id}" title="حذف" aria-label="حذف">${I('trash-2')}</button>`:''}</div>`}
function tasksCard(pc){const T=[...(pc.tasks||[])];const owner=!PERMS()||lvl('pettyCash')>=3;if(!T.length&&!owner)return '';
 const ord={open:0,rejected:1,done:2,approved:3};T.sort((a,b)=>ord[tkState(pc,a)[0]]-ord[tkState(pc,b)[0]]||(a.dueDate||'9').localeCompare(b.dueDate||'9'));
 const done=T.filter(t=>tkState(pc,t)[0]==='approved');const act=T.filter(t=>tkState(pc,t)[0]!=='approved');
 return `<div class="card" style="margin-top:12px;padding:10px 12px"><div class="hdr"><h3 style="margin:0">${I('clipboard-list')} مهام الشراء${act.length?` <span class="badge gray">${act.length}</span>`:''}</h3>${owner?`<button class="btn sm" data-act="tkNew" data-id="${pc.id}">${I('plus')} مهمة جديدة</button>`:''}</div>
 ${act.length?act.map(t=>tkRow(pc,t)).join(''):`<div class="small muted">${owner?'أرسل مهمة شراء محددة (مثلاً: إسمنت، 50 كيساً، لمشروع بناء المنزل). يفتحها '+(pc.holderName?esc(pc.holderName):'صاحب العُهدة')+' ويسجّل المبلغ والفاتورة والكمية، ثم تعتمدها.':'لا توجد مهام مفتوحة.'}</div>`}
 ${done.length?`<details style="margin-top:6px"><summary class="small muted" style="cursor:pointer">المهام المعتمدة (${done.length})</summary>${done.map(t=>tkRow(pc,t)).join('')}</details>`:''}</div>`}
function tkOpenList(pc,n){const T=(pc.tasks||[]).filter(t=>['open','rejected'].includes(tkState(pc,t)[0])).sort((a,b)=>(a.dueDate||'9').localeCompare(b.dueDate||'9'));
 return T.length?`<div style="margin-bottom:8px"><div class="small" style="font-weight:600;margin-bottom:4px">${I('clipboard-list')} مهام مطلوبة منك (${T.length})</div>${T.slice(0,n).map(t=>tkRow(pc,t,1)).join('')}</div>`:''}
function tkItems(){const pid=($('#tk_proj')||{}).value;const box=$('#tk_itemBox');if(!box)return;const its=pid?live('budgetItems').filter(b=>b.projectId===pid):[];
 box.innerHTML=its.length?`<label class="f"><span>البند</span><select id="tk_item">${opts(Object.fromEntries(its.map(b=>[b.id,b.name])),its.some(b=>b.id===window._tkItem)?window._tkItem:'','— بدون بند —')}</select></label>`:''}
function tkModal(pc,t){t=t||{cat:pc.household?HH_CATS[0][0]:CUST_CATS[0][0],projectId:pc.projectId||'',dueDate:addMonths(today(),0)};window._tkItem=t.budgetItemId||'';const CL=pcCats(pc);
 openModal(`<h3>${t.id?'تعديل مهمة شراء':'مهمة شراء جديدة'}: ${esc(pc.name)}</h3><div class="fg">
 <label class="f"><span>ما المطلوب شراؤه *</span><input id="tk_title" list="dl_tki" value="${esc(t.title)}" placeholder="مثال: إسمنت"><datalist id="dl_tki">${TK_ITEMS.map(x=>`<option value="${x}">`).join('')}</datalist></label>
 <label class="f"><span>الكمية</span><input id="tk_qty" inputmode="decimal" value="${esc(t.qty??'')}" placeholder="مثال: 50"></label>
 <label class="f"><span>الوحدة</span><input id="tk_unit" list="dl_tku" value="${esc(t.unit)}" placeholder="مثال: كيس"><datalist id="dl_tku">${TK_UNITS.map(x=>`<option value="${x}">`).join('')}</datalist></label>
 <label class="f"><span>الفئة</span><select id="tk_cat">${opts(Object.fromEntries(CL.map(([k])=>[k,k])),t.cat||CL[0][0])}</select></label>
 ${live('projects').length?`<label class="f"><span>للمشروع</span><select id="tk_proj">${opts(Object.fromEntries(live('projects').map(p=>[p.id,p.name])),t.projectId||'','— دون مشروع —')}</select></label><div id="tk_itemBox"></div>`:''}
 <label class="f"><span>المبلغ التقديري</span><input id="tk_est" inputmode="decimal" value="${esc(t.est??'')}" placeholder="اختياري"></label>
 <label class="f"><span>آخر موعد</span><input type="date" id="tk_due" value="${esc(t.dueDate||'')}"></label></div>
 <label class="f"><span>تفاصيل للمنفّذ</span><input id="tk_notes" value="${esc(t.notes)}" placeholder="مثال: إسمنت مقاوم، التوصيل للموقع"></label>
 <div class="small muted">تظهر المهمة في هاتف ${pc.holderName?esc(pc.holderName):'صاحب العُهدة'} مع إشعار، وعند تنفيذها تصلك فاتورتها للاعتماد على المشروع والبند المحددين هنا.</div>
 <div class="btns"><button class="btn pri" data-act="tkSave" data-id="${pc.id}" data-t="${esc(t.id||'')}">${t.id?'حفظ':'إرسال المهمة'}</button><button class="btn" data-act="close">إلغاء</button></div>`);setTimeout(tkItems,30)}
function tasksNotify(){const L0=window._newTasks||[];window._newTasks=[];if(!L0.length)return;const msg=L0.length===1?`مهمة شراء جديدة: ${L0[0].title}${num(L0[0].qty)?' · '+fi(num(L0[0].qty))+' '+(L0[0].unit||''):''}`:`${L0.length} مهام شراء جديدة`;
 toast(msg);addLog('sync','المهام',msg);const ln=LN();if(ln)ln.schedule({notifications:[{id:Math.floor(Date.now()/1000)%2000000000+1,title:'فواتيري',body:msg,smallIcon:'ic_stat_fawateer',extra:{h:'#/household'}}]}).catch(()=>{})}
"""
rep("\n/* ================= العُهد واعتماد فواتيرها ================= */", MOD + "\n/* ================= العُهد واعتماد فواتيرها ================= */")
rep("""<div class="card"><div class="hdr"><h3>${I('shopping-basket')} ${esc(pc.name)}</h3><button class="btn pri" data-act="hhAdd" data-id="${pc.id}">""", """<div class="card"><div class="hdr"><h3>${I(pc.household?'shopping-basket':'wallet-cards')} ${esc(pc.name)}</h3><button class="btn pri" data-act="hhAdd" data-id="${pc.id}">""")
open(P, 'w', encoding='utf8').write(s)
print('ok tasks')

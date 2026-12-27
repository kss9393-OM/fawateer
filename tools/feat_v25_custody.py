#!/usr/bin/env python3
# 2.5: عُهدة لعضو (مثل الأخ لمواد البناء أو وقود السيارة): يرى عُهدته فقط ويسجّل فواتيرها، والمدير يعتمدها ويوزّعها على المشاريع
import sys
P = 'web/src.html'
s = open(P, encoding='utf8').read()

def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        sys.exit(f'expected {count} got {n}: {old[:110]!r}')
    s = s.replace(old, new)

# ---------- صفحة العُهدة: مصروف البيت أو أي عُهدة ----------
rep("function vHousehold(q){const H=hhList();const adm=!PERMS();",
    "function vHousehold(q){let H=pcVisible();if(q.id){const x=byId('pettyCash',q.id);if(x&&!H.includes(x))H=[x,...H]}const adm=!PERMS();")
rep("const pc=H.find(p=>p.id===q.id)||H[0];const mk=q.m||today().slice(0,7);const c=hhMonth(pc,mk);",
    "const pc=H.find(p=>p.id===q.id)||H[0];const mk=q.m||today().slice(0,7);const c=hhMonth(pc,mk);const pend=c.L.filter(i=>i.approval==='pending').length;")
rep("return{title:'مصروف البيت',back:true,tab:'exp',html:`${H.length>1?",
    "return{title:pc.household?'مصروف البيت':pc.name,back:true,tab:'exp',html:`${H.length>1?")
rep(""" <div class="stat"><div class="l">عدد المصروفات</div><div class="v">${c.L.length}</div></div></div>""",
    """ <div class="stat"><div class="l">عدد المصروفات</div><div class="v">${c.L.length}</div>${pend?`<div class="small" style="color:var(--warn)">${pend} بانتظار الاعتماد</div>`:''}</div></div>
 ${!pc.household&&PERMS()?'<div class="small muted" style="margin-top:6px">كل فاتورة تسجّلها هنا يعتمدها مدير الحساب ويوزّعها على المشروع المناسب، ويمكنك تعديلها أو حذفها ما دامت لم تُعتمد.</div>':''}""")
# الفئات حسب نوع العُهدة
rep("""${cats.length?cats.map(([k,v])=>`<div class="kb" style="grid-template-columns:120px 1fr 80px;margin-bottom:8px"><span>${I((HH_CATS.find(x=>x[0]===k)||[0,'tag'])[1])} ${esc(k)}</span>""",
    """${cats.length?cats.map(([k,v])=>`<div class="kb" style="grid-template-columns:120px 1fr 80px;margin-bottom:8px"><span>${I(catIc(k))} ${esc(k)}</span>""")
rep("""<div class="thumb">${I((HH_CATS.find(x=>x[0]===i.category)||[0,'tag'])[1])}</div><div class="grow"><div class="t">${esc(i.vendorName||i.category||'مصروف')}</div><div class="small muted"><span class="nw">${esc(i.date)}</span>${i.category?' · '+esc(i.category):''}""",
    """<div class="thumb" ${(i.attachments||[])[0]?`data-thumb="${esc(i.attachments[0].fileName)}"`:''}>${I(catIc(i.category))}</div><div class="grow"><div class="t">${esc(i.vendorName||i.category||'مصروف')}</div><div class="small muted">${apBadge(i)?apBadge(i)+' ':''}<span class="nw">${esc(i.date)}</span>${i.category?' · '+esc(i.category):''}${i.approval==='rejected'&&i.rejectReason?` · <span style="color:var(--bad)">سبب الرفض: ${esc(i.rejectReason)}</span>`:''}""")
rep("""${hhMine(i)?`<button class="btn sm ghost" data-act="hhExpEdit\"""",
    """${!PERMS()&&i.approval==='pending'?`<button class="btn sm pri" data-act="apOpen" data-inv="${i.id}">اعتماد</button>`:''}${hhMine(i)?`<button class="btn sm ghost" data-act="hhExpEdit\"""")
rep("const hhMine=i=>!PERMS()||lvl('pettyCash')>=3||(lvl('pettyCash')>=2&&i._owner===USER.id);",
    "const hhMine=i=>!PERMS()||lvl('pettyCash')>=3||(lvl('pettyCash')>=2&&i._owner===USER.id&&i.approval!=='approved'&&!(i.allocations||[]).length);")
rep("""const cat0=inv&&HH_CATS.some(x=>x[0]===inv.category)?inv.category:HH_CATS[0][0];""",
    """const CL=pcCats(pc);const cat0=inv&&CL.some(x=>x[0]===inv.category)?inv.category:CL[0][0];""")
rep("""<div class="chips" id="hh_cats" style="margin-bottom:8px">${HH_CATS.map(([k,ic])=>""",
    """<div class="chips" id="hh_cats" style="margin-bottom:8px">${CL.map(([k,ic])=>""")
# الاعتماد: ما يسجّله عضو محدود في عُهدة غير منزلية يدخل «بانتظار الاعتماد»، وتعديل المرفوض يعيده للانتظار
rep("Object.assign(o,{totalAmount:amt,category:cat,vendorName:vn0,vendorId:v0?v0.id:null,date:$('#hh_date').value||o.date,notes:$('#hh_note').value.trim()});",
    "Object.assign(o,{totalAmount:amt,category:cat,vendorName:vn0,vendorId:v0?v0.id:null,date:$('#hh_date').value||o.date,notes:$('#hh_note').value.trim()});if(PERMS()&&!pc.household){o.approval='pending';delete o.rejectReason}")
rep("tags:['مصروف البيت'],pettyCashId:pc.id,accountId:null,allocations:[],items:[],warranty:{hasWarranty:false},attachments:atts,notes:$('#hh_note').value.trim()},`سُجّل ${mt(amt)} على ${pc.name}`);",
    "tags:[pc.household?'مصروف البيت':'عُهدة'],pettyCashId:pc.id,accountId:null,allocations:[],items:[],warranty:{hasWarranty:false},attachments:atts,notes:$('#hh_note').value.trim(),...(PERMS()&&!pc.household?{approval:'pending'}:{})},PERMS()&&!pc.household?`سُجّل ${mt(amt)} وأُرسل للاعتماد`:`سُجّل ${mt(amt)} على ${pc.name}`);")

# الرئيسية للعضو المحدود: كل عُهده الظاهرة له
rep("const att=smartAlerts().sort((a,b)=>a.d-b.d).slice(0,6);const H=lvl('pettyCash')?hhList():[];",
    "const att=smartAlerts().sort((a,b)=>a.d-b.d).slice(0,6);const H=lvl('pettyCash')?pcVisible():[];")
rep("""<div class="grid"><div class="stat" data-act="open" data-h="#/household?id=${pc.id}" style="cursor:pointer"><div class="l">${c.bud?'المتبقي هذا الشهر':'مصروف هذا الشهر'}</div>""",
    """${pc.household?'':(()=>{const L0=pcCalc(pc).invs.filter(i=>i._owner===USER.id);const pn=L0.filter(i=>i.approval==='pending').length,rj=L0.filter(i=>i.approval==='rejected').length;return pn||rj?`<div class="small" style="margin-bottom:6px">${pn?`<span class="badge warn">${pn} بانتظار الاعتماد</span> `:''}${rj?`<span class="badge bad">${rj} مرفوضة، راجعها</span>`:''}</div>`:''})()}
 <div class="grid"><div class="stat" data-act="open" data-h="#/household?id=${pc.id}" style="cursor:pointer"><div class="l">${c.bud?'المتبقي هذا الشهر':'مصروف هذا الشهر'}</div>""")

# التنقل
rep("['household','household','shopping-basket','مصروف البيت'],", "['household','household','shopping-basket','مصروف البيت'],['approvals','approvals','clipboard-list','اعتماد فواتير العُهد'],")
rep("study:'exp',studyone:'exp',household:'exp',", "study:'exp',studyone:'exp',household:'exp',approvals:'exp',")
rep("case 'household':v=vHousehold(q);break;", "case 'household':v=vHousehold(q);break;case 'approvals':v=vApprovals(q);break;")
rep("study:['tuition',1],studyone:['tuition',1],", "study:['tuition',1],studyone:['tuition',1],approvals:['*'],")
rep("function navList(){return NAV.filter(x=>!Array.isArray(x)||((x[0]!=='study'||!S.settings.hideStudy)&&",
    "function navList(){return NAV.map(x=>Array.isArray(x)&&x[0]==='household'&&PERMS()&&!hhList().length?['household','household','wallet-cards',live('pettyCash').length>1?'عُهدي':'عُهدتي']:x).filter(x=>!Array.isArray(x)||((x[0]!=='study'||!S.settings.hideStudy)&&(x[0]!=='approvals'||live('pettyCash').some(p=>!p.household))&&")
rep("function hhTile(){const H=hhList();if(!H.length)return PERMS()?'':",
    "function hhTile(){if(PERMS()&&!hhList().length)return live('pettyCash').map(pc=>{const c=pcCalc(pc);return hubTile('#/household?id='+pc.id,'wallet-cards',pc.name,M(c.remaining),'المتبقي في العُهدة')}).join('');const H=hhList();if(!H.length)return PERMS()?'':")
rep("...(S.settings.hideStudy?[]:[studyTile()]),hhTile(),", "...(S.settings.hideStudy?[]:[studyTile()]),hhTile(),...(pcPending().length&&!PERMS()?[hubTile('#/approvals','clipboard-list','اعتماد فواتير العُهد',String(pcPending().length),'بانتظار اعتمادك','warn')]:[]),")

# الإشعار عند إضافة عضو: يفتح صفحة الاعتماد إن كانت بانتظاره
rep("extra:{h:L0.length===1?'#/inv/'+L0[0].id:'#/household'}", "extra:{h:L0.some(d=>d.approval==='pending')?'#/approvals':L0.length===1?'#/inv/'+L0[0].id:'#/household'}")

# تنبيه المدير
rep(" /* الرسوم الدراسية */\n if(!S.settings.hideStudy)", """ /* فواتير العُهد بانتظار الاعتماد */
 if(!PERMS()){const pn=pcPending();if(pn.length){const by=[...new Set(pn.map(i=>i.createdBy).filter(Boolean))].join('، ');push({k:'ap_'+pn.length+'_'+pn.map(i=>i.id).sort().pop(),d:-9,ic:'clipboard-list',cls:'o',h:'#/approvals',t:`${pn.length} فاتورة عُهدة بانتظار اعتمادك`,s:`${M(r3(pn.reduce((t,i)=>t+loc(i),0)))}${by?' · من '+esc(by):''}`,chip:'اعتماد'})}}
 /* الرسوم الدراسية */
 if(!S.settings.hideStudy)""")

# بطاقة العُهدة في صفحة الجهات: صفحة العُهدة وعدد المنتظِر
rep("""<div class="btns"><button class="btn sm pri" data-act="topup" data-id="${pc.id}">تعبئة</button><button class="btn sm" data-act="open" data-h="#/invform/new?pc=${pc.id}""",
    """${(()=>{const n=c.invs.filter(i=>i.approval==='pending').length;return n?`<div class="small" style="margin-top:6px"><a href="#/approvals"><span class="badge warn">${n} فاتورة بانتظار اعتمادك</span></a></div>`:''})()}
   <div class="btns"><button class="btn sm pri" data-act="topup" data-id="${pc.id}">تعبئة</button><button class="btn sm" data-act="open" data-h="#/household?id=${pc.id}">${I('wallet-cards')} صفحة العُهدة</button><button class="btn sm" data-act="open" data-h="#/invform/new?pc=${pc.id}""")

# ---------- القالب ----------
rep("const PERM_TPL={household:'متابعة ومصروف البيت',", "const PERM_TPL={household:'متابعة ومصروف البيت',custody:'إدارة عُهدة فقط',")
rep(" if(k==='household')return{", " if(k==='custody')return{tpl:'custody',c:{pettyCash:2},scope:{pettyCash:[]}};\n if(k==='household')return{")
rep("${p.tpl==='household'?'يتابع كل شيء", "${p.tpl==='custody'?'لا يرى أي بيانات سوى العُهد التي تحددها أدناه في «العُهد المسموحة»: يسجّل فواتيرها بصورها ويرى رصيدها، وتعتمدها أنت وتوزّعها على المشاريع. يعدّل فاتورته أو يحذفها ما دامت لم تُعتمد.':p.tpl==='household'?'يتابع كل شيء")
rep("{household:'متابعة ومصروف البيت: يشاهد فقط ويدير مصروف البيت',", "{household:'متابعة ومصروف البيت: يشاهد فقط ويدير مصروف البيت',custody:'إدارة عُهدة فقط: يسجّل فواتير عُهدته وتعتمدها أنت',")
rep(" if(!$('#pm_inv_all').checked)p.scope.inv=",
    " if(p.tpl==='custody'||PM.p.tpl==='custody'){p.scope.pettyCash=live('pettyCash').map(x=>x.id).filter(id=>$(`#pm_pettyCash_${id}`)&&$(`#pm_pettyCash_${id}`).checked)}\n if(!$('#pm_inv_all').checked)p.scope.inv=")
rep(" permSave:async()=>{const p=permRead();", " permSave:async()=>{const p=permRead();if(p&&p.tpl==='custody'&&!(p.scope.pettyCash||[]).length)return toast('حدد العُهدة التي يديرها من «العُهد المسموحة»');")
rep("p_perms:permNorm(permTpl($('#um_role').value))});",
    "p_perms:permNorm(permTpl($('#um_role').value))});if($('#um_role').value==='custody')setTimeout(()=>toast('حدد العُهدة التي يديرها: زر «الصلاحيات» بجانب اسمه ← «العُهد المسموحة»'),900);")

# ---------- المعالجات ----------
ACTS = r""" apOpen:el=>apModal(byId('invoices',el.dataset.inv)),
 apProj:()=>apItems(),
 apSave:async el=>{const o=clone(byId('invoices',el.dataset.inv));const pid=$('#ap_proj').value,bid=$('#ap_item')?$('#ap_item').value:'';
  Object.assign(o,{approval:'approved',approvedBy:(USER&&USER.displayName)||'',approvedAt:nowISO(),category:$('#ap_cat').value.trim()||o.category,allocations:pid?[{projectId:pid,budgetItemId:bid||null,amount:r3(num(o.totalAmount))}]:[]});delete o.rejectReason;
  await commit('invoices',o,pid?'اعتُمدت ووُزّعت على '+projName(pid):'اعتُمدت');closeModal();rerender()},
 apReject:async el=>{const r=await ask('سبب الرفض (يظهر لصاحب العُهدة ليصحّح الفاتورة):',{ok:'رفض',danger:true,input:{type:'text',value:'',ph:'مثال: الصورة غير واضحة'}});if(r===false||r==null)return;
  const o=clone(byId('invoices',el.dataset.inv));Object.assign(o,{approval:'rejected',rejectReason:typeof r==='string'?r.trim():'',allocations:[]});delete o.approvedAt;delete o.approvedBy;await commit('invoices',o,'رُفضت الفاتورة');closeModal();rerender()},
 hhExpEdit:el=>"""
rep(" hhExpEdit:el=>", ACTS)
rep("hhExpDel:['pettyCash'],", "hhExpDel:['pettyCash'],apOpen:['*'],apSave:['*'],apReject:['*'],apProj:['*'],")
rep("else if(t.id==='st_stage')stLvUpd();", "else if(t.id==='st_stage')stLvUpd();else if(t.id==='ap_proj')apItems();")

MOD = r"""
/* ================= العُهد واعتماد فواتيرها ================= */
const CUST_CATS=[['مواد بناء','hammer'],['وقود السيارة','fuel'],['صيانة','wrench'],['عمالة وأجور','users'],['نقل وتوصيل','truck'],['أدوات ومعدات','package'],['مصاريف متنوعة','tag']];
const pcCats=pc=>pc&&pc.household?HH_CATS:CUST_CATS;
const catIc=k=>([...HH_CATS,...CUST_CATS].find(x=>x[0]===k)||[0,'tag'])[1];
const pcVisible=()=>PERMS()?live('pettyCash'):hhList();
const pcPending=()=>live('invoices').filter(i=>i.approval==='pending'&&i.pettyCashId);
const apBadge=i=>i.approval==='pending'?'<span class="badge warn">بانتظار الاعتماد</span>':i.approval==='rejected'?'<span class="badge bad">مرفوضة</span>':i.approval==='approved'?`<span class="badge ok">معتمدة${!PERMS()&&(i.allocations||[])[0]?' · '+esc(projName(i.allocations[0].projectId)):''}</span>`:'';
function apItems(){const pid=($('#ap_proj')||{}).value;const box=$('#ap_itemBox');if(!box)return;const its=pid?live('budgetItems').filter(b=>b.projectId===pid):[];
 box.innerHTML=its.length?`<label class="f"><span>البند</span><select id="ap_item">${opts(Object.fromEntries(its.map(b=>[b.id,b.name])),'','— بدون بند —')}</select></label>`:''}
function apModal(i){const pc=byId('pettyCash',i.pettyCashId)||{};const pid=((i.allocations||[])[0]||{}).projectId||pc.projectId||'';const att=(i.attachments||[])[0];
 openModal(`<h3>اعتماد فاتورة عُهدة</h3>
 <div class="row" style="gap:10px;align-items:center;margin-bottom:8px">${att?`<div class="thumb" data-thumb="${esc(att.fileName)}" data-act="view" data-fn="${esc(att.fileName)}" style="cursor:zoom-in;width:64px;height:64px"></div>`:''}<div><b>${M(loc(i))}</b> · ${esc(i.vendorName||i.category||'')}<div class="small muted">${esc(pc.name||'')} · <span class="nw">${esc(i.date)}</span>${i.createdBy?' · سجّلها '+esc(i.createdBy):''}${i.notes?' · '+esc(i.notes):''}</div></div></div>
 <div class="fg"><label class="f"><span>المشروع</span><select id="ap_proj">${opts(Object.fromEntries(live('projects').map(p=>[p.id,p.name])),pid,'— دون مشروع —')}</select></label><div id="ap_itemBox"></div>
 <label class="f"><span>الفئة</span><input id="ap_cat" value="${esc(i.category||'')}"></label></div>
 <div class="small muted">عند الاعتماد تُحتسب الفاتورة على المشروع والبند المختارين، وتُقفل فلا يعدّلها صاحب العُهدة.</div>
 <div class="btns"><button class="btn pri" data-act="apSave" data-inv="${i.id}">${I('check')} اعتماد</button><button class="btn danger" data-act="apReject" data-inv="${i.id}">رفض</button><button class="btn" data-act="close">إلغاء</button></div>`);setTimeout(apItems,30)}
function vApprovals(q){const st=['pending','approved','rejected'].includes(q.s)?q.s:'pending';const all=live('invoices').filter(i=>i.pettyCashId&&i.approval);const L0=all.filter(i=>i.approval===st).sort((a,b)=>(b.date||'').localeCompare(a.date||''));
 const lab={pending:'بانتظار الاعتماد',approved:'معتمدة',rejected:'مرفوضة'};const sum=r3(L0.reduce((t,i)=>t+loc(i),0));
 return{title:'اعتماد فواتير العُهد',back:true,tab:'exp',html:`<div class="chips scroll">${Object.entries(lab).map(([k,t])=>`<button class="chip ${st===k?'on':''}" data-act="open" data-h="#/approvals?s=${k}">${t} (${all.filter(i=>i.approval===k).length})</button>`).join('')}</div>
 ${L0.length?`<div class="small muted" style="margin:4px 0 8px">${L0.length} فاتورة · ${M(sum)}</div>`:''}
 <div class="card">${L0.length?L0.map(i=>{const pc=byId('pettyCash',i.pettyCashId)||{};const att=(i.attachments||[])[0];return `<div class="li" style="cursor:default"><div class="thumb" ${att?`data-thumb="${esc(att.fileName)}" data-act="view" data-fn="${esc(att.fileName)}" style="cursor:zoom-in"`:''}>${I(catIc(i.category))}</div>
  <div class="grow"><div class="t">${esc(i.vendorName||i.category||'مصروف')} ${apBadge(i)}</div><div class="small muted">${esc(pc.name||'')}${pc.holderName?' · '+esc(pc.holderName):''} · <span class="nw">${esc(i.date)}</span>${i.category?' · '+esc(i.category):''}${i.createdBy?' · سجّلها '+esc(i.createdBy):''}${i.rejectReason?' · سبب الرفض: '+esc(i.rejectReason):''}</div></div>
  <b>${M(loc(i))}</b>${st==='pending'?`<button class="btn sm pri" data-act="apOpen" data-inv="${i.id}">اعتماد</button>`:`<button class="btn sm" data-act="apOpen" data-inv="${i.id}" title="تغيير">${I('pencil')}</button>`}</div>`}).join('')
 :`<div class="empty"><div class="emptyic">${I('clipboard-list')}</div><h3>${st==='pending'?'لا توجد فواتير بانتظار اعتمادك':'لا يوجد'}</h3><p class="small">ما يسجّله أصحاب العُهد من فواتير يظهر هنا لتعتمده وتوزّعه على المشاريع.</p></div>`}</div>`}}
"""
rep("\n/* ================= الرئيسية للعضو محدود الصلاحية ================= */", MOD + "\n/* ================= الرئيسية للعضو محدود الصلاحية ================= */")
rep("""if(touch&&typeof PERMS==='function'&&PERMS()&&coll!=='users'){const pv=S[coll].find(x=>x.id===obj.id);""", """if(touch&&typeof PERMS==='function'&&PERMS()&&coll!=='users'){const pv=S[coll].find(x=>x.id===obj.id);if(coll==='invoices'&&obj.pettyCashId){const pcr=byId('pettyCash',obj.pettyCashId);if(pcr&&!pcr.household){if(pv&&pv.approval==='approved'){PERM_DENY=true;if(Date.now()-(window._lastClick||0)<15000){const er=new Error('هذه الفاتورة معتمدة، ولا يعدّلها إلا مدير الحساب');er.perm=true;throw er}return pv}if(!obj.deletedAt){obj.approval='pending';delete obj.approvedBy;delete obj.approvedAt}}}""")
open(P, 'w', encoding='utf8').write(s)
print('ok custody')

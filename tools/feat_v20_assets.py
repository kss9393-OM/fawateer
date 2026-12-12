#!/usr/bin/env python3
# 2.0: صيانة وتطوير الأصول (العقارات)، الصيانة الدورية، ربط المشاريع بالعقارات، وتقرير الإشغال التفصيلي
import sys
P = 'web/src.html'
s = open(P, encoding='utf8').read()

def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        sys.exit(f'expected {count} got {n}: {old[:110]!r}')
    s = s.replace(old, new)

# ---------- التنقل ----------
rep("['props','props','house','ربحية العقارات'],", "['occupancy','occupancy','door-open','تقرير الإشغال'],['props','props','house','ربحية العقارات'],")
rep("properties:'inc',property:'inc',", "properties:'inc',property:'inc',occupancy:'inc',")
rep("case 'properties':v=vProperties();break;", "case 'properties':v=vProperties();break;case 'occupancy':v=vOcc();break;")
rep("const MORE_KEEP=['#/analytics','#/prices','#/props',", "const MORE_KEEP=['#/analytics','#/prices','#/occupancy','#/props',")
rep("['#/props','house','ربحية العقارات',", "['#/occupancy','door-open','تقرير الإشغال','الوحدات المؤجرة والشاغرة ومدة الشغور والعقود المنتهية قريباً'],['#/props','house','ربحية العقارات',")
rep("hubTile('#/rents','key-round','الإيجارات',", "hubTile('#/occupancy','door-open','الإشغال',(()=>{const u=propsReg().flatMap(p=>(p.units||[]).map(x=>[p,x]));return u.length?Math.round(u.filter(([p,x])=>unitRental(p,x)).length/u.length*100)+'%':'—'})(),'نسبة الوحدات المؤجرة'),hubTile('#/rents','key-round','الإيجارات',")

# ---------- الفاتورة: الوحدة ونوع المصروف ----------
rep("""<label class="f"><span>العقار</span><select data-f="propertyName">${opts(Object.fromEntries(propNames().map(n=>[n,n])),F.propertyName,'— لا —')}</select></label>`:''}""",
    """<label class="f"><span>العقار</span><select data-f="propertyName">${opts(Object.fromEntries(propNames().map(n=>[n,n])),F.propertyName,'— لا —')}</select></label>${F.propertyName?(()=>{const p=propsReg().find(x=>norm(x.name)===norm(F.propertyName));return `${p&&(p.units||[]).length?`<label class="f"><span>الوحدة</span><select data-f="unitId">${opts(Object.fromEntries(p.units.map(u=>[u.id,u.name])),F.unitId,'— العقار كله —')}</select></label>`:''}<label class="f"><span>نوع المصروف على العقار</span><select data-f="assetKind">${opts(Object.fromEntries(Object.entries(AKIND).map(([k,v])=>[k,v[0]])),F.assetKind||'maintenance')}</select></label>`})():''}`:''}""")
rep("items:[],contractId:'',accountId:defAcc('cash'),propertyName:'',", "items:[],contractId:'',accountId:defAcc('cash'),propertyName:'',unitId:'',assetKind:'',maintPlanId:'',")
rep("contractId:c.contractId||'',retentionRelease:!!c.retentionRelease,accountId:c.accountId||'',propertyName:c.propertyName||'',",
    "contractId:c.contractId||'',retentionRelease:!!c.retentionRelease,accountId:c.accountId||'',propertyName:c.propertyName||'',unitId:c.unitId||'',assetKind:c.assetKind||'',maintPlanId:c.maintPlanId||'',")
rep("accountId:F.pettyCashId?null:(F.accountId||null),propertyName:F.propertyName||'',",
    "accountId:F.pettyCashId?null:(F.accountId||null),propertyName:F.propertyName||'',unitId:F.propertyName?(F.unitId||''):'',assetKind:F.propertyName?(F.assetKind||'maintenance'):'',maintPlanId:F.propertyName?(F.maintPlanId||''):'',")
rep("if(k==='warranty.hasWarranty')rerender();", "if(k==='warranty.hasWarranty')rerender();if(k==='propertyName'){F.unitId='';if(!F.assetKind)F.assetKind='maintenance';rerender()}")
rep("function newForm(q){if(q.contract){",
    """function newForm(q){if(q.prop){const p=byId('wealth',q.prop);if(p){const f=newForm({...q,prop:''});const pl=q.plan?(p.maint||[]).find(m=>m.id===q.plan):null;const k=q.kind||'maintenance';
  return{...f,propertyName:p.name,unitId:q.unit||(pl&&pl.unitId)||'',assetKind:k,maintPlanId:pl?pl.id:'',category:k==='development'?'تطوير وتحسين':k==='operating'?'خدمات':'صيانة',notes:pl?pl.name:'',totalAmount:pl&&num(pl.estCost)?String(num(pl.estCost)):''}}}
 if(q.contract){""")
rep("""${inv.propertyName?`${I('house')} عقار ${esc(inv.propertyName)}`:''}""",
    """${inv.propertyName?(()=>{const p=propsReg().find(x=>norm(x.name)===norm(inv.propertyName));const u=p&&inv.unitId?(p.units||[]).find(x=>x.id===inv.unitId):null;return `${I('house')} ${p?`<a href="#/property/${p.id}">${esc(inv.propertyName)}</a>`:'عقار '+esc(inv.propertyName)}${u?' · '+esc(u.name):''}${inv.assetKind?` <span class="badge ${AKIND[inv.assetKind]?.[2]||'gray'}">${AKIND[inv.assetKind]?.[0]||''}</span>`:''}`})():''}""")
# تقديم موعد خطة الصيانة عند تسجيل تنفيذها
rep(" const old=byId('invoices',F.id)||{};const w=F.warranty;",
    """ if(F.maintPlanId&&F.propertyName&&F.status!=='commitment'&&!(byId('invoices',F.id)||{}).maintPlanId){const p=propsReg().find(x=>norm(x.name)===norm(F.propertyName));if(p){const np=clone(p);const m=(np.maint||[]).find(x=>x.id===F.maintPlanId);if(m){m.lastDate=F.date||today();m.nextDate=addMonths(F.date||today(),num(m.everyMonths)||12);await save('wealth',np)}}}
 const old=byId('invoices',F.id)||{};const w=F.warranty;""")

# ---------- ربط المشروع بالعقار ----------
rep("""<input id="pm_budget" inputmode="decimal" value="${p?.totalBudget??''}" placeholder="تُحسب من البنود إن تُركت فارغة"></label></div>""",
    """<input id="pm_budget" inputmode="decimal" value="${p?.totalBudget??''}" placeholder="تُحسب من البنود إن تُركت فارغة"></label>
 ${propsReg().length?`<label class="f"><span>مرتبط بعقار (تطوير أو تحسين)</span><select id="pm_prop">${opts(Object.fromEntries(propsReg().map(x=>[x.id,x.name])),p?.propertyId||window._projPropPreset||'','— لا —')}</select></label>`:''}</div>""")
rep("p.isPinned=$('#pm_pin').checked;", "p.isPinned=$('#pm_pin').checked;if($('#pm_prop'))p.propertyId=$('#pm_prop').value||null;window._projPropPreset=null;")
rep("""${p.notes?`<div class="small muted" style="margin-bottom:8px">${esc(p.notes)}</div>`:''}""",
    """${p.propertyId&&byId('wealth',p.propertyId)?`<div class="small" style="margin-bottom:8px">${I('building-2')} مشروع تطوير على <a href="#/property/${p.propertyId}">${esc(byId('wealth',p.propertyId).name)}</a></div>`:''}${p.notes?`<div class="small muted" style="margin-bottom:8px">${esc(p.notes)}</div>`:''}""")

# ---------- صفحة العقار ----------
rep("""<th>الوحدة</th><th>النوع</th><th>المستأجر</th><th>الإيجار</th><th>الحالة</th><th></th></tr>""",
    """<th>الوحدة</th><th>النوع</th><th>المستأجر</th><th>الإيجار</th><th>صيانة ${today().slice(0,4)}</th><th>الحالة</th><th></th></tr>""")
rep("""<td>${r?M(c.amt)+' <span class="small muted">'+freqOf(r)[0]+'</span>':num(u.rent)?'<span class="muted">'+M(num(u.rent))+' معتاد</span>':'—'}</td>""",
    """<td>${r?M(c.amt)+' <span class="small muted">'+freqOf(r)[0]+'</span>':num(u.rent)?'<span class="muted">'+M(num(u.rent))+' معتاد</span>':'—'}</td><td>${(()=>{const v=r3(assetInvs(p).filter(x=>x.inv.unitId===u.id&&(x.date||'').startsWith(today().slice(0,4))).reduce((t,x)=>t+x.amt,0));return v?`<a href="#/archive?q=${encodeURIComponent(u.name)}">${fmt(v)}</a>`:'<span class="muted">—</span>'})()}</td>""")
rep("""${live('rentals').some(r=>r.endedAt&&(r.propertyId===p.id))?""", """${assetWorkCards(p)}${live('rentals').some(r=>r.endedAt&&(r.propertyId===p.id))?""")

# ---------- الربحية: التشغيل والصيانة منفصلة عن التطوير ----------
rep("const exp=live('invoices').filter(i=>i.propertyName===n&&(i.date||'').startsWith(Y)&&i.status!=='commitment').reduce((t,i)=>t+loc(i),0);",
    "const regP=propsReg().find(p=>norm(p.name)===norm(n));const ai=regP?assetInvs(regP).filter(x=>(x.date||'').startsWith(Y)):live('invoices').filter(i=>i.propertyName===n&&(i.date||'').startsWith(Y)&&i.status!=='commitment').map(i=>({amt:loc(i),kind:i.assetKind||'maintenance'}));const exp=ai.filter(x=>x.kind!=='development').reduce((t,x)=>t+x.amt,0),dev=r3(ai.filter(x=>x.kind==='development').reduce((t,x)=>t+x.amt,0));")
rep("return{n,units,inc:r3(inc),due:r3(due),exp:r3(exp),net,", "return{n,units,inc:r3(inc),due:r3(due),exp:r3(exp),dev,net,")
rep('<th>المصروفات</th><th>الصافي</th><th>العائد السنوي</th>', '<th>تشغيل وصيانة</th><th>الصافي التشغيلي</th><th>العائد السنوي</th><th>تطوير</th>')
rep("""<td>${r.yld==null?'<span class="small muted">أضف قيمة العقار</span>':r.yld.toFixed(1)+'%'}</td></tr>`).join('')}""",
    """<td>${r.yld==null?'<span class="small muted">أضف قيمة العقار</span>':r.yld.toFixed(1)+'%'}</td><td>${r.dev?M(r.dev):'—'}</td></tr>`).join('')}""")
rep("""<div class="stat"><div class="l">مصروفات العقارات</div><div class="v">${M(T('exp'))}</div></div>""",
    """<div class="stat"><div class="l">تشغيل وصيانة</div><div class="v">${M(T('exp'))}</div></div><div class="stat"><div class="l">تطوير وتحسين</div><div class="v">${M(T('dev'))}</div><div class="small muted">إنفاق رأسمالي، لا يُخصم من الصافي التشغيلي</div></div>""")

MOD = r"""
/* ================= صيانة وتطوير الأصول ================= */
const AKIND={maintenance:['صيانة','wrench','warn'],development:['تطوير وتحسين','paint-roller','vio'],operating:['تشغيل وخدمات','zap','gray']};
const MP_TPL=[['صيانة المكيفات',6],['تنظيف خزانات المياه',6],['مكافحة الحشرات',3],['فحص طفايات الحريق',12],['صيانة المضخات',6],['صيانة المصعد',1],['دهان الواجهات',36]];
/* مصروفات العقار: الفواتير المحدد فيها العقار، وفواتير المشاريع المرتبطة به (تطوير) */
function assetInvs(p){const out=[];const nm=norm(p.name);const projs=new Set(live('projects').filter(x=>x.propertyId===p.id).map(x=>x.id));
 for(const i of live('invoices')){if(i.status==='commitment')continue;if(i.propertyName&&norm(i.propertyName)===nm){out.push({inv:i,date:i.date||'',amt:loc(i),kind:i.assetKind||'maintenance'});continue}
  if(projs.size){const al=(i.allocations||[]).filter(a=>projs.has(a.projectId));if(al.length){const v=r3(al.reduce((t,a)=>t+num(a.amount),0)*rate(i));if(v)out.push({inv:i,date:i.date||'',amt:v,kind:'development',proj:al[0].projectId})}}}
 return out.sort((a,b)=>b.date.localeCompare(a.date))}
const planDue=m=>m.nextDate?dayDiff(m.nextDate):null;
function assetWorkCards(p){const Y=today().slice(0,4);const ai=assetInvs(p);const yr=ai.filter(x=>x.date.startsWith(Y));const sum=k=>r3(yr.filter(x=>x.kind===k).reduce((t,x)=>t+x.amt,0));const all=r3(ai.reduce((t,x)=>t+x.amt,0));
 const plans=[...(p.maint||[])].sort((a,b)=>(a.nextDate||'').localeCompare(b.nextDate||''));const projs=live('projects').filter(x=>x.propertyId===p.id);const uN=id=>((p.units||[]).find(u=>u.id===id)||{}).name;
 return `<div class="card"><div class="hdr"><h3>${I('wrench')} الصيانة والتطوير</h3><div class="btns" style="margin:0"><button class="btn sm pri" data-act="open" data-h="#/invform/new?prop=${p.id}&kind=maintenance">${I('wrench')} تسجيل صيانة</button><button class="btn sm" data-act="open" data-h="#/invform/new?prop=${p.id}&kind=development">${I('paint-roller')} تسجيل تطوير</button></div></div>
 <div class="grid"><div class="stat"><div class="l">صيانة ${Y}</div><div class="v">${M(sum('maintenance'))}</div></div><div class="stat"><div class="l">تطوير وتحسين ${Y}</div><div class="v">${M(sum('development'))}</div></div><div class="stat"><div class="l">تشغيل وخدمات ${Y}</div><div class="v">${M(sum('operating'))}</div></div><div class="stat"><div class="l">الإجمالي منذ البداية</div><div class="v">${M(all)}</div><div class="small muted">${ai.length} فاتورة</div></div></div>
 ${ai.length?ai.slice(0,12).map(x=>`<div class="li" data-act="open" data-h="#/inv/${x.inv.id}"><div class="thumb">${I(AKIND[x.kind][1])}</div><div class="grow"><div class="t">${esc(x.inv.vendorName||x.inv.category||'فاتورة')}${x.inv.unitId&&uN(x.inv.unitId)?' · '+esc(uN(x.inv.unitId)):''}</div><div class="small muted">${esc(x.date)} · <span class="badge ${AKIND[x.kind][2]}">${AKIND[x.kind][0]}</span>${x.proj?' · مشروع '+esc(projName(x.proj)):''}${x.inv.notes?' · '+esc(x.inv.notes):''}</div></div><b>${M(x.amt)}</b></div>`).join('')+(ai.length>12?`<div class="small"><a href="#/archive?q=${encodeURIComponent(p.name)}">عرض الكل (${ai.length})</a></div>`:'')
 :'<div class="small muted">سجّل فواتير الصيانة والتطوير لهذا العقار، أو اختر «العقار» في أي فاتورة، لتعرف كم يكلّفك كل عقار وكل وحدة.</div>'}</div>
 <div class="card"><div class="hdr"><h3>${I('calendar-clock')} الصيانة الدورية</h3><button class="btn sm" data-act="mpNew" data-p="${p.id}">${I('plus')} خطة صيانة</button></div>
 ${plans.length?plans.map(m=>{const d=planDue(m);const st=d==null?['—','gray']:d<0?[`متأخرة ${-d} يوم`,'bad']:d<=14?[d===0?'اليوم':`بعد ${d} يوم`,'warn']:['قادمة','gray'];
  return `<div class="li" style="cursor:default"><div class="thumb">${I('wrench')}</div><div class="grow"><div class="t">${esc(m.name)}${m.unitId&&uN(m.unitId)?' · '+esc(uN(m.unitId)):''}</div><div class="small muted">كل ${num(m.everyMonths)} ${num(m.everyMonths)>=3&&num(m.everyMonths)<=10?'أشهر':'شهر'} · الموعد القادم <span class="nw">${esc(m.nextDate||'—')}</span>${m.lastDate?' · آخر تنفيذ '+esc(m.lastDate):''}${num(m.estCost)?' · تقدير '+M(num(m.estCost)):''}</div></div>
  <span class="badge ${st[1]}">${st[0]}</span><div class="btns" style="margin:0"><button class="btn sm pri" data-act="open" data-h="#/invform/new?prop=${p.id}&kind=maintenance&plan=${m.id}${m.unitId?'&unit='+m.unitId:''}">تمّت</button><button class="btn sm" data-act="mpEdit" data-p="${p.id}" data-id="${m.id}" title="تعديل">${I('pencil')}</button></div></div>`}).join('')
 :'<div class="small muted">أضف الصيانة المتكررة (المكيفات، خزانات المياه، طفايات الحريق…) ليذكّرك البرنامج بموعدها، وعند «تمّت» تُسجَّل فاتورتها ويُحدَّد الموعد التالي.</div>'}</div>
 <div class="card"><div class="hdr"><h3>${I('folder')} مشاريع التطوير المرتبطة</h3><div class="btns" style="margin:0"><button class="btn sm" data-act="propProjNew" data-p="${p.id}">${I('plus')} مشروع جديد</button>${live('projects').some(x=>!x.propertyId)?`<button class="btn sm" data-act="propProjLink" data-p="${p.id}">${I('link')} ربط مشروع</button>`:''}</div></div>
 ${projs.length?projs.map(x=>{const st=projStats(x);return `<div class="li" data-act="open" data-h="#/project/${x.id}"><div class="thumb">${I('folder')}</div><div class="grow"><div class="t">${esc(x.name)}</div><div class="small muted">الميزانية ${M(st.budget)} · المصروف ${M(st.spent)}${st.budget?` (${Math.round(st.spent/st.budget*100)}%)`:''}</div></div></div>`}).join('')
 :'<div class="small muted">اربط مشاريع التجديد أو التوسعة بهذا العقار، فتُحتسب مصروفاتها تطويراً عليه.</div>'}</div>`}
function mpModal(p,m){m=m||{everyMonths:6,nextDate:today()};openModal(`<h3>${m.id?'تعديل خطة الصيانة':'خطة صيانة دورية'}: ${esc(p.name)}</h3>
 ${m.id?'':`<div class="chips" style="margin-bottom:8px">${MP_TPL.map(([n,e])=>`<button type="button" class="chip" data-act="mpTpl" data-n="${n}" data-e="${e}">${n}</button>`).join('')}</div>`}
 <div class="fg"><label class="f"><span>الصيانة *</span><input id="mp_name" value="${esc(m.name)}" placeholder="مثال: صيانة المكيفات"></label>
 <label class="f"><span>الوحدة</span><select id="mp_unit">${opts(Object.fromEntries((p.units||[]).map(u=>[u.id,u.name])),m.unitId||'','— العقار كله —')}</select></label>
 <label class="f"><span>تتكرر كل (أشهر)</span><select id="mp_every">${opts({'1':'شهر','2':'شهرين','3':'3 أشهر','4':'4 أشهر','6':'6 أشهر','12':'سنة','24':'سنتين','36':'3 سنوات','60':'5 سنوات'},String(m.everyMonths||6))}</select></label>
 <label class="f"><span>الموعد القادم *</span><input type="date" id="mp_next" value="${esc(m.nextDate||today())}"></label>
 <label class="f"><span>التكلفة التقديرية</span><input id="mp_cost" inputmode="decimal" value="${esc(m.estCost??'')}" placeholder="تدخل في توقّع السيولة"></label>
 <label class="f"><span>الجهة المنفذة</span><input id="mp_vendor" list="dl_mpv" value="${esc(m.vendor)}"><datalist id="dl_mpv">${live('vendors').map(v=>`<option value="${esc(v.name)}">`).join('')}</datalist></label></div>
 <div class="btns"><button class="btn pri" data-act="mpSave" data-p="${p.id}" data-id="${esc(m.id||'')}">حفظ</button>${m.id?`<button class="btn danger" data-act="mpDel" data-p="${p.id}" data-id="${m.id}">${I('trash-2')} حذف</button>`:''}<button class="btn" data-act="close">إلغاء</button></div>`)}

/* ================= تقرير الإشغال ================= */
function unitVacSince(p,u){const past=live('rentals').filter(r=>(r.propertyId===p.id&&r.unitId===u.id)||(!r.unitId&&norm(r.propertyName||'')===norm(p.name)&&norm(r.unitName||'')===norm(u.name)));
 const ends=past.map(r=>r.endedAt||(r.endDate&&r.endDate<today()?r.endDate:'')).filter(Boolean).sort();return{since:ends.pop()||null,ever:past.length>0}}
function occData(){const td=today();const U=[];for(const p of propsReg())for(const u of p.units||[]){const r=unitRental(p,u);const c=r?rentCalc(r):null;const v=r?null:unitVacSince(p,u);
  const since=v?(v.since||(p.createdAt||'').slice(0,10)||null):null;const days=since?Math.max(0,-dayDiff(since)):0;
  U.push({p,u,r,c,since,ever:v?v.ever:true,days,lost:r?0:r3(num(u.rent)*days/30),monthly:r?r3(c.amt/freqOf(r)[1]):0,end:r&&!r.endedAt?r.endDate||'':''})}
 const now=new Date();const trend=[];for(let k=11;k>=0;k--){const d=new Date(now.getFullYear(),now.getMonth()-k,1);const m=mKey(d);const st=m+'-01',en=m+'-31';const occ=U.filter(x=>live('rentals').some(r=>((r.propertyId===x.p.id&&r.unitId===x.u.id)||(!r.unitId&&norm(r.propertyName||'')===norm(x.p.name)&&norm(r.unitName||'')===norm(x.u.name)))&&(r.startDate||'')<=en&&(!r.endedAt||r.endedAt>=st)&&(!r.endDate||r.endDate>=st))).length;
  trend.push({k:m,label:AR_MONTHS[d.getMonth()],y:d.getFullYear(),v:U.length?Math.round(occ/U.length*100):0})}
 return{U,trend}}
function vOcc(){const {U,trend}=occData();const un=unlinkedRentalProps();
 if(!U.length)return{title:'تقرير الإشغال',back:true,tab:'inc',html:`<div class="card empty"><div class="emptyic">${I('door-open')}</div><h3>سجّل عقاراتك ووحداتها أولاً</h3><p class="small">يعتمد التقرير على سجل العقارات والوحدات.</p><button class="btn pri" data-act="open" data-h="#/properties">العقارات والوحدات</button>${un.length?`<p class="small" style="margin-top:8px">أو <a href="javascript:void 0" data-act="propsImport">أنشئها من عقودك الحالية</a></p>`:''}</div>`};
 const occ=U.filter(x=>x.r),vac=U.filter(x=>!x.r);const act=r3(occ.reduce((t,x)=>t+x.monthly,0)),pot=r3(U.reduce((t,x)=>t+(x.r?x.monthly:num(x.u.rent)),0));const vacLoss=r3(vac.reduce((t,x)=>t+num(x.u.rent),0));
 const exp=occ.filter(x=>x.end&&dayDiff(x.end)>=0&&dayDiff(x.end)<=90).sort((a,b)=>a.end.localeCompare(b.end));const noEnd=occ.filter(x=>!x.end).length;
 const byP=propsReg().map(p=>{const xs=U.filter(x=>x.p.id===p.id);const o=xs.filter(x=>x.r);return{p,n:xs.length,o:o.length,pct:xs.length?o.length/xs.length*100:0,act:r3(o.reduce((t,x)=>t+x.monthly,0)),loss:r3(xs.filter(x=>!x.r).reduce((t,x)=>t+num(x.u.rent),0)),late:o.filter(x=>x.c.status==='late').length}}).filter(x=>x.n);
 const byT=Object.entries(UNIT_T).map(([k,v])=>{const xs=U.filter(x=>(x.u.utype||'other')===k);return{k,name:v[0],n:xs.length,o:xs.filter(x=>x.r).length}}).filter(x=>x.n);
 window._occTrend=trend;const pc=Math.round(occ.length/U.length*100);
 return{title:'تقرير الإشغال',back:true,tab:'inc',html:`<div class="grid"><div class="stat"><div class="l">نسبة الإشغال</div><div class="v" style="color:${pc<70?'var(--warn)':'var(--ok)'}">${pc}%</div><div class="small muted">${occ.length} مؤجرة من ${U.length} وحدة</div></div>
 <div class="stat"><div class="l">الوحدات الشاغرة</div><div class="v" style="color:${vac.length?'var(--warn)':'var(--ink)'}">${vac.length}</div>${vac.length?`<div class="small muted">أطولها شغوراً ${Math.max(...vac.map(x=>x.days))} يوم</div>`:''}</div>
 <div class="stat"><div class="l">الإيجار الشهري الفعلي</div><div class="v">${M(act)}</div><div class="small muted">من ${M(pot)} عند الإشغال الكامل</div></div>
 <div class="stat"><div class="l">الفاقد الشهري بسبب الشغور</div><div class="v" style="color:${vacLoss?'var(--bad)':'var(--ink)'}">${M(vacLoss)}</div><div class="small muted">حسب الإيجار المعتاد للوحدات</div></div></div>
 <div class="panel" style="margin-bottom:12px"><div class="ph"><div><h3>الإشغال شهرياً</h3><div class="sub">نسبة الوحدات المؤجرة في كل شهر · آخر 12 شهراً</div></div></div><div class="chart" id="chOcc" style="height:190px" role="img" aria-label="رسم نسبة الإشغال الشهرية"></div></div>
 <div class="dgrid2"><div class="card"><h3>حسب العقار</h3><div class="scrollx"><table class="t"><tr><th>العقار</th><th>الوحدات</th><th>المؤجرة</th><th>الإشغال</th><th>الإيجار الشهري</th><th>فاقد الشغور</th></tr>${byP.map(x=>`<tr data-act="open" data-h="#/property/${x.p.id}" style="cursor:pointer"><td><b>${esc(x.p.name)}</b>${x.late?` <span class="badge bad">${x.late} متأخر</span>`:''}</td><td>${x.n}</td><td>${x.o}</td><td><div class="occbar"><i style="width:${x.pct}%"></i></div>${Math.round(x.pct)}%</td><td>${fmt(x.act)}</td><td style="color:${x.loss?'var(--bad)':''}">${x.loss?fmt(x.loss):'—'}</td></tr>`).join('')}</table></div></div>
 <div class="card"><h3>حسب نوع الوحدة</h3>${byT.map(x=>`<div class="kb" style="grid-template-columns:90px 1fr 64px;margin-bottom:8px"><span>${x.name}</span><div class="bar"><i class="g" style="width:${x.o/x.n*100}%"></i></div><b>${x.o}/${x.n}</b></div>`).join('')}</div></div>
 <div class="card"><h3>الوحدات الشاغرة (${vac.length})</h3>${vac.length?`<div class="scrollx"><table class="t"><tr><th>العقار</th><th>الوحدة</th><th>شاغرة منذ</th><th>المدة</th><th>الإيجار المعتاد</th><th>الإيجار الفائت</th><th></th></tr>${vac.sort((a,b)=>b.days-a.days).map(x=>`<tr><td>${esc(x.p.name)}</td><td><b>${esc(x.u.name)}</b> <span class="small muted">${(UNIT_T[x.u.utype]||UNIT_T.other)[0]}</span></td><td class="nw">${x.since?esc(x.since):'—'}${x.ever?'':' <span class="small muted">(لم تُؤجَّر)</span>'}</td><td style="color:${x.days>90?'var(--bad)':x.days>30?'var(--warn)':''}">${x.days} يوم</td><td>${num(x.u.rent)?fmt(num(x.u.rent)):'—'}</td><td>${x.lost?fmt(x.lost):'—'}</td><td><button class="btn sm pri" data-act="unitRent" data-p="${x.p.id}" data-u="${x.u.id}">تأجير</button></td></tr>`).join('')}</table></div>`:'<div class="small muted">كل الوحدات مؤجرة.</div>'}</div>
 <div class="card"><h3>عقود تنتهي خلال 90 يوماً (${exp.length})</h3>${exp.length?exp.map(x=>`<div class="li" data-act="open" data-h="#/rent/${x.r.id}"><div class="thumb">${I('calendar-clock')}</div><div class="grow"><div class="t">${esc(x.p.name)} · ${esc(x.u.name)} · ${esc(x.r.tenantName)}</div><div class="small muted">ينتهي <span class="nw">${esc(x.end)}</span> · ${M(x.monthly)} شهرياً</div></div><span class="badge ${dayDiff(x.end)<=30?'bad':'warn'}">بعد ${dayDiff(x.end)} يوم</span></div>`).join(''):'<div class="small muted">لا توجد.</div>'}
 ${noEnd?`<div class="small muted" style="margin-top:6px">${noEnd} عقد بلا تاريخ نهاية مسجل.</div>`:''}</div>
 <div class="card"><h3>كل الوحدات</h3><div class="scrollx"><table class="t"><tr><th>العقار</th><th>الوحدة</th><th>الحالة</th><th>المستأجر</th><th>الإيجار الشهري</th><th>منذ</th><th>نهاية العقد</th><th>المتأخرات</th></tr>${U.map(x=>`<tr ${x.r?`data-act="open" data-h="#/rent/${x.r.id}" style="cursor:pointer"`:''}><td>${esc(x.p.name)}</td><td><b>${esc(x.u.name)}</b></td><td>${x.r?rentSt(x.c):'<span class="badge gray">شاغرة</span>'}</td><td>${x.r?esc(x.r.tenantName):'—'}</td><td>${x.r?fmt(x.monthly):'—'}</td><td class="nw">${x.r?esc(x.r.startDate||''):x.since?esc(x.since):'—'}</td><td class="nw">${x.end?esc(x.end):'—'}</td><td style="color:${x.c&&x.c.arrears?'var(--bad)':''}">${x.c&&x.c.arrears?fmt(x.c.arrears):'—'}</td></tr>`).join('')}</table></div>
 <div class="btns"><button class="btn" data-act="occXlsx">${I('file-spreadsheet')} Excel</button></div></div>`,after:()=>{const el=$('#chOcc');if(el)barChart(el,window._occTrend.map(t=>({...t})),0)}}}
"""
rep("\n/* ================= العقارات ووحداتها ================= */", MOD + "\n/* ================= العقارات ووحداتها ================= */")

# ---------- معالجات ----------
rep(" propNew:()=>propModal(),", r""" mpNew:el=>mpModal(byId('wealth',el.dataset.p)),mpEdit:el=>{const p=byId('wealth',el.dataset.p);mpModal(p,(p.maint||[]).find(m=>m.id===el.dataset.id))},
 mpTpl:el=>{$('#mp_name').value=el.dataset.n;$('#mp_every').value=el.dataset.e;$$('.chips [data-act=mpTpl]').forEach(c=>c.classList.toggle('on',c===el))},
 mpSave:async el=>{const name=$('#mp_name').value.trim(),next=$('#mp_next').value;if(!name||!next)return toast('أدخل اسم الصيانة والموعد القادم');const p=clone(byId('wealth',el.dataset.p));p.maint=p.maint||[];
  let m=el.dataset.id?p.maint.find(x=>x.id===el.dataset.id):null;if(!m){m={id:uid('mp')};p.maint.push(m)}Object.assign(m,{name,unitId:$('#mp_unit').value||'',everyMonths:num($('#mp_every').value)||6,nextDate:next,estCost:$('#mp_cost').value.trim()===''?'':r3(num($('#mp_cost').value)),vendor:$('#mp_vendor').value.trim()});
  await commit('wealth',p,'تم حفظ خطة الصيانة');closeModal();rerender()},
 mpDel:async el=>{if(!await ask('حذف خطة الصيانة؟ لا تتأثر الفواتير المسجلة.',{ok:'حذف',danger:true}))return;const p=clone(byId('wealth',el.dataset.p));p.maint=(p.maint||[]).filter(m=>m.id!==el.dataset.id);await commit('wealth',p,'تم الحذف');closeModal();rerender()},
 propProjNew:el=>{window._projPropPreset=el.dataset.p;projectModal(null)},
 propProjLink:el=>{const p=byId('wealth',el.dataset.p);openModal(`<h3>ربط مشروع بـ ${esc(p.name)}</h3><label class="f"><span>المشروع</span><select id="ppl_sel">${opts(Object.fromEntries(live('projects').filter(x=>!x.propertyId).map(x=>[x.id,x.name])),'')}</select></label><div class="small muted">تُحتسب مصروفات المشروع تطويراً على هذا العقار.</div><div class="btns"><button class="btn pri" data-act="propProjLinkSave" data-p="${p.id}">ربط</button><button class="btn" data-act="close">إلغاء</button></div>`)},
 propProjLinkSave:async el=>{const id=$('#ppl_sel').value;if(!id)return;await commit('projects',{...byId('projects',id),propertyId:el.dataset.p},'تم ربط المشروع');closeModal();rerender()},
 occXlsx:async()=>{const {U}=occData();deliver(await buildXlsx([{name:'الإشغال',rows:[['العقار','الوحدة','النوع','الحالة','المستأجر','الإيجار الشهري','بداية العقد','نهاية العقد','شاغرة منذ','أيام الشغور','الإيجار المعتاد','المتأخرات'],
  ...U.map(x=>[x.p.name,x.u.name,(UNIT_T[x.u.utype]||UNIT_T.other)[0],x.r?RENT_ST[x.c.status][0]:'شاغرة',x.r?x.r.tenantName:'',x.monthly||'',x.r?x.r.startDate||'':'',x.end||'',x.r?'':x.since||'',x.r?'':x.days,num(x.u.rent)||'',x.c?x.c.arrears:''])]}]),`occupancy_${stamp()}.xlsx`)},
 propNew:()=>propModal(),""")
# زر تقرير الإشغال في صفحة العقارات
rep("""<div class="btns" style="margin:0 0 12px"><button class="btn pri" data-act="propNew">${I('plus')} عقار جديد</button></div>""",
    """<div class="btns" style="margin:0 0 12px"><button class="btn pri" data-act="propNew">${I('plus')} عقار جديد</button>${PR.length?`<button class="btn" data-act="open" data-h="#/occupancy">${I('door-open')} تقرير الإشغال</button>`:''}</div>""")

# ---------- تنبيهات، إشعارات، وتوقّع السيولة ----------
rep(" /* 5) عقود المقاولين */", """ /* الصيانة الدورية والشغور الطويل */
 for(const p of propsReg()){for(const m of p.maint||[]){const d=planDue(m);if(d!=null&&d<=7){const u=m.unitId&&((p.units||[]).find(x=>x.id===m.unitId)||{}).name;push({k:'mp_'+m.id+'_'+m.nextDate,d:-12,ic:'wrench',cls:d<0?'r':'o',h:'#/property/'+p.id,t:`صيانة دورية: ${esc(m.name)}`,s:`${esc(p.name)}${u?' · '+esc(u):''}${num(m.estCost)?' · تقدير '+M(num(m.estCost)):''}`,chip:d<0?`متأخرة ${-d} يوم`:d===0?'اليوم':`بعد ${d} يوم`})}}
  const lv=(p.units||[]).filter(u=>!unitRental(p,u)).map(u=>({u,d:(()=>{const v=unitVacSince(p,u);const s0=v.since||(p.createdAt||'').slice(0,10);return s0?-dayDiff(s0):0})()})).filter(x=>x.d>30);
  if(lv.length)push({k:'vac_'+p.id+'_'+lv.length+'_'+today().slice(0,7),d:5,ic:'door-open',cls:'o',h:'#/occupancy',t:`${lv.length} وحدة شاغرة منذ أكثر من شهر في ${esc(p.name)}`,s:lv.slice(0,3).map(x=>esc(x.u.name)).join('، ')+(num(lv[0].u.rent)?` · فاقد شهري ${M(r3(lv.reduce((t,x)=>t+num(x.u.rent),0)))}`:''),chip:'شغور'})}
 /* 5) عقود المقاولين */""")
rep(" for(const k of live('contracts')){const c=kCalc(k);if(c.releaseDate&&!k.retentionReleased)add(",
    " for(const p of propsReg())for(const m of p.maint||[])if(m.nextDate)add('mp'+m.id+m.nextDate,at(m.nextDate,-1),'صيانة دورية غداً',`${m.name} · ${p.name}${num(m.estCost)?' · '+mt(num(m.estCost)):''}`,'#/property/'+p.id);\n for(const k of live('contracts')){const c=kCalc(k);if(c.releaseDate&&!k.retentionReleased)add(")
rep(" const heldK={};", " for(const p of propsReg())for(const m of p.maint||[]){if(!num(m.estCost)||!m.nextDate)continue;let d=m.nextDate;for(let g=0;g<60&&d.slice(0,7)<=ms[11];g++){add(d<td?0:d,'outC',num(m.estCost));d=addMonths(d,num(m.everyMonths)||12)}}\n const heldK={};")

CSS = r"""
/* ===== الصيانة والإشغال ===== */
.occbar{display:inline-block;width:60px;height:7px;border-radius:4px;background:var(--line);vertical-align:middle;margin-inline-end:6px;overflow:hidden}.occbar i{display:block;height:100%;background:var(--ok)}
"""
i = s.index('</style>'); s = s[:i] + CSS + s[i:]
open(P, 'w', encoding='utf8').write(s)
print('ok assets')

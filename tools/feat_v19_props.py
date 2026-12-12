#!/usr/bin/env python3
# 1.9: سجل العقارات ووحداتها (أصول)، واختيار العقار والوحدة مباشرة عند إضافة عقد إيجار، والوحدات الشاغرة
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
rep("['rents','rents,rent','key-round','الإيجارات'],", "['properties','properties,property','building-2','العقارات والوحدات'],['rents','rents,rent','key-round','الإيجارات'],")
rep("rents:'inc',rent:'inc',", "properties:'inc',property:'inc',rents:'inc',rent:'inc',")
rep("case 'rents':v=vRents(q);break;", "case 'rents':v=vRents(q);break;case 'properties':v=vProperties();break;case 'property':v=vProperty(parts[1]);break;")
rep("tiles=[hubTile('#/rents','key-round','الإيجارات',",
    "tiles=[hubTile('#/properties','building-2','العقارات والوحدات',propsReg().length||'—',propsReg().length?(()=>{const t=propsReg().reduce((a,p)=>a+(p.units||[]).length,0),o=propsReg().reduce((a,p)=>a+(p.units||[]).filter(u=>unitRental(p,u)).length,0);return `${t} وحدة · ${o} مؤجرة · ${t-o} شاغرة`})():'سجّل البنايات ووحداتها'),hubTile('#/rents','key-round','الإيجارات',")
rep("const propNames=()=>[...new Set(live('rentals').map(r=>r.propertyName).filter(Boolean))].sort((a,b)=>a.localeCompare(b,'ar'));",
    "const propNames=()=>[...new Set([...propsReg().map(p=>p.name),...live('rentals').map(r=>r.propertyName)].filter(Boolean))].sort((a,b)=>a.localeCompare(b,'ar'));")

# ---------- نموذج عقد الإيجار: اختيار العقار والوحدة ----------
rep("function rentModal(r){r=r||{};const props=[...new Set(live('rentals').map(x=>x.propertyName).filter(Boolean))];",
    "function rentModal(r){r=r||{};const props=[...new Set(live('rentals').map(x=>x.propertyName).filter(Boolean))];const PR=propsReg();const selP=r.propertyId&&byId('wealth',r.propertyId)?r.propertyId:(PR.find(p=>norm(p.name)===norm(r.propertyName||''))||{}).id||(r.propertyName?'__other':(PR[0]?PR[0].id:''));")
rep("""<div class="fg"><label class="f"><span>العقار / المبنى *</span><input id="rn_prop" list="dl_props" value="${esc(r.propertyName)}" placeholder="مثال: بناية الخوض"><datalist id="dl_props">${props.map(p=>`<option value="${esc(p)}">`).join('')}</datalist></label>""",
    """<div class="fg">${PR.length?`<label class="f"><span>العقار *</span><select id="rn_psel">${PR.map(p=>`<option value="${p.id}" ${p.id===selP?'selected':''}>${esc(p.name)}</option>`).join('')}<option value="__other" ${selP==='__other'?'selected':''}>عقار غير مسجّل…</option></select></label>`:''}
 <label class="f" id="rn_propF" ${PR.length&&selP!=='__other'?'hidden':''}><span>${PR.length?'اسم العقار':'العقار / المبنى *'}</span><input id="rn_prop" list="dl_props" value="${esc(r.propertyName)}" placeholder="مثال: بناية كرشا"><datalist id="dl_props">${props.map(p=>`<option value="${esc(p)}">`).join('')}</datalist></label>""")
rep("""<label class="f"><span>الوحدة</span><input id="rn_unit" value="${esc(r.unitName)}" placeholder="مثال: شقة 3"></label>""",
    """${PR.length?`<label class="f" id="rn_uselF" ${selP==='__other'?'hidden':''}><span>الوحدة *</span><select id="rn_usel">${unitOpts(selP,r.unitId,r.unitName,r.id)}</select></label>`:''}
 <label class="f" id="rn_unitF" ${PR.length&&selP!=='__other'&&!(r.unitName&&!r.unitId&&!unitByName(selP,r.unitName))?'hidden':''}><span>الوحدة</span><input id="rn_unit" value="${esc(r.unitName)}" placeholder="مثال: محل 1"></label>""")
rep("""${r.id?'':'<div class="small muted">إن كان العقد قديماً وسُدّدت فتراته السابقة، سجّل دفعة بمجموعها بعد الحفظ، أو اجعل «أول استحقاق» الشهر الحالي.</div>'}""",
    """${r.id?'':'<div class="small muted">إن كان العقد قديماً وسُدّدت فتراته السابقة، سجّل دفعة بمجموعها بعد الحفظ، أو اجعل «أول استحقاق» الشهر الحالي.</div>'}${PR.length?'':'<div class="hint info small">سجّل عقاراتك ووحداتها من <a href="#/properties" data-act="close">العقارات والوحدات</a>، لتختار البناية والمحل أو الشقة من قائمة جاهزة.</div>'}""")
rep("saveRent:async el=>{const prop=$('#rn_prop').value.trim(),", "saveRent:async el=>{const _pu=rentPU();const prop=_pu.prop,")
rep("propertyName:prop,unitName:$('#rn_unit').value.trim(),", "propertyName:prop,unitName:_pu.unit,propertyId:_pu.pid,unitId:_pu.unitId,")
rep("  if(end&&end<start)return toast('نهاية العقد قبل بدايته');",
    """  if(end&&end<start)return toast('نهاية العقد قبل بدايته');
  if(_pu.pid&&_pu.unitId){const p=byId('wealth',_pu.pid),u=(p.units||[]).find(x=>x.id===_pu.unitId);const cur_=unitRental(p,u);if(cur_&&cur_.id!==el.dataset.id&&!await ask(`${esc(u.name)} في ${esc(p.name)} مؤجرة حالياً لـ <b>${esc(cur_.tenantName)}</b>. هل تريد تسجيل عقد آخر لها؟<br><span class="small muted">إن انتقل المستأجر السابق فأنهِ عقده أولاً.</span>`,{ok:'متابعة'}))return}""")

MOD = r"""
/* ================= العقارات ووحداتها ================= */
const UNIT_T={shop:['محل','store'],apartment:['شقة','door-open'],office:['مكتب','briefcase'],villa:['فيلا','house'],warehouse:['مخزن','warehouse'],land:['أرض','map'],other:['وحدة','key-round']};
const propsReg=()=>live('wealth').filter(w=>w.kind==='asset'&&w.type==='property').sort((a,b)=>(a.name||'').localeCompare(b.name||'','ar'));
const guessUT=n=>/محل|معرض|دكان/.test(n)?'shop':/شق/.test(n)?'apartment':/مكتب/.test(n)?'office':/فيل/.test(n)?'villa':/مخزن|مستودع/.test(n)?'warehouse':/ارض|أرض/.test(n)?'land':'other';
function unitByName(pid,name){const p=byId('wealth',pid);return p&&name?(p.units||[]).find(u=>norm(u.name)===norm(name)):null}
function unitRental(p,u){if(!p||!u)return null;return live('rentals').find(r=>!r.endedAt&&((r.propertyId===p.id&&r.unitId===u.id)||(!r.unitId&&norm(r.propertyName||'')===norm(p.name)&&norm(r.unitName||'')===norm(u.name))))}
function unitOpts(pid,selId,selName,curRentalId){const p=byId('wealth',pid);if(!p)return '<option value="__other">أخرى…</option>';const us=p.units||[];const sel=selId||(unitByName(pid,selName)||{}).id||'';
 let firstFree=null;const o=us.map(u=>{const rr=unitRental(p,u);const busy=rr&&rr.id!==curRentalId;if(!busy&&!firstFree)firstFree=u.id;return{u,busy,rr}});const pick=sel||(curRentalId?'':firstFree)||'';
 return o.map(({u,busy,rr})=>`<option value="${u.id}" ${u.id===pick?'selected':''}>${esc(u.name)} (${busy?'مؤجرة: '+esc(rr.tenantName):'شاغرة'})</option>`).join('')+`<option value="__other" ${!pick&&selName?'selected':''}>وحدة أخرى…</option>`}
function rentPU(){const ps=$('#rn_psel');if(ps&&ps.value&&ps.value!=='__other'){const p=byId('wealth',ps.value);const us=$('#rn_usel');let u=null;if(us&&us.value&&us.value!=='__other')u=(p.units||[]).find(x=>x.id===us.value)||null;
  return{pid:p.id,prop:p.name,unitId:u?u.id:null,unit:u?u.name:$('#rn_unit').value.trim()}}
 return{pid:null,unitId:null,prop:$('#rn_prop').value.trim(),unit:$('#rn_unit').value.trim()}}
function rentFormSync(fill){const ps=$('#rn_psel');if(!ps)return;const other=ps.value==='__other';$('#rn_propF').hidden=!other;$('#rn_uselF').hidden=other;
 const us=$('#rn_usel');if(fill&&!other)us.innerHTML=unitOpts(ps.value,'','',null);$('#rn_unitF').hidden=!other&&us.value!=='__other';
 if(!other&&us.value!=='__other'){const u=(byId('wealth',ps.value).units||[]).find(x=>x.id===us.value);const a=$('#rn_amt');if(u&&num(u.rent)&&a&&(!a.value||a.dataset.auto)){a.value=num(u.rent);a.dataset.auto='1'}}}
function propStats(p){const us=p.units||[];const occ=us.map(u=>({u,r:unitRental(p,u)}));const rented=occ.filter(x=>x.r);const monthly=r3(rented.reduce((t,x)=>t+rentCalc(x.r).amt/freqOf(x.r)[1],0));
 const Y=today().slice(0,4);const col=r3(live('rentals').filter(r=>r.propertyId===p.id||(!r.propertyId&&norm(r.propertyName||'')===norm(p.name))).flatMap(r=>r.payments||[]).filter(x=>(x.date||'').startsWith(Y)).reduce((t,x)=>t+num(x.amount),0));
 const arrears=r3(rented.reduce((t,x)=>t+rentCalc(x.r).arrears,0));return{us,occ,rented:rented.length,vacant:us.length-rented.length,monthly,col,arrears,potential:r3(us.reduce((t,u)=>t+num(u.rent),0))}}
function unitChip(p,u,rr){const c=rr?rentCalc(rr):null;const st=!rr?'vac':c.status==='late'?'late':c.status==='due'?'due':'ok';
 return `<button class="uchip ${st}" ${rr?`data-act="open" data-h="#/rent/${rr.id}"`:`data-act="unitRent" data-p="${p.id}" data-u="${u.id}"`} title="${esc(u.name)}: ${rr?esc(rr.tenantName):'شاغرة'}">${I((UNIT_T[u.utype]||UNIT_T.other)[1])}<span><b>${esc(u.name)}</b><small>${rr?esc(rr.tenantName):'شاغرة · تأجير'}</small></span></button>`}
function unlinkedRentalProps(){const reg=propsReg();return [...new Set(live('rentals').filter(r=>!r.propertyId&&r.propertyName&&!reg.some(p=>norm(p.name)===norm(r.propertyName))).map(r=>r.propertyName))]}
function vProperties(){const PR=propsReg();const un=unlinkedRentalProps();const S_=PR.map(propStats);const tu=S_.reduce((t,x)=>t+x.us.length,0),tr=S_.reduce((t,x)=>t+x.rented,0);
 return{title:'العقارات والوحدات',tab:'inc',html:`${un.length?`<div class="hint info small">${I('building-2')} لديك عقود إيجار لعقارات غير مسجلة: ${un.map(esc).join('، ')}. <a href="javascript:void 0" data-act="propsImport">أنشئها مع وحداتها من العقود الحالية</a></div>`:''}
 ${PR.length?`<div class="grid"><div class="stat"><div class="l">العقارات</div><div class="v">${PR.length}</div></div><div class="stat"><div class="l">الوحدات</div><div class="v">${tu}</div><div class="small muted">${tr} مؤجرة · ${tu-tr} شاغرة</div></div>
 <div class="stat"><div class="l">نسبة الإشغال</div><div class="v" style="color:${tu&&tr/tu<0.7?'var(--warn)':'var(--ok)'}">${tu?Math.round(tr/tu*100):0}%</div></div><div class="stat"><div class="l">الإيجار الشهري الحالي</div><div class="v">${M(r3(S_.reduce((t,x)=>t+x.monthly,0)))}</div></div></div>`:''}
 <div class="btns" style="margin:0 0 12px"><button class="btn pri" data-act="propNew">${I('plus')} عقار جديد</button></div>
 ${PR.length?PR.map((p,i)=>{const st=S_[i];return `<div class="card"><div class="hdr"><h3><a href="#/property/${p.id}">${esc(p.name)}</a></h3><span class="small muted">${st.us.length} وحدة · ${st.rented} مؤجرة${st.vacant?` · <b>${st.vacant} شاغرة</b>`:''}${st.monthly?` · ${M(st.monthly)} شهرياً`:''}</span></div>
  ${p.location?`<div class="small muted" style="margin:-6px 0 8px">${I('map')} ${esc(p.location)}</div>`:''}
  ${st.us.length?`<div class="ugrid">${st.occ.map(x=>unitChip(p,x.u,x.r)).join('')}</div>`:`<div class="small muted">لا وحدات. <a href="javascript:void 0" data-act="propEdit" data-id="${p.id}">أضف المحلات والشقق</a></div>`}</div>`}).join('')
 :`<div class="card empty"><div class="emptyic">${I('building-2')}</div><h3>سجّل البناية مرة واحدة</h3><p class="small">أضف البناية ووحداتها (المحلات والشقق والمكاتب) والإيجار المعتاد لكل وحدة. عند تسجيل عقد إيجار تختار البناية والوحدة من القائمة، وترى الوحدات الشاغرة مباشرة.</p><button class="btn pri" data-act="propNew">${I('plus')} عقار جديد</button></div>`}`}}
function vProperty(id){const p=byId('wealth',id);if(!p)return null;const st=propStats(p);
 return{title:p.name,back:true,tab:'inc',html:`<div class="card"><div class="hdr"><h2>${esc(p.name)}</h2></div>${p.location?`<div class="small muted">${I('map')} ${esc(p.location)}</div>`:''}
 <div class="grid" style="margin-top:10px"><div class="stat"><div class="l">الوحدات</div><div class="v">${st.us.length}</div><div class="small muted">${st.rented} مؤجرة · ${st.vacant} شاغرة</div></div>
 <div class="stat"><div class="l">الإيجار الشهري الحالي</div><div class="v">${M(st.monthly)}</div>${st.potential?`<div class="small muted">عند الإشغال الكامل ${M(st.potential)}</div>`:''}</div>
 <div class="stat"><div class="l">المحصّل هذا العام</div><div class="v" style="color:var(--ok)">${M(st.col)}</div></div><div class="stat"><div class="l">المتأخرات</div><div class="v" style="color:${st.arrears?'var(--bad)':'var(--ink)'}">${M(st.arrears)}</div></div>
 ${num(p.value)?`<div class="stat"><div class="l">قيمة العقار</div><div class="v">${M(num(p.value))}</div></div>`:''}</div>
 <div class="btns"><button class="btn pri" data-act="propEdit" data-id="${p.id}">${I('plus')} الوحدات والتعديل</button><button class="btn" data-act="open" data-h="#/props">${I('chart-column')} الربحية</button><button class="btn danger" data-act="propDel" data-id="${p.id}" title="حذف">${I('trash-2')}</button></div></div>
 <div class="card"><h3>الوحدات</h3>${st.us.length?`<div class="scrollx"><table class="t"><tr><th>الوحدة</th><th>النوع</th><th>المستأجر</th><th>الإيجار</th><th>الحالة</th><th></th></tr>${st.occ.map(({u,r})=>{const c=r?rentCalc(r):null;
  return `<tr><td><b>${esc(u.name)}</b>${u.area?` <span class="small muted">${esc(u.area)} م²</span>`:''}</td><td>${(UNIT_T[u.utype]||UNIT_T.other)[0]}</td><td>${r?`<a href="#/rent/${r.id}">${esc(r.tenantName)}</a>`:'<span class="muted">—</span>'}</td><td>${r?M(c.amt)+' <span class="small muted">'+freqOf(r)[0]+'</span>':num(u.rent)?'<span class="muted">'+M(num(u.rent))+' معتاد</span>':'—'}</td>
  <td>${r?rentSt(c):'<span class="badge gray">شاغرة</span>'}</td><td>${r?'':`<button class="btn sm pri" data-act="unitRent" data-p="${p.id}" data-u="${u.id}">تأجير</button>`}</td></tr>`}).join('')}</table></div>`:'<div class="small muted">لا وحدات بعد.</div>'}</div>
 ${live('rentals').some(r=>r.endedAt&&(r.propertyId===p.id))?`<div class="card"><h3>عقود منتهية</h3>${live('rentals').filter(r=>r.endedAt&&r.propertyId===p.id).map(r=>`<div class="li" data-act="open" data-h="#/rent/${r.id}"><div class="grow"><div class="t">${esc(r.unitName||'')} · ${esc(r.tenantName)}</div><div class="small muted">انتهى ${esc(r.endedAt)}</div></div></div>`).join('')}</div>`:''}`}}
function propModal(p){p=p||{kind:'asset',type:'property',valuedAt:today(),units:[]};window._units=clone(p.units||[]);
 openModal(`<h3>${p.id?'تعديل العقار':'عقار جديد'}</h3>
 <div class="fg"><label class="f"><span>اسم العقار *</span><input id="pp_name" value="${esc(p.name)}" placeholder="مثال: بناية كرشا"></label><label class="f"><span>الموقع</span><input id="pp_loc" value="${esc(p.location)}" placeholder="مثال: الخوض، مسقط"></label>
 <label class="f"><span>القيمة التقديرية (${esc(cur())})</span><input id="pp_val" inputmode="decimal" value="${esc(p.value??'')}" placeholder="اختياري، لحساب العائد وصافي الثروة"></label></div>
 <div class="hdr" style="margin-top:8px"><h3 style="margin:0">الوحدات</h3></div>
 <div class="ugen"><span class="small">أضف</span><input id="ug_n" inputmode="numeric" value="2" aria-label="العدد" style="width:64px"><select id="ug_t" style="width:auto">${Object.entries(UNIT_T).map(([k,v])=>`<option value="${k}">${v[0]}</option>`).join('')}</select><span class="small">بإيجار</span><input id="ug_r" inputmode="decimal" placeholder="اختياري" aria-label="الإيجار المعتاد" style="width:100px"><button class="btn sm" data-act="ugAdd">${I('plus')} إضافة</button></div>
 <div id="ubox">${unitRows(p)}</div>
 <div class="btns"><button class="btn pri" data-act="propSave" data-id="${esc(p.id||'')}">حفظ</button><button class="btn" data-act="close">إلغاء</button></div>`);window._propEditing=p.id||null;setTimeout(()=>{const x=$('#pp_name');if(x&&!p.id&&document.activeElement===document.body)x.focus()},50)}
function unitRows(p){const P_=p&&p.id?p:null;return window._units.length?`<div class="urow uhead small muted"><span>الاسم</span><span>النوع</span><span>الإيجار المعتاد</span><span></span></div>`+window._units.map((u,i)=>{const busy=P_&&unitRental(P_,u);
 return `<div class="urow"><input data-un="${i}" value="${esc(u.name)}" aria-label="اسم الوحدة"><select data-ut="${i}" aria-label="النوع">${Object.entries(UNIT_T).map(([k,v])=>`<option value="${k}" ${u.utype===k?'selected':''}>${v[0]}</option>`).join('')}</select><input data-ur="${i}" inputmode="decimal" value="${esc(u.rent??'')}" aria-label="الإيجار المعتاد"><button class="btn sm danger" data-act="urm" data-i="${i}" ${busy?`disabled title="مؤجرة لـ ${esc(busy.tenantName)}"`:'title="حذف"'}>${I('x')}</button></div>`}).join(''):'<div class="small muted">اكتب العدد والنوع ثم «إضافة»، مثل: 4 محلات و6 شقق. تُرقَّم تلقائياً ويمكن تعديل الأسماء.</div>'}
"""
rep("\n/* ================= صفحات المحاور ================= */", MOD + "\n/* ================= صفحات المحاور ================= */")

# ---------- معالجات ----------
rep(" newRent:()=>rentModal(),", r""" propNew:()=>propModal(),propEdit:el=>propModal(byId('wealth',el.dataset.id)),
 unitRent:el=>{const p=byId('wealth',el.dataset.p),u=(p.units||[]).find(x=>x.id===el.dataset.u);rentModal({propertyId:p.id,propertyName:p.name,unitId:u.id,unitName:u.name,rentAmount:num(u.rent)||''})},
 ugAdd:()=>{const n=Math.max(1,Math.min(200,Math.round(num($('#ug_n').value)))),t=$('#ug_t').value,r=$('#ug_r').value.trim();const nm=UNIT_T[t][0];
  const used=new Set(window._units.map(u=>norm(u.name)));let k=1;for(let i=0;i<n;i++){while(used.has(norm(nm+' '+k)))k++;used.add(norm(nm+' '+k));window._units.push({id:uid('unit'),name:nm+' '+k,utype:t,rent:r===''?'':r3(num(r))});k++}
  $('#ubox').innerHTML=unitRows(window._propEditing?byId('wealth',window._propEditing):null)},
 urm:el=>{window._units.splice(+el.dataset.i,1);$('#ubox').innerHTML=unitRows(window._propEditing?byId('wealth',window._propEditing):null)},
 propSave:async el=>{const name=$('#pp_name').value.trim();if(!name)return toast('أدخل اسم العقار');const units=window._units.filter(u=>String(u.name).trim()).map(u=>({id:u.id||uid('unit'),name:String(u.name).trim(),utype:u.utype||guessUT(u.name),rent:u.rent===''||u.rent==null?'':r3(num(u.rent)),area:u.area||''}));
  const dn=units.map(u=>norm(u.name)).find((x,i,a)=>a.indexOf(x)!==i);if(dn)return toast('يوجد اسمان متطابقان للوحدات');
  if(propsReg().some(x=>x.id!==el.dataset.id&&norm(x.name)===norm(name)))return toast('يوجد عقار بهذا الاسم');
  const old=el.dataset.id?byId('wealth',el.dataset.id):null;const p={...(old||{id:uid('wl'),kind:'asset',type:'property',valuedAt:today()}),name,propertyName:name,location:$('#pp_loc').value.trim(),value:r3(num($('#pp_val').value)),units};
  if(old&&num(old.value)!==p.value)p.valuedAt=today();
  await commit('wealth',p,'تم حفظ العقار');
  /* تحديث أسماء العقار والوحدات في العقود المرتبطة */
  for(const r of live('rentals')){const linked=r.propertyId===p.id||(old&&!r.propertyId&&norm(r.propertyName||'')===norm(old.name));if(!linked)continue;const u=units.find(x=>x.id===r.unitId)||units.find(x=>norm(x.name)===norm(r.unitName||''));
   const nr={...r,propertyId:p.id,propertyName:name,unitId:u?u.id:r.unitId||null,unitName:u?u.name:r.unitName};if(nr.propertyName!==r.propertyName||nr.unitName!==r.unitName||nr.propertyId!==r.propertyId||nr.unitId!==r.unitId)await save('rentals',nr)}
  closeModal();go('#/property/'+p.id)},
 propDel:async el=>{const p=byId('wealth',el.dataset.id);const n=live('rentals').filter(r=>r.propertyId===p.id&&!r.endedAt).length;if(n)return toast(`لا يمكن حذف عقار عليه ${n} عقد ساري. أنهِ العقود أولاً.`);
  if(!await ask(`حذف «${esc(p.name)}» ووحداته من السجل؟ تبقى عقود الإيجار المنتهية في الأرشيف.`,{ok:'حذف',danger:true}))return;await softDelete('wealth',p.id,'تم حذف العقار');go('#/properties')},
 propsImport:async()=>{const names=unlinkedRentalProps();let np=0,nu=0;for(const n of names){const rs=live('rentals').filter(r=>!r.propertyId&&norm(r.propertyName||'')===norm(n));
   let p=live('wealth').find(w=>w.kind==='asset'&&w.type==='property'&&(norm(w.propertyName||'')===norm(n)||norm(w.name)===norm(n)));p=p?clone(p):{id:uid('wl'),kind:'asset',type:'property',name:n,propertyName:n,value:0,valuedAt:today(),units:[]};p.units=p.units||[];if(!p.propertyName)p.propertyName=n;
   for(const r of rs){const un=(r.unitName||'').trim()||'وحدة '+(p.units.length+1);let u=p.units.find(x=>norm(x.name)===norm(un));if(!u){u={id:uid('unit'),name:un,utype:guessUT(un),rent:r3(num(r.rentAmount)/freqOf(r)[1])||'',area:''};p.units.push(u);nu++}}
   await save('wealth',p);np++;for(const r of rs){const u=p.units.find(x=>norm(x.name)===norm((r.unitName||'').trim()))||null;await save('rentals',{...r,propertyId:p.id,propertyName:p.name,unitId:u?u.id:null})}}
  toast(`أُنشئ ${np} عقار و${nu} وحدة`);rerender()},
 newRent:()=>rentModal(),""")
rep(" if(t.id==='k_p'){", """ if(t.id==='rn_psel'){rentFormSync(true);return}
 if(t.id==='rn_usel'){const a=$('#rn_amt');if(a&&a.dataset.auto)a.value='';rentFormSync(false);return}
 if(t.dataset.ut!=null&&window._units){window._units[+t.dataset.ut].utype=t.value;return}
 if(t.id==='k_p'){""")
rep("else if(t.dataset.msn!=null&&window._ms){", "else if(t.id==='rn_amt'){delete t.dataset.auto}else if(t.dataset.un!=null&&window._units){window._units[+t.dataset.un].name=t.value}else if(t.dataset.ur!=null&&window._units){window._units[+t.dataset.ur].rent=t.value}else if(t.dataset.msn!=null&&window._ms){")

rep("setTimeout(()=>{const x=$('#rn_prop');if(x&&document.activeElement===document.body)x.focus()},50)}", "setTimeout(()=>{if(!r.id)rentFormSync(false);const x=$('#rn_psel')&&$('#rn_psel').value!=='__other'?$('#rn_ten'):$('#rn_prop');if(x&&document.activeElement===document.body)x.focus()},50)}")
# ---------- قائمة الإيجارات: الوحدات الشاغرة تحت كل عقار ----------
rep("""<h3>${esc(g)}</h3><span class="small muted">${xs.length} وحدة · ${M(r3(xs.filter(x=>!x.r.endedAt).reduce((t,x)=>t+x.c.amt/freqOf(x.r)[1],0)))} شهرياً</span></div>""",
    """<h3>${esc(g)}</h3><span class="small muted">${xs.length} وحدة · ${M(r3(xs.filter(x=>!x.r.endedAt).reduce((t,x)=>t+x.c.amt/freqOf(x.r)[1],0)))} شهرياً</span></div>${(()=>{const p=propsReg().find(z=>norm(z.name)===norm(g));if(!p||!['all','ok'].includes(RNF))return '';const v=(p.units||[]).filter(u=>!unitRental(p,u));return v.length?`<div class="vacline small">${I('door-open')} شاغرة: ${v.map(u=>`<a href="javascript:void 0" data-act="unitRent" data-p="${p.id}" data-u="${u.id}">${esc(u.name)}</a>`).join('، ')}</div>`:''})()}""")
rep("const groups={};for(const x of list){const g=x.r.propertyName||'بدون عقار';(groups[g]=groups[g]||[]).push(x)}",
    "const groups={};for(const x of list){const g=x.r.propertyName||'بدون عقار';(groups[g]=groups[g]||[]).push(x)}if(RNF==='all')for(const p of propsReg())if(!Object.keys(groups).some(g=>norm(g)===norm(p.name))&&(p.units||[]).length)groups[p.name]=[];")
# الربحية: عدد الوحدات يشمل الشاغرة المسجلة
rep("const units=new Set(rs.map(r=>r.unitName||r.id)).size;", "const reg=propsReg().find(p=>norm(p.name)===norm(n));const units=Math.max(new Set(rs.map(r=>r.unitName||r.id)).size,(reg&&reg.units||[]).length);")
# الثروة: العقار المسجل يفتح صفحته
rep(""":`<div class="li" data-act="wEdit" data-id="${x.id}"><div class="thumb">${I(x.ic)}</div>""",
    """:`<div class="li" ${x.type==='property'&&x.units?`data-act="open" data-h="#/property/${x.id}"`:`data-act="wEdit" data-id="${x.id}"`}><div class="thumb">${I(x.ic)}</div>""")

CSS = r"""
/* ===== العقارات والوحدات ===== */
.ugrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(148px,1fr));gap:8px}
.uchip{display:flex;align-items:center;gap:8px;padding:9px 10px;border-radius:9px;border:1px solid var(--line2);background:var(--card);color:var(--ink);text-align:start;cursor:pointer;font:inherit;min-width:0}
.uchip .i{width:20px;height:20px;flex:none}.uchip span{display:flex;flex-direction:column;min-width:0}.uchip b{font-size:13.5px}.uchip small{font-size:12px;color:var(--muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.uchip.ok{border-color:#a6dcc3;background:#f1faf5}.uchip.ok .i{color:var(--ok)}.uchip.due{border-color:#fedf89;background:#fffaeb}.uchip.due .i{color:var(--warn)}.uchip.late{border-color:#fecdca;background:#fef3f2}.uchip.late .i{color:var(--bad)}
.uchip.vac{border-style:dashed;color:var(--muted)}.uchip.vac:hover{border-color:var(--pri);color:var(--pri)}.uchip.vac small{color:var(--pri)}
html.dark .uchip.ok{background:#0f2e22;border-color:#1d5a40}html.dark .uchip.due{background:#33240f;border-color:#5a4318}html.dark .uchip.late{background:#3a1712;border-color:#5f2a20}
.ugen{display:flex;align-items:center;gap:6px;flex-wrap:wrap;margin:6px 0 10px;padding:8px;border-radius:8px;background:var(--bg)}
.urow{display:grid;grid-template-columns:1.4fr 1fr 1fr auto;gap:6px;align-items:center;margin-bottom:6px}.urow input,.urow select{min-width:0}.uhead{margin-bottom:2px}
.vacline{margin:-4px 0 8px;color:var(--muted)}.vacline .i{width:15px;height:15px;vertical-align:-3px}
"""
i = s.index('</style>'); s = s[:i] + CSS + s[i:]
open(P, 'w', encoding='utf8').write(s)
print('ok props')

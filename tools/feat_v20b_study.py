#!/usr/bin/env python3
# 2.1: الرسوم الدراسية (شخصي / الأولاد / الزوجة · مدرسة / كلية / جامعة · المستوى · الأقساط والدفعات) مع إمكانية الإخفاء
import sys
P = 'web/src.html'
s = open(P, encoding='utf8').read()

def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        sys.exit(f'expected {count} got {n}: {old[:110]!r}')
    s = s.replace(old, new)

# ---------- التخزين والمزامنة ----------
rep("'contracts','wealth','accounts','txns','users'];", "'contracts','wealth','accounts','txns','tuition','users'];")
rep("accounts:[],txns:[],users:[]", "accounts:[],txns:[],tuition:[],users:[]")
rep("indexedDB.open('fawateer_db',7)", "indexedDB.open('fawateer_db',8)")
rep("cheques:['history'],invoices:['attachments']};", "cheques:['history'],invoices:['attachments'],tuition:['payments','installments']};")
rep("'seqResetV18',", "'seqResetV18','seqResetV20',")
rep("S.settings.seqResetV18=1;S.settings.cloudSeq=0;await saveSettings()}", "S.settings.seqResetV18=1;S.settings.cloudSeq=0;await saveSettings()}\n if(!S.settings.seqResetV20){S.settings.seqResetV20=1;S.settings.cloudSeq=0;await saveSettings()}")
rep("['rentals','recurring','cheques','receivables','contracts','invoices'].includes(coll))scheduleNotifs()", "['rentals','recurring','cheques','receivables','contracts','invoices','tuition'].includes(coll))scheduleNotifs()")
rep("coll:{projects:'المشاريع',", "coll:{tuition:'الرسوم الدراسية',projects:'المشاريع',")
rep("const TRASH_NAME=(c,r)=>", "const TRASH_NAME=(c,r)=>c==='tuition'?`رسوم دراسية: ${r.person||''} · ${r.institution||''}`:")
rep("accounts:{name:'الاسم',openingBalance:'الرصيد الافتتاحي',archived:'مؤرشف'}};",
    "accounts:{name:'الاسم',openingBalance:'الرصيد الافتتاحي',archived:'مؤرشف'},tuition:{total:'قيمة الدراسة',_paid:'إجمالي المدفوع',level:'المستوى',year:'العام الدراسي',institution:'المؤسسة'}};")

# ---------- التنقل ----------
rep("['contracts','contracts,contract','hammer','عقود المقاولين'],", "['contracts','contracts,contract','hammer','عقود المقاولين'],['study','study,studyone','graduation-cap','الرسوم الدراسية'],")
rep("contracts:'exp',contract:'exp',", "contracts:'exp',contract:'exp',study:'exp',studyone:'exp',")
rep("${NAV.map(x=>typeof x==='string'", "${NAV.filter(x=>!(Array.isArray(x)&&x[0]==='study'&&S.settings.hideStudy)).map(x=>typeof x==='string'")
rep("case 'debts':v=vDebts();break;", "case 'study':v=vStudy();break;case 'studyone':v=vStudyOne(parts[1]);break;case 'debts':v=vDebts();break;")
rep("hubTile('#/vendors','handshake','الجهات والعُهد',", "...(S.settings.hideStudy?[]:[studyTile()]),hubTile('#/vendors','handshake','الجهات والعُهد',")

# ---------- الإعدادات: إظهار/إخفاء ----------
rep(""" <label class="f"><span>نسبة ضريبة القيمة المضافة (%)</span><input id="st_vat" inputmode="decimal" value="${esc(s.vatRate)}"></label></div>""",
    """ <label class="f"><span>نسبة ضريبة القيمة المضافة (%)</span><input id="st_vat" inputmode="decimal" value="${esc(s.vatRate)}"></label></div>
 <label class="chk"><input type="checkbox" id="st_study" ${s.hideStudy?'':'checked'}> إظهار قسم الرسوم الدراسية</label>""")
rep("maskReceivables:$('#st_mask').checked});", "maskReceivables:$('#st_mask').checked,hideStudy:$('#st_study')?!$('#st_study').checked:!!S.settings.hideStudy});buildSideNav();")

# ---------- الحركات المالية، التوقع، التنبيهات، الإشعارات ----------
rep(" for(const pc of live('pettyCash'))for(const t of pc.topups||[])P(",
    " for(const t of live('tuition'))for(const p of t.payments||[])P({acc:p.accountId||'',date:p.date||'',amt:-num(p.amount),t:'رسوم دراسية: '+(t.person||''),s:t.institution||'',h:'#/studyone/'+t.id,key:'tu:'+t.id+':'+p.id,cat:'study',meth:p.paymentMethod,c:p.createdAt||t.createdAt||''});\n for(const pc of live('pettyCash'))for(const t of pc.topups||[])P(")
rep(" const heldK={};", " for(const t of live('tuition'))for(const x of stCalc(t).sched)if(x.left>0.0005)add(x.dueDate<td?0:x.dueDate,'outC',x.left);\n const heldK={};")
rep(" /* 5) عقود المقاولين */", """ /* الرسوم الدراسية */
 if(!S.settings.hideStudy)for(const t of live('tuition')){const c=stCalc(t);const n=c.next;if(!n)continue;const d=dayDiff(n.dueDate);const lim=Math.max(7,num(S.settings.dueDateReminderDaysBefore)||0);
  if(d<=lim)push({k:'tu_'+t.id+'_'+n.id+'_'+r3(c.paid),d:d<0?-8:3,ic:'graduation-cap',cls:d<0?'r':'o',h:'#/studyone/'+t.id,t:`قسط دراسي: ${esc(t.person||'')} · ${esc(t.institution||'')}`,s:`${M(c.overdue||n.left)}${c.lateN>1?` · ${c.lateN} أقساط متأخرة`:''}`,chip:d<0?`متأخر ${-d} يوم`:d===0?'اليوم':`بعد ${d} يوم`})}
 /* 5) عقود المقاولين */""")
rep(" for(const p of propsReg())for(const m of p.maint||[])if(m.nextDate)add(",
    " if(!S.settings.hideStudy)for(const t of live('tuition'))for(const x of stCalc(t).sched)if(x.left>0.0005&&x.dueDate)add('tu'+t.id+x.id,at(x.dueDate,-1),'قسط دراسي غداً',`${t.person||''} · ${t.institution||''} · ${mt(x.left)}`,'#/studyone/'+t.id);\n for(const p of propsReg())for(const m of p.maint||[])if(m.nextDate)add(")
rep("else if(t.id==='rp_file'&&t.files[0]){", "else if(t.id==='st_stage')stLvUpd();else if(t.id==='st_who'){if($('#st_who').value==='self'&&!$('#st_person').value.trim()&&USER)$('#st_person').value=USER.displayName||''}else if(t.id==='rp_file'&&t.files[0]){")

MOD = r"""
/* ================= الرسوم الدراسية ================= */
const ST_WHO={self:['شخصي','user'],child:['الأولاد','baby'],wife:['الزوجة','heart']};
const ST_STAGE={school:['مدرسة','school'],college:['كلية','book-open'],university:['جامعة','graduation-cap']};
const ST_ORD=['الأول','الثاني','الثالث','الرابع','الخامس','السادس','السابع','الثامن','التاسع','العاشر','الحادي عشر','الثاني عشر'];
const ST_LEVELS={school:['حضانة','روضة KG1','روضة KG2',...ST_ORD.map(x=>'الصف '+x)],
 college:['السنة التأسيسية',...ST_ORD.slice(0,4).map(x=>'السنة '+x.replace(/^ال/,'ال')),'دبلوم','دبلوم متقدم','بكالوريوس'],
 university:['السنة التأسيسية',...ST_ORD.slice(0,6).map(x=>'السنة '+x),'بكالوريوس','ماجستير','دكتوراه']};
let STF='all';
const acYear=(d=new Date())=>{const y=d.getFullYear();return d.getMonth()>=7?`${y}/${y+1}`:`${y-1}/${y}`};
function stCalc(t){const total=r3(num(t.total));const paid=r3((t.payments||[]).reduce((a,p)=>a+num(p.amount),0));const remaining=r3(Math.max(0,total-paid));const td=today();
 let cum=0;const sched=[...(t.installments||[])].filter(x=>num(x.amount)>0).sort((a,b)=>(a.dueDate||'').localeCompare(b.dueDate||'')).map(x=>{const st=cum;cum=r3(cum+num(x.amount));const cov=r3(Math.min(num(x.amount),Math.max(0,paid-st)));const left=r3(num(x.amount)-cov);return{...x,amount:num(x.amount),cov,left,late:left>0.0005&&(x.dueDate||'9')<td}});
 if(!sched.length&&remaining>0.0005&&t.dueDate)sched.push({id:'one',dueDate:t.dueDate,amount:total,cov:paid,left:remaining,late:t.dueDate<td});
 const lateS=sched.filter(x=>x.late);const next=sched.find(x=>x.left>0.0005)||null;
 const status=total>0&&remaining<=0.0005?'done':lateS.length?'late':'active';
 return{total,paid,remaining,pct:total?Math.min(100,paid/total*100):0,sched,next,overdue:r3(lateS.reduce((a,x)=>a+x.left,0)),lateN:lateS.length,status}}
const ST_ST={done:['مسددة بالكامل','ok'],late:['متأخر','bad'],active:['جارية','gray']};
function stLvUpd(){const st=($('#st_stage')||{}).value||'school';const dl=$('#dl_stlv');if(dl)dl.innerHTML=(ST_LEVELS[st]||[]).map(x=>`<option value="${esc(x)}">`).join('')}
function studyTile(){const A=live('tuition').filter(t=>!t.archived).map(t=>({t,c:stCalc(t)}));const rem=r3(A.reduce((a,x)=>a+x.c.remaining,0));const late=A.filter(x=>x.c.status==='late').length;const nx=A.map(x=>x.c.next).filter(Boolean).sort((a,b)=>a.dueDate.localeCompare(b.dueDate))[0];
 return hubTile('#/study','graduation-cap','الرسوم الدراسية',A.length?M(rem):'—',A.length?(late?`<b style="color:var(--bad)">${late} متأخر</b> · المتبقي`:nx?`القسط القادم ${esc(nx.dueDate)}`:'المتبقي من الرسوم'):'المدرسة والكلية والجامعة')}
function stRow({t,c}){const st=ST_ST[c.status];return `<div class="li" data-act="open" data-h="#/studyone/${t.id}"><div class="thumb">${I((ST_STAGE[t.stage]||ST_STAGE.school)[1])}</div>
 <div class="grow"><div class="t">${esc(t.person||'—')} · ${esc(t.institution||(ST_STAGE[t.stage]||[''])[0])}</div><div class="small muted">${(ST_WHO[t.who]||ST_WHO.child)[0]} · ${(ST_STAGE[t.stage]||ST_STAGE.school)[0]}${t.level?' · '+esc(t.level):''}${t.year?' · '+esc(t.year):''}</div>
 <div class="bar" style="margin-top:6px;height:6px"><i class="g" style="width:${c.pct}%"></i></div></div>
 <div style="text-align:left"><b>${M(c.remaining)}</b><div class="small muted">من ${fmt(c.total)}</div><span class="badge ${st[1]}">${c.status==='active'&&c.next?'القادم '+esc(c.next.dueDate):st[0]}</span></div></div>`}
function vStudy(){const all=live('tuition').map(t=>({t,c:stCalc(t)}));const cnt=k=>all.filter(x=>k==='all'||(x.t.who||'child')===k).length;
 const L0=all.filter(x=>STF==='all'||(x.t.who||'child')===STF);const Y=today().slice(0,4);
 const tot=r3(L0.reduce((a,x)=>a+x.c.total,0)),paid=r3(L0.reduce((a,x)=>a+x.c.paid,0)),rem=r3(L0.reduce((a,x)=>a+x.c.remaining,0)),od=r3(L0.reduce((a,x)=>a+x.c.overdue,0));
 const paidY=r3(L0.flatMap(x=>x.t.payments||[]).filter(p=>(p.date||'').startsWith(Y)).reduce((a,p)=>a+num(p.amount),0));
 const list=[...L0].sort((a,b)=>(a.c.status==='done')-(b.c.status==='done')||((a.c.next||{}).dueDate||'9').localeCompare((b.c.next||{}).dueDate||'9'));
 const per={};for(const x of L0){const k=(x.t.person||'—').trim();(per[k]=per[k]||{n:k,who:x.t.who,tot:0,paid:0,rem:0,c:0});per[k].tot+=x.c.total;per[k].paid+=x.c.paid;per[k].rem+=x.c.remaining;per[k].c++}
 const up=L0.flatMap(x=>x.c.sched.filter(s=>s.left>0.0005&&dayDiff(s.dueDate)<=60).map(s=>({x,s}))).sort((a,b)=>a.s.dueDate.localeCompare(b.s.dueDate));
 return{title:'الرسوم الدراسية',back:true,tab:'exp',html:`<div class="grid"><div class="stat"><div class="l">إجمالي الرسوم</div><div class="v">${M(tot)}</div><div class="small muted">${L0.length} سجل</div></div>
 <div class="stat"><div class="l">المدفوع</div><div class="v" style="color:var(--ok)">${M(paid)}</div><div class="small muted">منه ${M(paidY)} في ${Y}</div></div>
 <div class="stat"><div class="l">المتبقي</div><div class="v">${M(rem)}</div></div>
 <div class="stat"><div class="l">المتأخر</div><div class="v" style="color:${od?'var(--bad)':'var(--ink)'}">${M(od)}</div></div></div>
 <div class="chips scroll">${Object.entries({all:'الكل',...Object.fromEntries(Object.entries(ST_WHO).map(([k,v])=>[k,v[0]]))}).map(([k,v])=>`<button class="chip ${STF===k?'on':''}" data-act="stFilter" data-v="${k}">${v} (${cnt(k)})</button>`).join('')}</div>
 <div class="btns" style="margin:0 0 12px"><button class="btn pri" data-act="stNew">${I('plus')} رسوم دراسية جديدة</button></div>
 ${up.length?`<div class="card"><h3>${I('calendar-clock')} أقساط خلال 60 يوماً</h3>${up.map(({x,s})=>{const d=dayDiff(s.dueDate);return `<div class="li" data-act="open" data-h="#/studyone/${x.t.id}"><div class="thumb">${I('graduation-cap')}</div><div class="grow"><div class="t">${esc(x.t.person||'')} · ${esc(x.t.institution||'')}</div><div class="small muted nw">${esc(s.dueDate)}</div></div><b>${M(s.left)}</b> <span class="badge ${d<0?'bad':d<=7?'warn':'gray'}">${d<0?`متأخر ${-d} يوم`:d===0?'اليوم':`بعد ${d} يوم`}</span></div>`}).join('')}</div>`:''}
 ${Object.keys(per).length>1?`<div class="card"><h3>حسب الشخص</h3><div class="scrollx"><table class="t"><tr><th>الاسم</th><th></th><th>السجلات</th><th>الرسوم</th><th>المدفوع</th><th>المتبقي</th></tr>${Object.values(per).sort((a,b)=>b.tot-a.tot).map(p=>`<tr><td><b>${esc(p.n)}</b></td><td class="small muted">${(ST_WHO[p.who]||ST_WHO.child)[0]}</td><td>${p.c}</td><td>${fmt(r3(p.tot))}</td><td>${fmt(r3(p.paid))}</td><td><b>${fmt(r3(p.rem))}</b></td></tr>`).join('')}</table></div></div>`:''}
 <div class="card">${list.length?list.map(stRow).join(''):`<div class="empty"><div class="emptyic">${I('graduation-cap')}</div><h3>لا توجد رسوم دراسية ${STF==='all'?'بعد':'في هذا التصنيف'}</h3><p class="small">سجّل رسوم المدرسة أو الكلية أو الجامعة وأقساطها، وتابع ما دفعته وما تبقّى.</p></div>`}</div>
 <div class="small muted">يمكن إخفاء هذا القسم من الإعدادات. الدفعات تُخصم من رصيد الحساب المختار وتدخل في توقّع السيولة.</div>`}}
function vStudyOne(id){const t=byId('tuition',id);if(!t)return null;const c=stCalc(t);const st=ST_ST[c.status];const pays=[...(t.payments||[])].sort((a,b)=>(a.date||'').localeCompare(b.date||''));
 return{title:t.person||'رسوم دراسية',back:true,tab:'exp',html:`<div class="card"><div class="hdr"><h2>${I((ST_STAGE[t.stage]||ST_STAGE.school)[1])} ${esc(t.person||'')}</h2><span class="badge ${st[1]}">${st[0]}</span></div>
 <div class="small muted">${(ST_WHO[t.who]||ST_WHO.child)[0]} · ${(ST_STAGE[t.stage]||ST_STAGE.school)[0]}${t.institution?' '+esc(t.institution):''}${t.level?' · '+esc(t.level):''}${t.year?' · العام الدراسي '+esc(t.year):''}</div>
 <div class="grid" style="margin:10px 0 4px"><div class="stat"><div class="l">قيمة الدراسة</div><div class="v">${M(c.total)}</div></div><div class="stat"><div class="l">المدفوع</div><div class="v" style="color:var(--ok)">${M(c.paid)}</div></div>
 <div class="stat"><div class="l">المتبقي</div><div class="v">${M(c.remaining)}</div></div>${c.overdue?`<div class="stat"><div class="l">المتأخر</div><div class="v" style="color:var(--bad)">${M(c.overdue)}</div></div>`:''}</div>
 <div class="bar"><i class="g" style="width:${c.pct}%"></i></div><div class="barinfo"><span class="pct">${Math.round(c.pct)}% مدفوع</span>${c.next?`<span class="badge ${c.next.late?'bad':'gray'}">القسط ${c.next.late?'المتأخر':'القادم'} ${esc(c.next.dueDate)} · ${M(c.next.left)}</span>`:''}</div>
 ${t.notes?`<div class="small muted" style="margin-top:8px">${esc(t.notes)}</div>`:''}
 <div class="btns">${c.remaining>0.0005?`<button class="btn pri" data-act="stPay" data-id="${t.id}">${I('banknote')} تسجيل دفعة</button>`:''}<button class="btn" data-act="stEdit" data-id="${t.id}">${I('pencil')} تعديل</button><button class="btn" data-act="stRenew" data-id="${t.id}" title="نسخ للعام الدراسي التالي بالمستوى التالي">${I('copy')} العام التالي</button><button class="btn danger" data-act="stDel" data-id="${t.id}" title="حذف">${I('trash-2')}</button></div></div>
 <div class="card"><h3>جدول الأقساط</h3>${c.sched.length?c.sched.map((x,i)=>`<div class="sched"><span>القسط ${i+1} · <span class="nw">${esc(x.dueDate||'—')}</span></span><span>${M(x.amount)} ${x.left<=0.0005?'<span class="badge ok">مدفوع</span>':x.cov>0?`<span class="badge warn">مدفوع جزئياً · باقي ${fmt(x.left)}</span>`:x.late?'<span class="badge bad">متأخر</span>':'<span class="badge gray">قادم</span>'}</span></div>`).join(''):'<div class="small muted">بلا أقساط: مبلغ واحد. يمكنك تقسيطه من «تعديل».</div>'}</div>
 <div class="card"><h3>الدفعات (${pays.length})</h3>${pays.length?pays.map(p=>`<div class="li" style="cursor:default"><div class="thumb" ${p.attachmentFileName?`data-thumb="${esc(p.attachmentFileName)}" data-act="view" data-fn="${esc(p.attachmentFileName)}" style="cursor:zoom-in"`:''}>${I('banknote')}</div>
 <div class="grow"><div class="t">${M(p.amount)}</div><div class="small muted"><span class="nw">${esc(p.date)}</span> · ${esc(L.pay[p.paymentMethod]||'')}${p.accountId&&accName(p.accountId)?' · '+esc(accName(p.accountId)):''}${p.notes?' · '+esc(p.notes):''}</div></div>
 <button class="btn sm" data-act="stPay" data-id="${t.id}" data-pid="${p.id}" title="تعديل">${I('pencil')}</button><button class="btn sm danger" data-act="stPayDel" data-id="${t.id}" data-pid="${p.id}" title="حذف">${I('trash-2')}</button></div>`).join(''):'<div class="small muted">لم تُسجَّل أي دفعة بعد.</div>'}</div>${auditCard('tuition',t)}`}}
function stInstRows(list){return list.map(x=>`<div class="row sti" style="gap:8px;margin-bottom:6px" data-iid="${esc(x.id||'')}"><input type="date" class="sti_d" value="${esc(x.dueDate||'')}" style="flex:1"><input class="sti_a" inputmode="decimal" value="${x.amount===''||x.amount==null?'':esc(x.amount)}" placeholder="المبلغ" style="flex:1"></div>`).join('')}
function stGenList(total,n,first,every){n=Math.max(1,n|0);const base=Math.floor(total/n*1000)/1000;const out=[];for(let i=0;i<n;i++)out.push({id:'',dueDate:addMonths(first,i*every),amount:i===n-1?r3(total-base*(n-1)):base});return out}
function studyModal(t){const isNew=!t;t=t||{who:'child',stage:'school',year:acYear(),installments:[]};const names=[...new Set(live('tuition').map(x=>x.person).filter(Boolean))];
 const inst=(t.installments||[]).length?t.installments:(num(t.total)?stGenList(num(t.total),3,today(),3):[]);
 openModal(`<h3>${isNew?'رسوم دراسية جديدة':'تعديل الرسوم الدراسية'}</h3><div class="fg">
 <label class="f"><span>لمن</span><select id="st_who">${opts(Object.fromEntries(Object.entries(ST_WHO).map(([k,v])=>[k,v[0]])),t.who||'child')}</select></label>
 <label class="f"><span>اسم الطالب/ـة *</span><input id="st_person" list="dl_stp" value="${esc(t.person)}"><datalist id="dl_stp">${names.map(n=>`<option value="${esc(n)}">`).join('')}</datalist></label>
 <label class="f"><span>نوع الدراسة</span><select id="st_stage">${opts(Object.fromEntries(Object.entries(ST_STAGE).map(([k,v])=>[k,v[0]])),t.stage||'school')}</select></label>
 <label class="f"><span>المستوى الدراسي</span><input id="st_level" list="dl_stlv" value="${esc(t.level)}" placeholder="مثال: الصف الخامس"><datalist id="dl_stlv">${(ST_LEVELS[t.stage||'school']||[]).map(x=>`<option value="${esc(x)}">`).join('')}</datalist></label>
 <label class="f"><span>اسم المدرسة / الكلية / الجامعة</span><input id="st_inst" list="dl_sti" value="${esc(t.institution)}"><datalist id="dl_sti">${[...new Set(live('tuition').map(x=>x.institution).filter(Boolean))].map(n=>`<option value="${esc(n)}">`).join('')}</datalist></label>
 <label class="f"><span>العام الدراسي</span><input id="st_year" value="${esc(t.year||acYear())}" placeholder="2026/2027"></label>
 <label class="f"><span>قيمة الدراسة *</span><input id="st_total" inputmode="decimal" value="${esc(t.total??'')}"></label></div>
 <div class="card" style="margin:8px 0;padding:10px"><div class="hdr"><b>الأقساط</b><span class="small muted">اتركها فارغة إن كانت دفعة واحدة</span></div>
 <div class="fg"><label class="f"><span>عدد الأقساط</span><select id="st_n">${opts({'1':'1','2':'2','3':'3','4':'4','5':'5','6':'6','8':'8','9':'9','10':'10','12':'12'},String((t.installments||[]).length||3))}</select></label>
 <label class="f"><span>أول قسط</span><input type="date" id="st_first" value="${esc((inst[0]||{}).dueDate||today())}"></label>
 <label class="f"><span>كل</span><select id="st_every">${opts({'1':'شهر','2':'شهرين','3':'3 أشهر','4':'4 أشهر','6':'6 أشهر'},'3')}</select></label></div>
 <button type="button" class="btn sm" data-act="stGen">${I('refresh-cw')} توزيع القيمة على الأقساط</button><div id="st_rows" style="margin-top:8px">${stInstRows(inst)}</div></div>
 <label class="f"><span>ملاحظات</span><input id="st_notes" value="${esc(t.notes)}"></label>
 <div class="btns"><button class="btn pri" data-act="stSave" data-id="${esc(t.id||'')}">حفظ</button><button class="btn" data-act="close">إلغاء</button></div>`)}
function stPayModal(t,p){window._repImg=null;const c=stCalc(t);openModal(`<h3>${p?'تعديل دفعة':'تسجيل دفعة'}: ${esc(t.person||'')}</h3>
 <div class="small muted" style="margin-bottom:8px">${esc(t.institution||'')} · المتبقي ${M(r3(c.remaining+(p?num(p.amount):0)))}</div>
 <div class="fg"><label class="f"><span>المبلغ المدفوع *</span><input id="rp_amt" inputmode="decimal" value="${p?p.amount:(c.overdue||(c.next?c.next.left:c.remaining)||'')}"></label>
 <label class="f"><span>تاريخ الدفع</span><input type="date" id="rp_date" value="${esc(p?.date||today())}"></label>
 <label class="f"><span>طريقة الدفع</span><select id="rp_pay">${opts(L.pay,p?.paymentMethod||'bank_transfer')}</select></label>${accSel('rp_acc',p?p.accountId:undefined,p?.paymentMethod||'bank_transfer','من حساب')}</div>
 <label class="f"><span>ملاحظة</span><input id="rp_notes" value="${esc(p?.notes)}" placeholder="مثال: القسط الثاني"></label>
 <div class="row" style="align-items:center"><div id="rpImg" class="thumb" ${p?.attachmentFileName?`data-thumb="${esc(p.attachmentFileName)}"`:''}>${I('receipt-text')}</div><label class="btn">صورة الإيصال<input type="file" accept="image/*" id="rp_file" hidden></label></div>
 <div class="btns"><button class="btn pri" data-act="stPaySave" data-id="${t.id}" data-pid="${p?.id||''}">حفظ الدفعة</button><button class="btn" data-act="close">إلغاء</button></div>`)}
"""
rep("\n/* ================= صيانة وتطوير الأصول ================= */", MOD + "\n/* ================= صيانة وتطوير الأصول ================= */")

ACTS = r""" stFilter:el=>{STF=el.dataset.v;rerender()},stNew:()=>studyModal(null),stEdit:el=>studyModal(byId('tuition',el.dataset.id)),
 stGen:()=>{const tot=num($('#st_total').value);if(!(tot>0))return toast('أدخل قيمة الدراسة أولاً');const old=$$('#st_rows .sti').map(r=>r.dataset.iid);const L1=stGenList(tot,num($('#st_n').value)||1,$('#st_first').value||today(),num($('#st_every').value)||3).map((x,i)=>({...x,id:old[i]||''}));$('#st_rows').innerHTML=stInstRows(L1)},
 stSave:async el=>{const person=$('#st_person').value.trim(),total=r3(num($('#st_total').value));if(!person)return toast('أدخل اسم الطالب');if(!(total>0))return toast('أدخل قيمة الدراسة');
  const inst=$$('#st_rows .sti').map(r=>({id:r.dataset.iid||uid('si'),dueDate:$('.sti_d',r).value,amount:r3(num($('.sti_a',r).value))})).filter(x=>x.amount>0&&x.dueDate).sort((a,b)=>a.dueDate.localeCompare(b.dueDate));
  const sum=r3(inst.reduce((a,x)=>a+x.amount,0));if(inst.length&&Math.abs(sum-total)>0.0005&&!await ask(`مجموع الأقساط ${mt(sum)} لا يساوي قيمة الدراسة ${mt(total)}. حفظ على أي حال؟`,{ok:'حفظ'}))return;
  const old=el.dataset.id?byId('tuition',el.dataset.id):null;const t={...(old?clone(old):{id:uid('tu'),payments:[]}),who:$('#st_who').value,person,stage:$('#st_stage').value,level:$('#st_level').value.trim(),institution:$('#st_inst').value.trim(),year:$('#st_year').value.trim(),total,installments:inst,notes:$('#st_notes').value.trim(),dueDate:inst.length?'':(old&&old.dueDate)||today()};
  await commit('tuition',t,'تم الحفظ');closeModal();if(old)rerender();else location.hash='#/studyone/'+t.id},
 stPay:el=>{const t=byId('tuition',el.dataset.id);stPayModal(t,el.dataset.pid?(t.payments||[]).find(p=>p.id===el.dataset.pid):null)},
 stPaySave:async el=>{const t=clone(byId('tuition',el.dataset.id));const amt=r3(num($('#rp_amt').value));if(!(amt>0))return toast('أدخل مبلغاً صحيحاً');const ps=t.payments||[];let p=el.dataset.pid?ps.find(x=>x.id===el.dataset.pid):null;if(!p){p={id:uid('tp'),createdAt:nowISO()};ps.push(p)}
  Object.assign(p,{date:$('#rp_date').value||today(),amount:amt,paymentMethod:$('#rp_pay').value,notes:$('#rp_notes').value.trim(),accountId:($('#rp_acc')&&$('#rp_acc').value)||null});
  if(window._repImg){const fn=`${p.id}_receipt.jpg`;await persistImage(fn,window._repImg);urlCache.delete(fn);urlCache.delete(fn+'#t');p.attachmentFileName=fn}
  t.payments=ps;const c=stCalc(t);if(c.paid>c.total+0.0005&&!await ask(`إجمالي المدفوع (${mt(c.paid)}) سيتجاوز قيمة الدراسة (${mt(c.total)}). متابعة؟`))return;
  await commit('tuition',t,c.remaining<=0.0005?'تم السداد بالكامل':'تم تسجيل الدفعة');closeModal();rerender()},
 stPayDel:async el=>{if(!await ask('حذف هذه الدفعة؟',{ok:'حذف',danger:true}))return;const t=clone(byId('tuition',el.dataset.id));t.payments=(t.payments||[]).filter(p=>p.id!==el.dataset.pid);await commit('tuition',t,'تم الحذف');rerender()},
 stDel:async el=>{if(!await ask('حذف سجل الرسوم الدراسية مع دفعاته؟ يمكن استرجاعه من السلة.',{ok:'حذف',danger:true}))return;await softDelete('tuition',el.dataset.id,'تم الحذف');location.hash='#/study'},
 stRenew:async el=>{const o=byId('tuition',el.dataset.id);const lv=ST_LEVELS[o.stage]||[];const li=lv.indexOf(o.level);const yr=(o.year||'').replace(/(\d{4})\/(\d{4})/,(m,a,b)=>`${+a+1}/${+b+1}`)||acYear();
  const t={id:uid('tu'),who:o.who,person:o.person,stage:o.stage,institution:o.institution,level:li>=0&&li<lv.length-1?lv[li+1]:o.level,year:yr,total:o.total,notes:'',payments:[],installments:(o.installments||[]).map(x=>({id:uid('si'),dueDate:addMonths(x.dueDate,12),amount:x.amount})),dueDate:o.dueDate?addMonths(o.dueDate,12):''};
  await commit('tuition',t,'أُنشئ العام التالي، راجع القيمة والأقساط');location.hash='#/studyone/'+t.id;setTimeout(()=>studyModal(byId('tuition',t.id)),350)},
 propNew:()=>propModal(),"""
rep(" propNew:()=>propModal(),", ACTS)

open(P, 'w', encoding='utf8').write(s)
print('ok study')

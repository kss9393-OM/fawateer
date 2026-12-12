#!/usr/bin/env python3
# 2.2: صلاحيات أعضاء الحساب (العائلة / مشاهد / مُدخل فواتير / كاملة) تُفرض من السحابة، وقسم «مصروف البيت»
import sys
P = 'web/src.html'
s = open(P, encoding='utf8').read()

def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        sys.exit(f'expected {count} got {n}: {old[:110]!r}')
    s = s.replace(old, new)

# ---------- حارس الكتابة ----------
rep("async function save(coll,obj,{touch=true,audit=touch}={}){const t=nowISO();",
    "async function save(coll,obj,{touch=true,audit=touch}={}){if(touch&&typeof PERMS==='function'&&PERMS()&&coll!=='users'){const pv=S[coll].find(x=>x.id===obj.id);if(!pv)obj._owner=obj._owner||USER.id;else if(pv._owner)obj._owner=pv._owner;if(!permOK(coll,obj,pv)){PERM_DENY=true;return pv||obj}}const t=nowISO();")
rep("async function commit(coll,obj,msg){const prev=clone(byIdAny(coll,obj.id));await save(coll,obj);",
    "let PERM_DENY=false;\nasync function commit(coll,obj,msg){const prev=clone(byIdAny(coll,obj.id));PERM_DENY=false;await save(coll,obj);if(PERM_DENY){toast('لا تملك صلاحية هذا الإجراء');return}")
rep("async function softDelete(coll,id,msg,extra){const prev=clone(byIdAny(coll,id));if(!prev)return;const t=nowISO();await save(coll,{...prev,deletedAt:t});",
    "async function softDelete(coll,id,msg,extra){const prev=clone(byIdAny(coll,id));if(!prev)return;const t=nowISO();PERM_DENY=false;await save(coll,{...prev,deletedAt:t});if(PERM_DENY){toast('لا تملك صلاحية الحذف. يحذفه من أضافه أو مدير الحساب');return}")

# ---------- الموجّه والتنقل ----------
rep("try{if(['debts','debt','debtform'].includes(r)&&recLocked())v=vGate();",
    "document.body.classList.toggle('lim-noinc',!!PERMS()&&!['rentals','receivables','cheques','wealth'].some(c=>lvl(c)>0));document.body.classList.toggle('lim-nomoney',!!PERMS()&&!((PERMS().scope||{}).accounts||[1]).length);\n try{if(!routeOK(r))v=vNoPerm();else if(['debts','debt','debtform'].includes(r)&&recLocked())v=vGate();")
rep("function vHome(){", "function vHome(){if(PERMS())return vHomeLim();")
rep("${NAV.filter(x=>!(Array.isArray(x)&&x[0]==='study'&&S.settings.hideStudy)).map(", "${navList().map(")
rep("['study','study,studyone','graduation-cap','الرسوم الدراسية'],", "['study','study,studyone','graduation-cap','الرسوم الدراسية'],['household','household','shopping-basket','مصروف البيت'],")
rep("study:'exp',studyone:'exp',", "study:'exp',studyone:'exp',household:'exp',")
rep("case 'study':v=vStudy();break;", "case 'study':v=vStudy();break;case 'household':v=vHousehold(q);break;")
rep("...(S.settings.hideStudy?[]:[studyTile()]),", "...(S.settings.hideStudy?[]:[studyTile()]),hhTile(),")
rep("""<div class="hubg">${tiles.join('')}</div>`}}""", """<div class="hubg">${tiles.filter(tileOK).join('')}</div>`}}""")
rep("L2.filter(x=>MORE_KEEP.includes(x[0]", "L2.filter(x=>routeOK(x[0].slice(2))&&MORE_KEEP.includes(x[0]")
rep("async function wealthSnap(", "async function wealthSnap(){if(PERMS())return;return wealthSnap0(...arguments)}\nasync function wealthSnap0(")

# ---------- الدراسة: «لمن» حسب الصلاحية ----------
rep("""<select id="st_who">${opts(Object.fromEntries(Object.entries(ST_WHO).map(([k,v])=>[k,v[0]])),t.who||'child')}</select>""",
    """<select id="st_who">${opts(Object.fromEntries(Object.entries(ST_WHO).filter(([k])=>inScope('tuitionWho',k)).map(([k,v])=>[k,v[0]])),t.who||'child')}</select>""")
rep("""${Object.entries({all:'الكل',...Object.fromEntries(Object.entries(ST_WHO).map(([k,v])=>[k,v[0]]))})""",
    """${Object.entries({all:'الكل',...Object.fromEntries(Object.entries(ST_WHO).filter(([k])=>inScope('tuitionWho',k)).map(([k,v])=>[k,v[0]]))})""")

# ---------- الجلسة: مسح بيانات الجهاز عند دخول عضو محدود الصلاحية لأول مرة، وتتبّع تغيّر الصلاحيات ----------
rep(" if(prev!==ws){S.settings.cloudWs=ws;S.settings.cloudSeq=0;S.settings.cloudPushedAt=''}",
    " if(res.user.perms&&hasLocal&&S.settings.lastCloudUser!==res.user.id)await wipeLocal();S.settings.lastCloudUser=res.user.id;\n if(prev!==ws){S.settings.cloudWs=ws;S.settings.cloudSeq=0;S.settings.cloudPushedAt=''}")
rep("'seqResetV18','seqResetV20',", "'seqResetV18','seqResetV20','lastCloudUser',")
rep(" try{const tok=cloudTok(),mark=nowISO(),since=S.settings.cloudPushedAt||'';",
    """ try{if(Date.now()-(window._meAt||0)>5*60000){window._meAt=Date.now();const u=await rpc('fw_me',{p_token:cloudTok()});if(await permsCheck(u))return}
  const tok=cloudTok(),mark=nowISO(),since=S.settings.cloudPushedAt||'';""")
rep("const data={};\n   for(const x of r.rows||[])(data[x.coll]=data[x.coll]||[]).push(x.data);",
    "const data={};\n   for(const x of r.rows||[])(data[x.coll]=data[x.coll]||[]).push(x.data);for(const d of data.invoices||[])if(USER&&d._owner&&d._owner!==USER.id&&!d.deletedAt&&!byIdAny('invoices',d.id))(window._others=window._others||[]).push(d);")
rep("  S.settings.cloudSeq=seq;await saveSettings();\n", "  S.settings.cloudSeq=seq;await saveSettings();othersNotify();\n")

MOD = r"""
/* ================= صلاحيات الأعضاء ================= */
/* تُفرض من السحابة: ما لا يحق للعضو رؤيته لا يُرسل إلى جهازه أصلاً، وما لا يحق له تعديله يُرفض عند الرفع. هنا انعكاسها في الواجهة فقط. */
const PERMS=()=>(typeof USER!=='undefined'&&USER&&USER.perms)||null;
const lvl=c=>{const p=PERMS();return p?num((p.c||{})[c]):3};
const inScope=(k,v)=>{const p=PERMS();const sc=(p&&p.scope)||{};return !(k in sc)||(v!=null&&sc[k].includes(v))};
function canRead(c,d){const p=PERMS();if(!p)return true;if(lvl(c)<1)return false;if(d._owner&&d._owner===USER.id)return true;const sc=p.scope||{};
 switch(c){case 'tuition':return inScope('tuitionWho',d.who||'child');case 'accounts':return inScope('accounts',d.id);case 'txns':return !('accounts' in sc)||[d.accountId,d.from,d.to].some(v=>v&&inScope('accounts',v));
  case 'pettyCash':return inScope('pettyCash',d.id);case 'projects':return inScope('projects',d.id);case 'budgetItems':return inScope('projects',d.projectId);
  case 'invoices':if(!sc.inv)return true;return !!((sc.inv.includes('pettyCash')&&d.pettyCashId&&inScope('pettyCash',d.pettyCashId))||(sc.inv.includes('bills')&&d.recurringId)||(sc.inv.includes('projects')&&(d.allocations||[]).some(a=>inScope('projects',a.projectId))))}return true}
function permOK(c,obj,prev){return lvl(c)>=2&&canRead(c,obj)&&(!prev||canRead(c,prev))&&(!obj.deletedAt||lvl(c)>=3||!prev||prev._owner===USER.id)}
const ROUTE_C={projects:['projects',1],project:['projects',1],archive:['invoices',1],inv:['invoices',1],invform:['invoices',2],bills:['recurring',1],recurring:['recurring',1],contracts:['contracts',1],contract:['contracts',1],
 study:['tuition',1],studyone:['tuition',1],vendors:['vendors',2],prices:['vendors',2],household:['pettyCash',1],properties:['wealth',1],property:['wealth',1],occupancy:['rentals',1],rents:['rentals',1],rent:['rentals',1],
 debts:['receivables',1],debt:['receivables',1],debtform:['receivables',2],cheques:['cheques',1],accounts:['accounts',1],account:['accounts',1],recon:['accounts',3],wealth:['*'],forecast:['*'],analytics:['*'],props:['*'],aging:['*'],vat:['*'],backup:['*'],trash:['*'],diag:['*']};
function routeOK(r){if(!PERMS())return true;const x=ROUTE_C[r];if(!x)return true;if(x[0]==='*')return false;if(x[0]==='accounts'&&!(((PERMS().scope||{}).accounts)||[1]).length)return false;return lvl(x[0])>=x[1]}
const tileOK=t=>{const m=t.match(/href="#\/([a-z]+)/);return !m||routeOK(m[1])};
function navList(){return NAV.filter(x=>!Array.isArray(x)||((x[0]!=='study'||!S.settings.hideStudy)&&(x[0]!=='household'||PERMS()||hhList().length||live('pettyCash').length)&&routeOK(x[0]))).filter((x,i,a)=>typeof x!=='string'||(a[i+1]&&typeof a[i+1]!=='string'))}
function vNoPerm(){return{title:'غير متاح',back:true,html:`<div class="card empty"><div class="emptyic">${I('lock')}</div><h3>هذا القسم غير متاح لحسابك</h3><p class="small">صلاحياتك يحددها مدير الحساب.</p><button class="btn" data-act="open" data-h="#/">الرئيسية</button></div>`}}
async function permsCheck(u){const old=JSON.stringify((S.settings.cloud&&S.settings.cloud.user&&S.settings.cloud.user.perms)||null),now=JSON.stringify(u.perms||null);S.settings.cloud.user=u;USER=u;
 if(old===now){await saveSettings();return false}
 if(u.perms)await wipeLocal();else{S.settings.cloudSeq=0;S.settings.cloudPushedAt='';await saveSettings()}
 toast('تم تحديث صلاحياتك، وتجري إعادة المزامنة');buildSideNav();CS=false;setTimeout(()=>{syncNow({silent:true}).then(()=>{location.hash='#/';render()})},300);return true}
function othersNotify(){const L0=window._others||[];window._others=[];if(!L0.length||S.settings.memberNotify===false||PERMS())return;const by=[...new Set(L0.map(d=>d.createdBy).filter(Boolean))].join('، ')||'عضو آخر';const sum=r3(L0.reduce((t,d)=>t+num(d.totalAmount)*(num(d.exchangeRate)||1),0));
 const msg=`${by}: ${L0.length===1?'مصروف جديد':L0.length+' مصروفات جديدة'} بقيمة ${mt(sum)}`;toast(msg);addLog('sync','الأعضاء',msg);
 const ln=LN();if(ln)ln.schedule({notifications:[{id:Math.floor(Date.now()/1000)%2000000000,title:'فواتيري',body:msg,smallIcon:'ic_stat_fawateer',extra:{h:L0.length===1?'#/inv/'+L0[0].id:'#/household'}}]}).catch(()=>{})}
/* القوالب */
const PERM_SECS=[['invoices','الفواتير والمصروفات'],['recurring','الفواتير الشهرية'],['tuition','الرسوم الدراسية'],['pettyCash','العُهد ومصروف البيت'],['projects','المشاريع وبنودها'],['vendors','الجهات والموردون'],['contracts','عقود المقاولين'],
 ['rentals','الإيجارات'],['wealth','العقارات وصافي الثروة'],['receivables','الديون المستحقة لك'],['cheques','الشيكات'],['accounts','الحسابات وحركاتها']];
const PERM_LV={0:'مخفي',1:'مشاهدة',2:'مشاهدة وإضافة',3:'كامل'};
const PERM_TPL={family:'العائلة',viewer:'مشاهد فقط',entry:'مُدخل فواتير',full:'كاملة'};
function permTpl(k){const all=Object.fromEntries(PERM_SECS.map(([c])=>[c,1]));
 if(k==='family')return{tpl:'family',c:{invoices:2,recurring:2,tuition:2,pettyCash:1,vendors:1,accounts:1},scope:{tuitionWho:['child','wife'],pettyCash:hhList().map(p=>p.id),accounts:[],inv:['pettyCash','bills']}};
 if(k==='viewer')return{tpl:'viewer',c:all,scope:{}};
 if(k==='entry')return{tpl:'entry',c:{invoices:2,projects:1,vendors:2},scope:{projects:live('projects').map(p=>p.id),inv:['projects']}};
 return null}
function permNorm(p){if(!p)return null;p.c=p.c||{};p.c.budgetItems=p.c.projects||0;p.c.txns=p.c.accounts?1:0;for(const k in p.c)if(!p.c[k])delete p.c[k];return p}
const permLabel=p=>!p?'صلاحية كاملة':(PERM_TPL[p.tpl]||'مخصّصة')+(p.custom?' (معدّلة)':'');
function permModal(m){window._PM={id:m.id,name:m.displayName,p:clone(m.perms)};permRender()}
function permRender(){const PM=window._PM,p=PM.p;const sc=(p&&p.scope)||{};const chk=(id,on,t)=>`<label class="chk"><input type="checkbox" id="${id}" ${on?'checked':''}> ${t}</label>`;
 const box=(key,items,label)=>`<div class="f"><span>${label}</span><div class="pmbox">${items.length?(key in sc?'':'<div class="small muted">الكل مسموح</div>')+items.map(([id,n])=>chk(`pm_${key}_${id}`,!(key in sc)||sc[key].includes(id),esc(n))).join(''):'<div class="small muted">لا يوجد</div>'}</div></div>`;
 openModal(`<h3>صلاحيات ${esc(PM.name)}</h3><div class="seg" style="margin:0 0 10px">${Object.entries(PERM_TPL).map(([k,t])=>`<button data-act="permTpl" data-v="${k}" class="${(p?p.tpl:'full')===k?'on':''}">${t}</button>`).join('')}</div>
 ${!p?'<div class="hint info small">يرى ويعدّل كل بيانات الحساب مثل المدير، لكنه لا يدير المستخدمين.</div>':`
 <div class="small muted" style="margin-bottom:6px">${p.tpl==='family'?'مناسب للزوجة: مصروف البيت والفواتير الشهرية ودراسة الأولاد، دون الديون والحسابات البنكية والعقارات.':p.tpl==='viewer'?'يرى كل شيء ولا يعدّل شيئاً، مثل المحاسب.':p.tpl==='entry'?'يضيف فواتير على المشاريع المختارة فقط ولا يرى الإجماليات الأخرى.':''}</div>
 <div class="scrollx"><table class="t pmt"><tr><th>القسم</th><th>الصلاحية</th></tr>${PERM_SECS.map(([c,t])=>`<tr><td>${t}</td><td><select id="pm_c_${c}">${opts(PERM_LV,String(num((p.c||{})[c])))}</select></td></tr>`).join('')}</table></div>
 <div class="small muted" style="margin:6px 0 10px">«مشاهدة وإضافة» تسمح بالإضافة وتسجيل الدفعات وتعديل ما يراه، والحذف لما أضافه بنفسه فقط.</div>
 <div class="fg">${box('tuitionWho',Object.entries(ST_WHO).map(([k,v])=>[k,v[0]]),'الرسوم الدراسية: لمن يرى')}
 ${box('pettyCash',live('pettyCash').map(x=>[x.id,x.name+(x.household?' (البيت)':'')]),'العُهد المسموحة')}
 ${box('accounts',accs().map(a=>[a.id,a.name]),'الحسابات المسموحة')}
 ${box('projects',live('projects').map(x=>[x.id,x.name]),'المشاريع المسموحة')}
 <div class="f"><span>أي الفواتير يرى</span><div class="pmbox">${chk('pm_inv_all',!sc.inv,'كل الفواتير')}${[['pettyCash','مصروفات العُهد المسموحة'],['bills','الفواتير الشهرية'],['projects','فواتير المشاريع المسموحة']].map(([k,t])=>chk('pm_inv_'+k,sc.inv&&sc.inv.includes(k),t)).join('')}<div class="small muted">وكل ما يضيفه بنفسه دائماً.</div></div></div></div>`}
 <div class="hint small">تُطبَّق من السحابة: البيانات المحجوبة لا تصل إلى جهازه ولا إلى نسخه الاحتياطية، وتُعاد مزامنته تلقائياً عند تغيير صلاحياته.</div>
 <div class="btns"><button class="btn pri" data-act="permSave">حفظ الصلاحيات</button><button class="btn" data-act="close">إلغاء</button></div>`)}
function permRead(){const PM=window._PM;if(!PM.p)return null;const p={tpl:PM.p.tpl,custom:PM.p.custom,c:{},scope:{}};for(const [c] of PERM_SECS)p.c[c]=num($('#pm_c_'+c).value);
 const sel=(key,ids)=>{const on=ids.filter(id=>$(`#pm_${key}_${id}`)&&$(`#pm_${key}_${id}`).checked);if(on.length<ids.length||!ids.length)p.scope[key]=on};
 sel('tuitionWho',Object.keys(ST_WHO));sel('pettyCash',live('pettyCash').map(x=>x.id));sel('accounts',accs().map(a=>a.id));sel('projects',live('projects').map(x=>x.id));
 if(!$('#pm_inv_all').checked)p.scope.inv=['pettyCash','bills','projects'].filter(k=>$('#pm_inv_'+k).checked);
 if(JSON.stringify(permNorm(clone(p)).c)!==JSON.stringify(permNorm(permTpl(p.tpl)||{c:{}}).c))p.custom=true;return permNorm(p)}

/* ================= مصروف البيت ================= */
const HH_CATS=[['مقاضي وبقالة','shopping-basket'],['خضار وفواكه','leaf'],['لحوم وأسماك','beef'],['مستلزمات البيت','house'],['الأولاد','baby'],['مطاعم وتوصيل','utensils'],['صحة وصيدلية','heart'],['ملابس','shirt'],['وقود ومواصلات','fuel'],['أخرى','tag']];
const hhList=()=>live('pettyCash').filter(p=>p.household);
function hhMonth(pc,m){const L0=pcCalc(pc).invs.filter(i=>(i.date||'').startsWith(m));const spent=r3(L0.reduce((t,i)=>t+loc(i),0));const bud=num(pc.monthlyBudget);return{L:L0,spent,bud,left:r3(bud-spent),pct:bud?spent/bud*100:0}}
function hhTile(){const H=hhList();if(!H.length)return PERMS()?'':hubTile('#/household','shopping-basket','مصروف البيت',null,'ميزانية شهرية للبيت تشاركها مع العائلة');const mk=today().slice(0,7);const x=H.map(p=>hhMonth(p,mk));const sp=r3(x.reduce((t,a)=>t+a.spent,0)),bd=r3(x.reduce((t,a)=>t+a.bud,0));
 return hubTile('#/household','shopping-basket','مصروف البيت',M(bd?r3(bd-sp):sp),bd?`المتبقي هذا الشهر من ${fmt(bd)}`:'مصروف هذا الشهر',bd&&sp>bd?'bad':'')}
function vHousehold(q){const H=hhList();const adm=!PERMS();
 if(!H.length)return{title:'مصروف البيت',back:true,tab:'exp',html:`<div class="card empty"><div class="emptyic">${I('shopping-basket')}</div><h3>مصروف البيت</h3><p class="small">${adm?'حدّد ميزانية شهرية للبيت. تسجّل زوجتك (أو أنت) المشتريات من الهاتف، ويرى كلاكما المتبقي من الشهر، دون أن ترى حساباتك البنكية.':'لم يُنشئ مدير الحساب مصروف البيت بعد.'}</p>${adm?`<button class="btn pri" data-act="hhNew">${I('plus')} إنشاء مصروف البيت</button>`:''}</div>`};
 const pc=H.find(p=>p.id===q.id)||H[0];const mk=q.m||today().slice(0,7);const c=hhMonth(pc,mk);const bal=pcCalc(pc);const cur=mk===today().slice(0,7);
 const dLeft=cur?Math.max(1,new Date(+mk.slice(0,4),+mk.slice(5,7),0).getDate()-new Date().getDate()+1):0;
 const byC={};for(const i of c.L){const k=i.category||'أخرى';byC[k]=r3((byC[k]||0)+loc(i))}const cats=Object.entries(byC).sort((a,b)=>b[1]-a[1]);const cmax=Math.max(1,...cats.map(x=>x[1]));
 const hist=[];for(let k=5;k>=0;k--){const d=new Date(+mk.slice(0,4),+mk.slice(5,7)-1-k,1);const m=mKey(d);hist.push({m,l:AR_MONTHS[d.getMonth()],...hhMonth(pc,m)})}const hmax=Math.max(1,...hist.map(h=>Math.max(h.spent,h.bud)));
 const shift=n=>{const d=new Date(+mk.slice(0,4),+mk.slice(5,7)-1+n,1);return `#/household?id=${pc.id}&m=${mKey(d)}`};const ccol=c.bud&&c.spent>c.bud?'var(--bad)':c.pct>85?'var(--warn)':'var(--ok)';
 return{title:'مصروف البيت',back:true,tab:'exp',html:`${H.length>1?`<div class="chips scroll">${H.map(p=>`<button class="chip ${p.id===pc.id?'on':''}" data-act="open" data-h="#/household?id=${p.id}">${esc(p.name)}</button>`).join('')}</div>`:''}
 <div class="card"><div class="hdr"><div class="row" style="align-items:center;gap:6px"><a class="btn sm" href="${shift(-1)}" title="الشهر السابق">${I('chevron-right')}</a><h3 style="margin:0">${AR_MONTHS[+mk.slice(5,7)-1]} ${mk.slice(0,4)}</h3>${cur?'':`<a class="btn sm" href="${shift(1)}" title="الشهر التالي">${I('chevron-left')}</a>`}</div>
 <button class="btn pri" data-act="hhAdd" data-id="${pc.id}">${I('plus')} مصروف جديد</button></div>
 <div class="grid"><div class="stat"><div class="l">${c.bud?'المتبقي من الميزانية':'مصروف الشهر'}</div><div class="v" style="color:${c.bud?ccol:'var(--ink)'}">${M(c.bud?c.left:c.spent)}</div>${c.bud?`<div class="small muted">صُرف ${fmt(c.spent)} من ${fmt(c.bud)}</div>`:''}</div>
 ${cur&&c.bud?`<div class="stat"><div class="l">المتاح يومياً لبقية الشهر</div><div class="v">${M(Math.max(0,r3(c.left/dLeft)))}</div><div class="small muted">${dLeft} يوم متبقٍ</div></div>`:''}
 <div class="stat"><div class="l">النقد المتبقي في ${esc(pc.name)}</div><div class="v" style="color:${bal.remaining<0?'var(--bad)':'var(--ink)'}">${M(bal.remaining)}</div><div class="small muted">المُسلَّم ${fmt(bal.funded)} · المصروف ${fmt(bal.used)}</div></div>
 <div class="stat"><div class="l">عدد المصروفات</div><div class="v">${c.L.length}</div></div></div>
 ${c.bud?`<div class="bar"><i style="width:${Math.min(100,c.pct)}%;background:${ccol}"></i></div>`:''}
 ${adm?`<div class="btns"><button class="btn sm" data-act="topup" data-id="${pc.id}">${I('banknote')} تعبئة</button><button class="btn sm" data-act="hhEdit" data-id="${pc.id}">${I('pencil')} الميزانية والإعدادات</button></div>`:''}</div>
 <div class="dgrid2"><div class="card"><h3>حسب الفئة</h3>${cats.length?cats.map(([k,v])=>`<div class="kb" style="grid-template-columns:120px 1fr 80px;margin-bottom:8px"><span>${I((HH_CATS.find(x=>x[0]===k)||[0,'tag'])[1])} ${esc(k)}</span><div class="bar"><i class="g" style="width:${v/cmax*100}%"></i></div><b>${fmt(v)}</b></div>`).join(''):'<div class="small muted">لا مصروفات هذا الشهر.</div>'}</div>
 <div class="card"><h3>آخر 6 أشهر</h3>${hist.map(h=>`<div class="kb" style="grid-template-columns:70px 1fr 80px;margin-bottom:8px"><span>${h.l}</span><div class="bar" style="position:relative"><i style="width:${h.spent/hmax*100}%;background:${h.bud&&h.spent>h.bud?'var(--bad)':'var(--pri)'}"></i>${h.bud?`<span class="hhmark" style="inset-inline-start:${h.bud/hmax*100}%"></span>`:''}</div><b>${fmt(h.spent)}</b></div>`).join('')}${hist.some(h=>h.bud)?'<div class="small muted">الخط العمودي: الميزانية الشهرية</div>':''}</div></div>
 <div class="card"><h3>مصروفات الشهر</h3>${c.L.length?[...c.L].sort((a,b)=>(b.date||'').localeCompare(a.date||'')||(b.createdAt||'').localeCompare(a.createdAt||'')).map(i=>`<div class="li" data-act="open" data-h="#/inv/${i.id}"><div class="thumb">${I((HH_CATS.find(x=>x[0]===i.category)||[0,'tag'])[1])}</div><div class="grow"><div class="t">${esc(i.vendorName||i.category||'مصروف')}</div><div class="small muted"><span class="nw">${esc(i.date)}</span>${i.category?' · '+esc(i.category):''}${i.createdBy?' · أضافه '+esc(i.createdBy):''}${i.notes?' · '+esc(i.notes):''}</div></div><b>${M(loc(i))}</b></div>`).join(''):'<div class="small muted">لم يُسجَّل شيء بعد. اضغط «مصروف جديد».</div>'}</div>`}}
function hhModal(pc){openModal(`<h3>${pc?'إعدادات '+esc(pc.name):'إنشاء مصروف البيت'}</h3><div class="fg">
 <label class="f"><span>الاسم</span><input id="hh_name" value="${esc(pc?pc.name:'مصروف البيت')}"></label>
 <label class="f"><span>الميزانية الشهرية</span><input id="hh_bud" inputmode="decimal" value="${esc(pc?pc.monthlyBudget??'':'')}" placeholder="مثال: 300"></label>
 <label class="f"><span>بعهدة (من يصرف)</span><input id="hh_holder" value="${esc(pc?pc.holderName:'')}" placeholder="مثال: مريم"></label>
 ${pc?'':`<label class="f"><span>المبلغ المسلَّم الآن</span><input id="hh_amt" inputmode="decimal" placeholder="اختياري"></label>${accSel('hh_acc',undefined,'bank_transfer','من حساب')}`}</div>
 <div class="small muted">كل مصروف يُخصم من النقد المسلَّم، والتعبئة تُخصم من حسابك المختار. أضف زوجتك من الإعدادات ← مستخدمو الحساب بصلاحية «العائلة».</div>
 <div class="btns"><button class="btn pri" data-act="hhSave" data-id="${pc?pc.id:''}">حفظ</button><button class="btn" data-act="close">إلغاء</button></div>`)}
function hhAddModal(pc){window._repImg=null;const vs=[...new Set(pcCalc(pc).invs.map(i=>i.vendorName).filter(Boolean))].slice(0,40);openModal(`<h3>مصروف جديد: ${esc(pc.name)}</h3>
 <div class="chips" id="hh_cats" style="margin-bottom:8px">${HH_CATS.map(([k,ic],i)=>`<button type="button" class="chip ${i===0?'on':''}" data-act="hhCat" data-v="${k}">${I(ic)} ${k}</button>`).join('')}</div>
 <div class="fg"><label class="f"><span>المبلغ *</span><input id="hh_amt" inputmode="decimal" autofocus></label><label class="f"><span>التاريخ</span><input type="date" id="hh_date" value="${today()}"></label>
 <label class="f"><span>المحل (اختياري)</span><input id="hh_vendor" list="dl_hhv"><datalist id="dl_hhv">${vs.map(v=>`<option value="${esc(v)}">`).join('')}</datalist></label><label class="f"><span>ملاحظة</span><input id="hh_note"></label></div>
 <div class="row" style="align-items:center"><div id="rpImg" class="thumb">${I('receipt-text')}</div><label class="btn">صورة الفاتورة<input type="file" accept="image/*" id="rp_file" hidden></label></div>
 <div class="btns"><button class="btn pri" data-act="hhAddSave" data-id="${pc.id}">حفظ</button><button class="btn" data-act="close">إلغاء</button></div>`);setTimeout(()=>{const e=$('#hh_amt');if(e)e.focus()},80)}

/* ================= الرئيسية للعضو محدود الصلاحية ================= */
function vHomeLim(){const u=USER||{};const mk=today().slice(0,7);const att=smartAlerts().sort((a,b)=>a.d-b.d).slice(0,6);const H=lvl('pettyCash')?hhList():[];
 const bm=lvl('recurring')?billMonthStats(mk):null;const st=lvl('tuition')&&!S.settings.hideStudy?live('tuition').map(t=>({t,c:stCalc(t)})).filter(x=>x.c.next).sort((a,b)=>a.c.next.dueDate.localeCompare(b.c.next.dueDate)).slice(0,4):[];
 return{title:'فواتيري',tab:'home',html:`<div class="pagehead"><div><h2 class="ph-title">${greet()}، ${esc(u.displayName||'')}</h2><div class="ph-sub">${esc(u.wsName||'')}</div></div></div>
 ${H.map(pc=>{const c=hhMonth(pc,mk);return `<div class="card"><div class="hdr"><h3>${I('shopping-basket')} ${esc(pc.name)}</h3><button class="btn pri" data-act="hhAdd" data-id="${pc.id}">${I('plus')} مصروف جديد</button></div>
 <div class="grid"><div class="stat" data-act="open" data-h="#/household?id=${pc.id}" style="cursor:pointer"><div class="l">${c.bud?'المتبقي هذا الشهر':'مصروف هذا الشهر'}</div><div class="v" style="color:${c.bud&&c.left<0?'var(--bad)':'var(--ink)'}">${M(c.bud?c.left:c.spent)}</div>${c.bud?`<div class="small muted">من ${fmt(c.bud)}</div>`:''}</div><div class="stat"><div class="l">النقد المتبقي</div><div class="v">${M(pcCalc(pc).remaining)}</div></div></div>
 ${c.bud?`<div class="bar"><i class="${c.pct>100?'r':c.pct>85?'o':'g'}" style="width:${Math.min(100,c.pct)}%"></i></div>`:''}</div>`}).join('')}
 ${att.length?`<div class="card"><h3>${I('bell')} يحتاج انتباهك</h3>${att.map(a=>`<div class="li" data-act="open" data-h="${a.h}"><div class="thumb">${I(a.ic)}</div><div class="grow"><div class="t">${a.t}</div><div class="small muted">${a.s||''}</div></div>${a.chip?`<span class="badge ${a.cls==='r'?'bad':a.cls==='o'?'warn':'gray'}">${a.chip}</span>`:''}</div>`).join('')}</div>`:''}
 ${bm&&bm.rows.length?`<div class="card" data-act="open" data-h="#/bills" style="cursor:pointer"><h3>${I('calendar-check')} الفواتير الشهرية</h3><div class="small">${bm.paid.length} مدفوعة من ${bm.rows.length}${bm.late.length?` · <b style="color:var(--bad)">${bm.late.length} متأخرة</b>`:''} · المتبقي ${M(bm.openAmt)}</div></div>`:''}
 ${st.length?`<div class="card"><h3>${I('graduation-cap')} الأقساط الدراسية القادمة</h3>${st.map(x=>`<div class="li" data-act="open" data-h="#/studyone/${x.t.id}"><div class="thumb">${I('graduation-cap')}</div><div class="grow"><div class="t">${esc(x.t.person||'')} · ${esc(x.t.institution||'')}</div><div class="small muted nw">${esc(x.c.next.dueDate)}</div></div><b>${M(x.c.next.left)}</b></div>`).join('')}</div>`:''}
 ${!H.length&&!att.length&&!(bm&&bm.rows.length)&&!st.length?`<div class="card empty"><div class="emptyic">${I('check')}</div><h3>لا شيء يحتاج انتباهك</h3></div>`:''}
 <div class="small muted" style="text-align:center">حسابك بصلاحية «${permLabel(PERMS())}»، يحددها مدير الحساب.</div>`}}
"""
rep("\n/* ================= الرسوم الدراسية ================= */", MOD + "\n/* ================= الرسوم الدراسية ================= */")

# ---------- إدارة الأعضاء ----------
rep("""<div class="small muted"><bdi dir="ltr">@${esc(m.username)}</bdi> · ${m.role==='admin'?'مدير':'مستخدم'}${m.lastSeen""",
    """<div class="small muted"><bdi dir="ltr">@${esc(m.username)}</bdi> · ${m.role==='admin'?'مدير':permLabel(m.perms)}${m.lastSeen""")
rep("""${m.id===USER.id||adm?`<button class="btn sm" data-act="userPw\"""",
    """${adm&&m.role!=='admin'?`<button class="btn sm" data-act="permEdit" data-id="${m.id}">${I('shield')} الصلاحيات</button>`:''}${m.id===USER.id||adm?`<button class="btn sm" data-act="userPw\"""")
rep("""  <div class="small muted">كل مستخدمي الحساب يرون البيانات نفسها، ويدخلون من أي جهاز بأسمائهم وكلمات مرورهم.</div>`}""",
    """  <div class="small muted">كل عضو يدخل من أي جهاز باسمه وكلمة مروره. الصلاحيات تُفرض من السحابة، فالأقسام المحجوبة لا تصل إلى جهاز العضو أصلاً.</div>${adm?`<div class="btns"><button class="btn sm" data-act="memberNotify">${I('bell')} إشعاري عندما يضيف عضو مصروفاً: ${S.settings.memberNotify!==false?'مفعّل':'متوقف'}</button></div>`:''}`;window._members=ms}""")
_k=s.index("function userModal(id,name)");_o="""<label class="f"><span>الصلاحية</span><select id="um_role">${opts({user:'مستخدم',admin:'مدير'},'user')}</select></label>""";_j=s.index(_o,_k);s=s[:_j]+"""<label class="f"><span>الصلاحية</span><select id="um_role">${opts({family:'العائلة: مصروف البيت والفواتير الشهرية والدراسة',viewer:'مشاهد فقط',entry:'مُدخل فواتير',full:'كاملة',admin:'مدير'},'family')}</select></label>"""+s[_j+len(_o):]
if 0:rep("",
    """<label class="f"><span>الصلاحية</span><select id="um_role">${opts({family:'العائلة: مصروف البيت والفواتير الشهرية والدراسة',viewer:'مشاهد فقط',entry:'مُدخل فواتير',full:'كاملة',admin:'مدير'},'family')}</select></label>""")
rep("p_display:$('#um_name').value,p_role:$('#um_role').value});",
    "p_display:$('#um_name').value,p_role:$('#um_role').value==='admin'?'admin':'user',p_perms:permNorm(permTpl($('#um_role').value))});")

ACTS = r""" permEdit:el=>{const m=(window._members||[]).find(x=>x.id===el.dataset.id);if(m)permModal(m)},
 permTpl:el=>{window._PM.p=permNorm(permTpl(el.dataset.v));permRender()},
 permSave:async()=>{const p=permRead();try{await rpc('fw_set_perms',{p_token:cloudTok(),p_user:window._PM.id,p_perms:p});closeModal();toast('حُفظت الصلاحيات، وتُطبَّق على أجهزته عند المزامنة التالية');loadMembers()}catch(e){toast(''+e.message)}},
 memberNotify:async()=>{S.settings.memberNotify=S.settings.memberNotify===false;await saveSettings();loadMembers()},
 hhNew:()=>hhModal(null),hhEdit:el=>hhModal(byId('pettyCash',el.dataset.id)),hhAdd:el=>hhAddModal(byId('pettyCash',el.dataset.id)),
 hhCat:el=>{$$('#hh_cats .chip').forEach(c=>c.classList.toggle('on',c===el))},
 hhSave:async el=>{const name=$('#hh_name').value.trim()||'مصروف البيت';const pc=el.dataset.id?clone(byId('pettyCash',el.dataset.id)):{id:uid('pc'),topups:[],household:true};
  Object.assign(pc,{name,household:true,monthlyBudget:$('#hh_bud').value.trim()===''?'':r3(num($('#hh_bud').value)),holderName:$('#hh_holder').value.trim()});
  if(!el.dataset.id){const a=r3(num($('#hh_amt').value));if(a>0)pc.topups.push({id:uid('top'),date:today(),amount:a,notes:'تسليم مبدئي',accountId:($('#hh_acc')&&$('#hh_acc').value)||null})}
  await commit('pettyCash',pc,'تم الحفظ');closeModal();location.hash='#/household?id='+pc.id;rerender()},
 hhAddSave:async el=>{const pc=byId('pettyCash',el.dataset.id);const amt=r3(num($('#hh_amt').value));if(!(amt>0))return toast('أدخل المبلغ');const cat=($('#hh_cats .chip.on')||{}).dataset?.v||'أخرى';
  const id=uid('inv');const atts=[];if(window._repImg){const fn=`${id}_1.jpg`;await persistImage(fn,window._repImg);atts.push({id:uid('att'),type:'invoice_image',fileName:fn})}
  const vn=$('#hh_vendor').value.trim();const v=vn?live('vendors').find(x=>norm(x.name)===norm(vn)):null;
  await commit('invoices',{id,vendorId:v?v.id:null,vendorName:vn,category:cat,invoiceNumber:'',date:$('#hh_date').value||today(),totalAmount:amt,subtotalAmount:null,taxAmount:null,currency:S.settings.currency,exchangeRate:1,paymentMethod:'cash',status:'paid',needsReview:false,
   tags:['مصروف البيت'],pettyCashId:pc.id,accountId:null,allocations:[],items:[],warranty:{hasWarranty:false},attachments:atts,notes:$('#hh_note').value.trim()},`سُجّل ${mt(amt)} على ${pc.name}`);closeModal();rerender()},
 propNew:()=>propModal(),"""
rep(" propNew:()=>propModal(),", ACTS)

CSS = r"""
/* ===== الصلاحيات ومصروف البيت ===== */
.lim-noinc a[data-tab=inc],.lim-nomoney a[data-tab=money]{display:none!important}
.pmbox{display:flex;flex-direction:column;gap:4px;max-height:150px;overflow:auto;border:1px solid var(--line);border-radius:10px;padding:6px 8px}
.pmt select{min-width:140px}
.hhmark{position:absolute;top:-3px;bottom:-3px;width:2px;background:var(--ink);opacity:.55}
"""
i = s.index('</style>'); s = s[:i] + CSS + s[i:]
open(P, 'w', encoding='utf8').write(s)
print('ok perms')

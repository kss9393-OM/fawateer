/* ================= واجهة سطح المكتب (وندوز) ================= */
/* تنقل جانبي يميني (RTL) بدل الشريط السفلي، وشريط أوامر، وجداول كثيفة قابلة للفرز، وقوائم سياقية، واختصارات لوحة مفاتيح.
   تُفعَّل تلقائياً في برنامج وندوز وفي أي نافذة عرضها 1100 بكسل فأكثر، وتنطوي القائمة تلقائياً في النوافذ الضيقة. */
const isDesk=()=>document.body.classList.contains('desk');
const NAV=[['home','home','🏠','الرئيسية','1'],['projects','projects,project','📁','المشاريع','2'],['archive','archive,inv,invform','🔎','الأرشيف والفواتير','3'],['debts','debts,debt,debtform','🤲','الديون المستحقة لي','4'],
 ['vendors','vendors','🤝','الجهات والعُهد','5'],['analytics','analytics','📊','التحليلات','6'],['devices','devices','☁️','المزامنة والأجهزة','7'],['backup','backup,trash','📦','النسخ والتصدير','8'],['settings','settings,more','⚙️','الإعدادات','9']];
function deskLayout(){const want=PLAT==='desktop'||innerWidth>=1100;document.body.classList.toggle('desk',want);
 document.body.classList.toggle('navc',want&&(S.settings.navCollapsed||innerWidth<1180))}
function buildSideNav(){const el=$('#sidenav');if(!el)return;
 el.innerHTML=`<div class="sn-head"><span class="sn-logo">🧾</span><b class="sn-l">فواتيري</b><button class="sn-tog" data-act="navToggle" title="طي القائمة (Ctrl+B)">☰</button></div>
 <nav class="sn">${NAV.map(([h,r,i,t,k])=>`<a href="#/${h==='home'?'':h}" data-r="${r}" title="${t} (Alt+${k})"><span class="sn-i">${i}</span><span class="sn-l">${t}</span><span class="sn-k sn-l">Alt+${k}</span></a>`).join('')}</nav>
 <div class="sn-foot" id="snFoot"></div>`;updSideNav()}
function updSideNav(){const r=parseHash().parts[0]||'home';$$('#sidenav .sn a').forEach(a=>a.classList.toggle('on',a.dataset.r.split(',').includes(r)));
 const f=$('#snFoot');if(f&&USER){const d=dirtyCount();f.innerHTML=`<a href="#/devices" class="sn-user" title="المزامنة والأجهزة"><span class="sn-i">${USER.role==='admin'?'👑':'👤'}</span><span class="sn-l"><b>${esc(USER.displayName)}</b><small>${CLOUD_STATE.s==='offline'?'📴 غير متصل':d?`⏳ ${d} بانتظار المزامنة`:'☁️ متزامن'}</small></span></a>`}}
function cmdBarHTML(){return `<div class="cmdbar"><button class="btn sm pri" data-act="open" data-h="#/invform/new" title="Ctrl+N">＋ فاتورة جديدة</button>
 <button class="btn sm" data-act="open" data-h="#/invform/new?mode=quick" title="Ctrl+Shift+N">⚡ إدخال سريع</button><button class="btn sm" data-act="open" data-h="#/debtform/new" title="Ctrl+D">🤲 دين جديد</button>
 <label class="cmd-search"><span>🔎</span><input id="cmdQ" placeholder="بحث في الفواتير والديون… (Ctrl+F)"></label>
 <button class="btn sm" data-act="syncNow" title="F5">🔄 مزامنة</button><button class="btn sm ghost" data-act="shortcuts" title="F1">⌨️</button></div>`}
/* ---------- القائمة السياقية (زر الفأرة الأيمن) ---------- */
function ctxItems(t,id){const it=[];
 if(t==='inv'){const inv=byId('invoices',id);if(!inv)return it;const lk=invLock(inv);it.push(['📄 فتح',()=>go('#/inv/'+id)]);if(!lk)it.push(['✏️ تعديل',()=>go('#/invform/'+id)]);
  if(needsRev(inv)&&!lk)it.push(['✅ تمت المراجعة',()=>ACT.markReviewed({dataset:{id}})]);it.push(['🖨️ طباعة PDF',()=>ACT.reportInv({dataset:{id}})]);if(!lk)it.push(['-'],['🗑️ حذف',()=>ACT.delInv({dataset:{id}}),'danger'])}
 if(t==='proj'){const p=byId('projects',id);if(!p)return it;it.push(['📂 فتح',()=>go('#/project/'+id)],['🧾 فواتير المشروع',()=>go('#/archive?p='+id)],['＋ فاتورة للمشروع',()=>go('#/invform/new?p='+id)]);
  if(!p.isLocked)it.push(['✏️ تعديل',()=>ACT.editProject({dataset:{id}})]);it.push([p.isPinned?'📍 إلغاء التثبيت':'📌 تثبيت',()=>ACT.togglePin({dataset:{c:'projects',id}})],['🖨️ تقرير PDF',()=>ACT.reportProject({dataset:{id}})])}
 if(t==='debt'){const r=byId('receivables',id);if(!r)return it;it.push(['📄 فتح',()=>go('#/debt/'+id)]);if(recCalc(r).open)it.push(['💵 تسجيل دفعة',()=>ACT.repay({dataset:{id}})]);it.push(['📄 كشف حساب',()=>ACT.statement({dataset:{id}})],['✏️ تعديل',()=>go('#/debtform/'+id)])}
 return it}
function showCtx(x,y,items){hideCtx();if(!items.length)return;const m=document.createElement('div');m.id='ctxMenu';m.className='ctx';m.setAttribute('role','menu');
 m.innerHTML=items.map((it,i)=>it[0]==='-'?'<hr>':`<button role="menuitem" data-i="${i}" class="${it[2]||''}">${esc(it[0])}</button>`).join('');document.body.appendChild(m);
 const w=m.offsetWidth,h=m.offsetHeight;m.style.left=Math.max(6,Math.min(x-w,innerWidth-w-6))+'px';m.style.top=Math.max(6,Math.min(y,innerHeight-h-6))+'px';
 m.onclick=e=>{const b=e.target.closest('button');if(!b)return;hideCtx();items[+b.dataset.i][1]()};m.querySelector('button')?.focus()}
function hideCtx(){$('#ctxMenu')?.remove()}
document.addEventListener('contextmenu',e=>{const el=e.target.closest('[data-ctx]');if(!el||e.target.closest('input,textarea'))return;e.preventDefault();const [t,id]=el.dataset.ctx.split(':');showCtx(e.clientX,e.clientY,ctxItems(t,id))});
document.addEventListener('click',e=>{if(!e.target.closest('#ctxMenu'))hideCtx()},true);
window.addEventListener('blur',hideCtx);window.addEventListener('resize',()=>{hideCtx();const was=isDesk();deskLayout();if(was!==isDesk())render(true)});
/* ---------- جدول الأرشيف الكثيف مع الفرز ---------- */
let ASORT={k:'date',d:-1};
function invTable(list){const cols=[['date','التاريخ'],['vendor','المورد'],['where','المشروع / البند'],['pay','الدفع'],['status','الحالة'],['amt','المبلغ']];
 const val={date:i=>i.date||'',vendor:i=>i.vendorName||'',where:i=>invWhere(i),pay:i=>L.pay[i.paymentMethod]||'',status:i=>L.status[i.status]||'',amt:i=>loc(i)};
 const f=val[ASORT.k]||val.date;const rows=[...list].sort((a,b)=>{const x=f(a),y=f(b);return(typeof x==='number'?x-y:String(x).localeCompare(String(y),'ar'))*ASORT.d});
 return `<div class="scrollx"><table class="t dt"><thead><tr><th style="width:44px"></th>${cols.map(([k,t])=>`<th data-act="sortArch" data-k="${k}" class="${k==='amt'?'num':''}" tabindex="0">${t} ${ASORT.k===k?(ASORT.d>0?'▲':'▼'):''}</th>`).join('')}</tr></thead>
 <tbody>${rows.slice(0,500).map(i=>{const img=(i.attachments||[])[0];return `<tr data-act="open" data-h="#/inv/${i.id}" data-ctx="inv:${i.id}" tabindex="0"><td><div class="thumb xs" ${img?`data-thumb="${esc(img.fileName)}"`:''}>🧾</div></td>
 <td class="nw">${esc(i.date||'')}</td><td><b>${esc(i.vendorName||'—')}</b><div>${badges(i)}</div></td><td class="small">${esc(invWhere(i))}</td><td class="nw">${esc(L.pay[i.paymentMethod]||'')}</td><td class="small nw">${esc(L.status[i.status]||'')}</td>
 <td class="num nw"><b>${M(loc(i))}</b>${rate(i)!==1?`<div class="small muted">${fmt(i.totalAmount)} ${esc(i.currency)}</div>`:''}</td></tr>`}).join('')}</tbody></table></div>${rows.length>500?'<div class="small muted">تُعرض أول 500 نتيجة. ضيّق البحث لعرض البقية.</div>':''}`}
/* ---------- اختصارات لوحة المفاتيح ---------- */
function shortcutsModal(){const K=[['Ctrl+N','فاتورة جديدة'],['Ctrl+Shift+N','إدخال سريع'],['Ctrl+D','دين جديد'],['Ctrl+F','البحث في الأرشيف'],['Ctrl+S','حفظ النموذج المفتوح'],['Ctrl+P','طباعة / PDF للصفحة الحالية'],
 ['F5','مزامنة الآن'],['Ctrl+Z','التراجع عن آخر حذف أو تعديل'],['Alt+1 … Alt+9','التنقل بين الأقسام'],['Alt+←','رجوع'],['Ctrl+B','طي القائمة الجانبية أو إظهارها'],['Esc','إغلاق النافذة أو القائمة'],['زر الفأرة الأيمن','أوامر سريعة على الفاتورة أو المشروع أو الدين'],['F1','هذه القائمة']];
 openModal(`<h3>⌨️ اختصارات لوحة المفاتيح</h3><table class="t">${K.map(([k,t])=>`<tr><td class="nw"><kbd>${k}</kbd></td><td>${t}</td></tr>`).join('')}</table><div class="btns"><button class="btn" data-act="close">إغلاق</button></div>`)}
document.addEventListener('keydown',e=>{if(!USER||$('#auth').classList.contains('open')||$('#lock').classList.contains('open'))return;
 const k=e.key,ctl=e.ctrlKey||e.metaKey,inField=e.target.closest&&e.target.closest('input,textarea,select'),r=parseHash().parts[0]||'home';
 const stop=()=>{e.preventDefault();e.stopPropagation()};
 if(k==='Escape'){hideCtx();return}
 if(k==='F1'||(ctl&&k==='/')){stop();return shortcutsModal()}
 if(k==='F5'||(ctl&&k.toLowerCase()==='r')){stop();return syncNow()}
 if(ctl&&!e.shiftKey&&k.toLowerCase()==='n'){stop();return go('#/invform/new')}
 if(ctl&&e.shiftKey&&k.toLowerCase()==='n'){stop();return go('#/invform/new?mode=quick')}
 if(ctl&&k.toLowerCase()==='d'){stop();return go('#/debtform/new')}
 if(ctl&&k.toLowerCase()==='b'){stop();return ACT.navToggle()}
 if(ctl&&k.toLowerCase()==='f'){stop();const q=$('[data-af=q]');if(q)return q.focus();go('#/archive');return setTimeout(()=>$('[data-af=q]')?.focus(),80)}
 if(ctl&&k.toLowerCase()==='s'){stop();if($('#modal').classList.contains('open')){const b=$('#modalBody .btn.pri, #modalBody .btn.vio');return b&&b.click()}if(r==='invform')return saveInv();if(r==='debtform')return saveDebt();return}
 if(ctl&&k.toLowerCase()==='p'){stop();if($('#printArea').classList.contains('open'))return doPrint();const id=parseHash().parts[1];
  if(r==='project')return printReport(scopeData({kind:'project',p:id}));if(r==='inv')return ACT.reportInv({dataset:{id}});if(r==='debt')return printStatement(byId('receivables',id));if(r==='debts')return printDebts();return ACT.exListPdf()}
 if(ctl&&k.toLowerCase()==='z'&&!inField&&UNDO){stop();return $('#toastBtn').click()}
 if(e.altKey&&/^[1-9]$/.test(k)){stop();const n=NAV[+k-1];return go('#/'+(n[0]==='home'?'':n[0]))}
 if(e.altKey&&(k==='ArrowLeft'||k==='ArrowRight')&&!inField){stop();return history.back()}
 if(k==='Enter'&&e.target.matches&&e.target.matches('tr[data-act],div.li[data-act],.card[data-act]')){stop();e.target.click()}
});
document.addEventListener('keydown',e=>{if(e.target.id==='cmdQ'&&e.key==='Enter'){const q=e.target.value.trim();AF={...emptyAF(),q};go('#/archive?q='+encodeURIComponent(q));e.target.value=''}});

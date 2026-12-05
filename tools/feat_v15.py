#!/usr/bin/env python3
# حزمة ميزات 1.5: بنود المواد وأسعارها، المصروفات المتكررة، النسخ التلقائي، اتصال/واتساب، الوضع الليلي وحجم الخط
import sys
P = 'web/src.html'
s = open(P, encoding='utf8').read()

def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        sys.exit(f'expected {count} got {n}: {old[:90]!r}')
    s = s.replace(old, new)

# ---------- النموذج والتخزين ----------
rep("const COLLS=['projects','budgetItems','vendors','invoices','receivables','pettyCash','users'];",
    "const COLLS=['projects','budgetItems','vendors','invoices','receivables','pettyCash','recurring','users'];")
rep("'autoSync','lastSyncAt'];", "'autoSync','lastSyncAt','lastAutoBackupAt','autoBackupInfo','seqResetV15'];")
rep("const S={projects:[],budgetItems:[],vendors:[],invoices:[],receivables:[],pettyCash:[],users:[],syncLog:[],",
    "const S={projects:[],budgetItems:[],vendors:[],invoices:[],receivables:[],pettyCash:[],recurring:[],users:[],syncLog:[],")
rep("lastProjectId:'',customTemplates:[],lastFullExportAt:''}};",
    "lastProjectId:'',customTemplates:[],lastFullExportAt:'',theme:'auto',fontScale:1,autoBackup:'weekly',autoBackupKeep:8}};")
rep("indexedDB.open('fawateer_db',3)", "indexedDB.open('fawateer_db',4)")
rep("pettyCash:'العُهد النقدية',users:'المستخدمون'}", "pettyCash:'العُهد النقدية',recurring:'المصروفات المتكررة',users:'المستخدمون'}")
rep("pettyCash:F_?S.pettyCash:live('pettyCash').filter(p=>pcIds.has(p.id))}}",
    "pettyCash:F_?S.pettyCash:live('pettyCash').filter(p=>pcIds.has(p.id)),recurring:F_?S.recurring:[]}}")

# ---------- الموجّه ----------
rep("case 'trash':v=vTrash();break;default:v=vHome()}}",
    "case 'trash':v=vTrash();break;case 'prices':v=vPrices(q);break;case 'recurring':v=vRecurring();break;default:v=vHome()}}")

# ---------- بنود المواد في نموذج الفاتورة ----------
rep("allocations:[{projectId:pOk,budgetItemId:pOk&&q.i||'',amount:''}],warranty:",
    "items:[],allocations:[{projectId:pOk,budgetItemId:pOk&&q.i||'',amount:''}],warranty:")
rep("tagsText:tagsTxt(c.tags),pettyCashId:c.pettyCashId||'',",
    "tagsText:tagsTxt(c.tags),pettyCashId:c.pettyCashId||'',items:(c.items||[]).map(x=>({name:x.name||'',qty:x.qty??'',unit:x.unit||'',price:x.price??''})),")
rep(""" <div class="card"><div class="hdr"><h3>${quick?'المشروع والبند':'توزيع المبلغ على المشاريع والبنود'}</h3>""",
    """ ${quick?'':`<div class="card"><div class="hdr"><h3>بنود المواد والكميات</h3><button class="btn sm" data-act="addItem">${I('plus')} بند</button></div><div id="itemsBox">${itemsHTML()}</div></div>`}
 <div class="card"><div class="hdr"><h3>${quick?'المشروع والبند':'توزيع المبلغ على المشاريع والبنود'}</h3>""")
rep("after:()=>{updAllocSum();vendorSuggest(true);updLocEq();updHints()}}}",
    "after:()=>{updAllocSum();vendorSuggest(true);updLocEq();updHints();if(F.items)F.items.forEach((_,i)=>updItemRow(i))}}}")
rep("function curBoxHTML(){", r"""/* ---------- بنود المواد وتتبع أسعارها ---------- */
function itemNames(){return[...new Set(live('invoices').flatMap(i=>(i.items||[]).map(x=>x.name)).filter(Boolean))].sort((a,b)=>a.localeCompare(b,'ar'))}
function priceHist(name,exclId){const n=norm(name);if(!n)return[];const out=[];
 for(const inv of live('invoices'))if(inv.id!==exclId)for(const x of inv.items||[])if(norm(x.name)===n&&num(x.price)>0)out.push({date:inv.date||'',vendor:inv.vendorName||'',unit:x.unit||'',qty:num(x.qty)||1,price:r3(num(x.price)*rate(inv)),invId:inv.id});
 return out.sort((a,b)=>b.date.localeCompare(a.date))}
function itemsHTML(){if(!F.items||!F.items.length)return '<div class="small muted">اختياري: سجّل المواد بالكمية وسعر الوحدة، ليقارن البرنامج الأسعار بين الموردين ويحسب الكميات المستهلكة في كل مشروع.</div>';
 return `<datalist id="dl_items">${itemNames().map(n=>`<option value="${esc(n)}">`).join('')}</datalist><datalist id="dl_units">${['كيس','طن','متر','م²','م³','قطعة','كرتون','لتر','كغ','حبة','ساعة','يوم','رحلة'].map(u=>`<option value="${u}">`).join('')}</datalist>
 <div class="itgrid ithead small muted"><span>المادة</span><span>الكمية</span><span>الوحدة</span><span>سعر الوحدة</span><span>المجموع</span><span></span></div>
 ${F.items.map((x,i)=>`<div class="itrow"><div class="itgrid"><input data-it="${i}" data-k="name" list="dl_items" value="${esc(x.name)}" placeholder="مثال: أسمنت" aria-label="المادة">
 <input data-it="${i}" data-k="qty" inputmode="decimal" value="${esc(x.qty)}" placeholder="1" aria-label="الكمية"><input data-it="${i}" data-k="unit" list="dl_units" value="${esc(x.unit)}" placeholder="كيس" aria-label="الوحدة">
 <input data-it="${i}" data-k="price" inputmode="decimal" value="${esc(x.price)}" placeholder="0.000" aria-label="سعر الوحدة"><b class="ittot" id="it_t_${i}"></b>
 <button class="btn sm danger" data-act="rmItem" data-i="${i}" title="حذف البند">${I('x')}</button></div><div class="small" id="it_h_${i}"></div></div>`).join('')}
 <div class="sumline" id="itSum"></div>`}
function updItemRow(i){const x=F&&F.items&&F.items[i];if(!x)return;const t=$('#it_t_'+i),h=$('#it_h_'+i);const tot=r3(num(x.qty||1)*num(x.price));if(t)t.textContent=x.price!==''?fmt(tot):'';
 if(h){const ph=priceHist(x.name,F.id);if(!ph.length){h.innerHTML='';}else{const last=ph[0],cur0=r3(num(x.price)*(isForeign()?num(F.exchangeRate):1));const ch=cur0&&last.price?(cur0-last.price)/last.price*100:null;const best=ph.reduce((a,b)=>b.price<a.price?b:a);
  h.innerHTML=`<span class="muted">آخر سعر ${M(last.price)}${last.unit?' / '+esc(last.unit):''} من ${esc(last.vendor||'—')} (${esc(last.date)})</span>${ch!=null&&Math.abs(ch)>=0.5?` · <b style="color:${ch>0?'var(--bad)':'var(--ok)'}">${ch>0?'▲ أغلى':'▼ أرخص'} ${Math.abs(ch).toFixed(1)}%</b>`:''}${best!==last?` · <span class="muted">أقل سعر ${M(best.price)} من ${esc(best.vendor||'—')}</span>`:''}`}}
 updItemsSum()}
function itemsTotal(){return r3((F.items||[]).reduce((t,x)=>t+num(x.qty||1)*num(x.price),0))}
function updItemsSum(){const el=$('#itSum');if(!el||!F)return;const t=itemsTotal(),tot=r3(num(F.totalAmount));if(!t){el.innerHTML='';el.className='sumline';return}
 const diff=r3(tot-t);el.className='sumline'+(tot&&Math.abs(diff)>0.0005?' bad':'');
 el.innerHTML=`مجموع البنود ${fmt(t)} ${esc(F.currency)}${!tot?'':Math.abs(diff)<=0.0005?' · مطابق لإجمالي الفاتورة':` · الفرق عن الإجمالي ${fmt(diff)}`} ${Math.abs(diff)>0.0005?`<button class="btn sm" data-act="itemsToTotal">اعتماد كإجمالي</button>`:''}`}
function itemsCard(inv){const its=inv.items||[];if(!its.length)return '';const rt=rate(inv);
 return `<div class="card"><h3>بنود المواد (${its.length})</h3><div class="scrollx"><table class="t"><tr><th>المادة</th><th>الكمية</th><th>سعر الوحدة</th><th>المجموع</th><th>مقارنة بالشراء السابق</th></tr>
 ${its.map(x=>{const p=r3(num(x.price)*rt);const prev=priceHist(x.name,inv.id).filter(h=>h.date<=(inv.date||''))[0];const ch=prev&&prev.price?(p-prev.price)/prev.price*100:null;
  return `<tr><td><a href="#/prices?m=${encodeURIComponent(x.name)}">${esc(x.name)}</a></td><td>${fmt(num(x.qty)||1)} ${esc(x.unit||'')}</td><td>${fmt(num(x.price))}</td><td>${fmt(r3((num(x.qty)||1)*num(x.price)))}</td>
  <td>${ch==null?'<span class="muted">—</span>':Math.abs(ch)<0.5?'<span class="muted">نفس السعر</span>':`<b style="color:${ch>0?'var(--bad)':'var(--ok)'}">${ch>0?'▲':'▼'} ${Math.abs(ch).toFixed(1)}%</b> <span class="small muted">(${M(prev.price)} · ${esc(prev.vendor)})</span>`}</td></tr>`}).join('')}</table></div></div>`}
function vPrices(q){const m=q.m||'';const all={};
 for(const inv of live('invoices'))for(const x of inv.items||[]){const n=(x.name||'').trim();if(!n)continue;const k=norm(n);const e=all[k]||(all[k]={name:n,rows:[]});
  e.rows.push({date:inv.date||'',vendor:inv.vendorName||'—',unit:x.unit||'',qty:num(x.qty)||1,price:r3(num(x.price)*rate(inv)),inv,projs:[...new Set((inv.allocations||[]).map(a=>projName(a.projectId)))].join('، ')})}
 const mats=Object.values(all).map(e=>{e.rows.sort((a,b)=>b.date.localeCompare(a.date));const ps=e.rows.filter(r=>r.price>0);e.last=e.rows[0];e.min=ps.length?ps.reduce((a,b)=>b.price<a.price?b:a):null;e.max=ps.length?ps.reduce((a,b)=>b.price>a.price?b:a):null;
  e.qty=r3(e.rows.reduce((t,r)=>t+r.qty,0));e.spent=r3(e.rows.reduce((t,r)=>t+r.qty*r.price,0));e.avg=e.qty?r3(e.spent/e.qty):0;return e}).sort((a,b)=>b.spent-a.spent);
 if(m){const e=all[norm(m)];if(!e)return{title:'أسعار المواد',back:true,tab:'more',html:'<div class="card empty">لا توجد مشتريات مسجلة لهذه المادة.</div>'};
  const byV={};for(const r of e.rows){const v=byV[r.vendor]||(byV[r.vendor]={vendor:r.vendor,n:0,qty:0,spent:0,last:r});v.n++;v.qty+=r.qty;v.spent+=r.qty*r.price}
  const vs=Object.values(byV).map(v=>({...v,avg:v.qty?v.spent/v.qty:0})).sort((a,b)=>a.avg-b.avg);
  return{title:e.name,back:true,tab:'more',html:`<div class="grid"><div class="stat"><div class="l">آخر سعر</div><div class="v">${M(e.last.price)}</div><div class="small muted">${esc(e.last.vendor)} · ${esc(e.last.date)}</div></div>
  <div class="stat"><div class="l">أقل سعر</div><div class="v" style="color:var(--ok)">${e.min?M(e.min.price):'—'}</div><div class="small muted">${e.min?esc(e.min.vendor):''}</div></div>
  <div class="stat"><div class="l">متوسط سعر الوحدة</div><div class="v">${M(e.avg)}</div></div><div class="stat"><div class="l">الكمية المشتراة</div><div class="v">${fmt(e.qty)} <span class="small">${esc(e.last.unit)}</span></div><div class="small muted">بإجمالي ${M(e.spent)}</div></div></div>
  ${vs.length>1?`<div class="card"><h3>مقارنة الموردين (الأرخص أولاً)</h3><div class="scrollx"><table class="t"><tr><th>المورد</th><th>متوسط سعر الوحدة</th><th>آخر سعر</th><th>مرات الشراء</th><th>الكمية</th></tr>${vs.map((v,i)=>`<tr><td>${esc(v.vendor)}${i===0?' <span class="badge ok">الأرخص</span>':''}</td><td>${M(r3(v.avg))}</td><td>${M(v.last.price)} <span class="small muted">${esc(v.last.date)}</span></td><td>${v.n}</td><td>${fmt(r3(v.qty))}</td></tr>`).join('')}</table></div></div>`:''}
  <div class="card"><h3>سجل المشتريات (${e.rows.length})</h3><div class="scrollx"><table class="t"><tr><th>التاريخ</th><th>المورد</th><th>المشروع</th><th>الكمية</th><th>سعر الوحدة</th><th>المجموع</th></tr>
  ${e.rows.map((r,i)=>{const nx=e.rows[i+1];const ch=nx&&nx.price?(r.price-nx.price)/nx.price*100:null;return `<tr data-act="open" data-h="#/inv/${r.inv.id}" style="cursor:pointer"><td>${esc(r.date)}</td><td>${esc(r.vendor)}</td><td>${esc(r.projs||'—')}</td><td>${fmt(r.qty)} ${esc(r.unit)}</td><td>${M(r.price)}${ch!=null&&Math.abs(ch)>=0.5?` <b style="color:${ch>0?'var(--bad)':'var(--ok)'}">${ch>0?'▲':'▼'}${Math.abs(ch).toFixed(1)}%</b>`:''}</td><td>${M(r3(r.qty*r.price))}</td></tr>`}).join('')}</table></div></div>`}}
 return{title:'أسعار المواد',back:true,tab:'more',html:`<div class="hint info small">تُبنى هذه الصفحة من «بنود المواد» داخل الفواتير. أضف البنود (الكمية × سعر الوحدة) في الوضع التفصيلي للفاتورة لتظهر المادة هنا.</div>
 ${mats.length?`<div class="card"><div class="row" style="margin-bottom:10px"><input id="mtq" placeholder="ابحث عن مادة…"></div><div class="scrollx"><table class="t" id="ptTbl"><tr><th>المادة</th><th>آخر سعر</th><th>أقل سعر (المورد)</th><th>أعلى سعر</th><th>الكمية</th><th>الإجمالي</th></tr>
 ${mats.map(e=>{const ch=e.rows[1]&&e.rows[1].price?(e.last.price-e.rows[1].price)/e.rows[1].price*100:null;return `<tr data-act="open" data-h="#/prices?m=${encodeURIComponent(e.name)}" data-n="${esc(norm(e.name))}" style="cursor:pointer"><td><b>${esc(e.name)}</b></td><td>${M(e.last.price)}${e.last.unit?' / '+esc(e.last.unit):''}${ch!=null&&Math.abs(ch)>=0.5?` <b style="color:${ch>0?'var(--bad)':'var(--ok)'}">${ch>0?'▲':'▼'}${Math.abs(ch).toFixed(0)}%</b>`:''}</td><td>${e.min?M(e.min.price)+' <span class="small muted">'+esc(e.min.vendor)+'</span>':'—'}</td><td>${e.max?M(e.max.price):'—'}</td><td>${fmt(e.qty)}</td><td>${M(e.spent)}</td></tr>`}).join('')}</table></div></div>`
 :`<div class="card empty"><div class="emptyic">${I('tag')}</div><h3>لا توجد بنود مواد بعد</h3><p class="small">افتح أي فاتورة واضغط «تعديل»، ثم أضف بنود المواد من قسم «بنود المواد والكميات».</p></div>`}`}}
function renderMT(){const q=norm($('#mtq')?.value||'');$$('#ptTbl tr[data-n]').forEach(r=>r.hidden=!!q&&!r.dataset.n.includes(q))}

function curBoxHTML(){""")
rep("else if(t.id==='ptq')renderPT()});","else if(t.id==='ptq')renderPT();else if(t.id==='mtq')renderMT()});")

rep("  tags:parseTags(F.tagsText),pettyCashId:F.pettyCashId||null,allocations:al,",
    "  tags:parseTags(F.tagsText),pettyCashId:F.pettyCashId||null,allocations:al,items:(F.items||[]).filter(x=>String(x.name||'').trim()).map(x=>({name:String(x.name).trim(),qty:r3(num(x.qty))||1,unit:String(x.unit||'').trim(),price:r3(num(x.price))})),")
rep("""else if(t.dataset.al!=null&&F&&t.dataset.k==='amount'){F.allocations[+t.dataset.al].amount=t.value;updAllocSum()}""",
    """else if(t.dataset.al!=null&&F&&t.dataset.k==='amount'){F.allocations[+t.dataset.al].amount=t.value;updAllocSum()}
 else if(t.dataset.it!=null&&F){F.items[+t.dataset.it][t.dataset.k]=t.value;updItemRow(+t.dataset.it)}""")
rep("""if(k==='totalAmount'||k==='exchangeRate'){updAllocSum();updLocEq()}""",
    """if(k==='totalAmount'||k==='exchangeRate'){updAllocSum();updLocEq();updItemsSum()}""")
# البحث في الأرشيف يشمل أسماء المواد
rep("inv.warranty?.assetName,tagsTxt(inv.tags),", "inv.warranty?.assetName,tagsTxt(inv.tags),...(inv.items||[]).map(x=>x.name),")
# عرض البنود في تفاصيل الفاتورة + أزرار الدفع والتكرار
rep(""" <div class="card"><h3>التوزيع على المشاريع والبنود</h3>${(inv.allocations||[]).length?""",
    """ ${itemsCard(inv)}
 <div class="card"><h3>التوزيع على المشاريع والبنود</h3>${(inv.allocations||[]).length?""")
rep(""" ${needsRev(inv)&&!lr?`<button class="btn" data-act="markReviewed" data-id="${inv.id}">تمت المراجعة</button>`:''}""",
    """ ${needsRev(inv)&&!lr?`<button class="btn" data-act="markReviewed" data-id="${inv.id}">تمت المراجعة</button>`:''}
 ${inv.status==='commitment'&&!lr?`<button class="btn" data-act="markPaid" data-id="${inv.id}">${I('check')} تم الدفع</button>`:''}
 ${inv.recurringId?`<button class="btn" data-act="open" data-h="#/recurring">${I('refresh-cw')} مصروف متكرر</button>`:`<button class="btn" data-act="recFromInv" data-id="${inv.id}">${I('refresh-cw')} جعلها متكررة</button>`}""")

# ---------- الجهات: اتصال وواتساب ----------
rep("""<div class="btns"><button class="btn sm" data-act="open" data-h="#/archive?vendor=${v.id}">الفواتير</button>""",
    """<div class="btns"><button class="btn sm" data-act="open" data-h="#/archive?vendor=${v.id}">الفواتير</button>${contactBtns(v.phone,`السلام عليكم ${v.name}،\\n`)}""")
# ---------- الديون: اتصال وتذكير واتساب ----------
rep(""" <button class="btn" data-act="statement" data-id="${r.id}">كشف حساب</button>""",
    """ <button class="btn" data-act="statement" data-id="${r.id}">كشف حساب</button>${c.open?contactBtns(r.debtorPhone,reminderText(r,c),'تذكير واتساب'):contactBtns(r.debtorPhone,'')}""")
rep("function waLink(phone,text){", r"""function telLink(phone){let p=String(phone||'').replace(/[^\d+]/g,'');if(/^\d{8}$/.test(p))p='+968'+p;return 'tel:'+p}
function contactBtns(phone,text,waLabel='واتساب'){if(!String(phone||'').replace(/\D/g,''))return '';
 return `<a class="btn sm" href="${esc(telLink(phone))}" title="اتصال">${I('phone')} اتصال</a><a class="btn sm" href="${esc(waLink(phone,text||''))}" target="_blank" rel="noopener" title="فتح المحادثة في واتساب">${I('message-circle')} ${waLabel}</a>`}
function reminderText(r,c){return `السلام عليكم ${r.debtorName}،\nتذكير ودي ${c.nextDue?`بالقسط المستحق بتاريخ ${c.nextDue} بمبلغ ${mt(c.nextAmt)}`:`بالمبلغ المتبقي`}.\nالمتبقي من إجمالي المبلغ: ${mt(c.remaining)}.\nشاكر لك تعاونك.`}
function waLink(phone,text){""")

# ---------- المزيد والقائمة الجانبية ----------
rep("""['#/analytics','chart-column','التحليلات والمقارنات','مقارنة البنود، الصرف الشهري، الوسوم، تتبع الأسعار، والضرائب'],""",
    """['#/analytics','chart-column','التحليلات والمقارنات','مقارنة البنود، الصرف الشهري، الوسوم، تتبع الأسعار، والضرائب'],['#/prices','tag','أسعار المواد','آخر سعر وأرخص مورد والكميات المشتراة لكل مادة'],['#/recurring','refresh-cw','المصروفات المتكررة',`${live('recurring').filter(r=>r.active!==false).length} مصروف نشط · الإيجار والكهرباء والأقساط`],""")
rep("""['analytics','analytics','chart-column','التحليلات','6'],""",
    """['analytics','analytics,prices,recurring','chart-column','التحليلات والأسعار','6'],""")
rep("فواتيري 1.4 · بناء ${APP_BUILD}", "فواتيري 1.5 · بناء ${APP_BUILD}")

# ---------- لوحة التحكم: تنبيهات المتكرر والنسخ ----------
rep(""" if(rev.length)att.push({d:900,""",
    """ const recDue=invs.filter(i=>i.recurringId&&i.status==='commitment'&&(i.date||'')<=today());if(recDue.length)att.push({d:-1,ic:'refresh-cw',cls:'o',h:'#/archive?status=commitment&tag='+encodeURIComponent('متكرر'),t:`${recDue.length} مصروف متكرر بانتظار الدفع`,s:'سجّله «مدفوعاً» بعد السداد',chip:M(recDue.reduce((t,i)=>t+loc(i),0))});
 const bkAge=backupAgeDays();if(bkAge>=14&&invs.length)att.push({d:-2,ic:'hard-drive',cls:bkAge>=30?'r':'o',h:'#/backup',t:bkAge>=9999?'لم تُنشأ أي نسخة احتياطية بعد':`آخر نسخة احتياطية قبل ${bkAge} يوماً`,s:'الحساب السحابي المجاني لا يحفظ نسخاً احتياطية، فاحتفظ بنسخة على جهازك',chip:'نسخ'});
 if(rev.length)att.push({d:900,""")

# ---------- الإعدادات: المظهر والنسخ التلقائي ----------
rep("""<button class="btn pri" data-act="saveSettings">حفظ</button></div>
 <div class="card"><h3>العملات وأسعار الصرف الافتراضية</h3>""",
    """<button class="btn pri" data-act="saveSettings">حفظ</button></div>
 <div class="card"><h3>المظهر</h3><div class="fg"><div class="f"><span>السمة</span><div class="seg" style="margin:0">${[['auto','حسب النظام'],['light','فاتح'],['dark','داكن']].map(([k,t])=>`<button data-act="setTheme" data-v="${k}" class="${(s.theme||'auto')===k?'on':''}">${t}</button>`).join('')}</div></div>
 <div class="f"><span>حجم الخط</span><div class="seg" style="margin:0">${[[1,'عادي'],[1.1,'كبير'],[1.2,'أكبر']].map(([k,t])=>`<button data-act="setFont" data-v="${k}" class="${num(s.fontScale||1)===k?'on':''}">${t}</button>`).join('')}</div></div></div></div>
 ${autoBackupCard()}
 <div class="card"><h3>العملات وأسعار الصرف الافتراضية</h3>""")

open(P, 'w', encoding='utf8').write(s)
print('ok part1')

# ================= الجزء الثاني =================
s = open(P, encoding='utf8').read()

MODS = r"""
/* ================= المصروفات المتكررة ================= */
const FREQ={monthly:['شهرياً',1],quarterly:['كل 3 أشهر',3],semi:['كل 6 أشهر',6],yearly:['سنوياً',12]};
const freqOf=r=>FREQ[r.frequency]||FREQ.monthly;
function vRecurring(){const list=live('recurring').sort((a,b)=>((a.active===false)-(b.active===false))||(a.nextDate||'').localeCompare(b.nextDate||''));
 const act=list.filter(r=>r.active!==false);const monthly=act.reduce((t,r)=>t+num(r.amount)/freqOf(r)[1],0);
 return{title:'المصروفات المتكررة',back:true,tab:'more',html:`<div class="hint info small">في موعد كل مصروف تُنشأ فاتورة بحالة «التزام غير مفوتر» ويظهر تنبيه في لوحة التحكم. بعد الدفع افتح الفاتورة واضغط «تم الدفع» لتدخل في المصروف الفعلي.</div>
 <div class="grid"><div class="stat"><div class="l">المصروفات النشطة</div><div class="v">${act.length}</div></div><div class="stat"><div class="l">المعدل الشهري</div><div class="v">${M(r3(monthly))}</div></div><div class="stat"><div class="l">المعدل السنوي</div><div class="v">${M(r3(monthly*12))}</div></div></div>
 <div class="btns" style="margin:0 0 12px"><button class="btn pri" data-act="newRec">${I('plus')} مصروف متكرر</button></div>
 ${list.length?`<div class="card">${list.map(r=>{const gen=live('invoices').filter(i=>i.recurringId===r.id);const unpaid=gen.filter(i=>i.status==='commitment').length;
  return `<div class="li" style="cursor:default"><div class="thumb">${I('refresh-cw')}</div><div class="grow"><div class="t">${esc(r.name)} ${r.active===false?'<span class="badge gray">متوقف</span>':''}</div>
  <div class="small muted">${M(num(r.amount))} · ${freqOf(r)[0]}${r.vendorName?' · '+esc(r.vendorName):''}${r.projectId?' · '+esc(projName(r.projectId)):''}</div>
  <div class="small">${r.active===false?'':`الموعد القادم: <b>${esc(r.nextDate||'—')}</b>`}${gen.length?` · <a href="#/archive?q=${encodeURIComponent(r.name)}">${gen.length} فاتورة</a>`:''}${unpaid?` · <span class="badge warn">${unpaid} بانتظار الدفع</span>`:''}</div></div>
  <div class="btns" style="margin:0"><button class="btn sm" data-act="editRec" data-id="${r.id}">تعديل</button><button class="btn sm" data-act="toggleRec" data-id="${r.id}">${r.active===false?'تفعيل':'إيقاف'}</button><button class="btn sm danger" data-act="delRec" data-id="${r.id}" title="حذف">${I('trash-2')}</button></div></div>`}).join('')}</div>`
 :`<div class="card empty"><div class="emptyic">${I('refresh-cw')}</div><h3>لا توجد مصروفات متكررة</h3><p class="small">أضف الإيجار أو الكهرباء أو الإنترنت أو قسطاً شهرياً، وسيذكّرك البرنامج بها في موعدها.</p></div>`}`}}
function recModal(r){r=r||{};openModal(`<h3>${r.id?'تعديل المصروف المتكرر':'مصروف متكرر جديد'}</h3>
 <label class="f"><span>الوصف *</span><input id="rc_name" value="${esc(r.name)}" placeholder="مثال: إيجار المكتب"></label>
 <div class="fg"><label class="f"><span>المبلغ (${esc(cur())}) *</span><input id="rc_amt" inputmode="decimal" value="${esc(r.amount??'')}"></label>
 <label class="f"><span>التكرار</span><select id="rc_freq">${opts(Object.fromEntries(Object.entries(FREQ).map(([k,v])=>[k,v[0]])),r.frequency||'monthly')}</select></label>
 <label class="f"><span>الموعد القادم *</span><input type="date" id="rc_next" value="${esc(r.nextDate||today())}"></label>
 <label class="f"><span>الجهة</span><input id="rc_vendor" list="dl_rcv" value="${esc(r.vendorName)}"><datalist id="dl_rcv">${live('vendors').map(v=>`<option value="${esc(v.name)}">`).join('')}</datalist></label>
 <label class="f"><span>التصنيف</span><input id="rc_cat" value="${esc(r.category)}"></label>
 <label class="f"><span>طريقة الدفع</span><select id="rc_pay">${opts(L.pay,r.paymentMethod||'bank_transfer')}</select></label>
 <label class="f"><span>المشروع</span><select id="rc_p">${projOpts(r.projectId||'','— بدون مشروع —',true)}</select></label>
 <label class="f"><span>البند</span><select id="rc_i" ${r.projectId?'':'disabled'}>${itemOpts(r.projectId||'',r.budgetItemId||'')}</select></label></div>
 <div class="btns"><button class="btn pri" data-act="saveRec" data-id="${esc(r.id||'')}">حفظ</button><button class="btn" data-act="close">إلغاء</button></div>`);setTimeout(()=>$('#rc_name').focus(),50)}
let RR=false;
async function runRecurring(){if(RR)return 0;RR=true;let n=0;try{const td=today();
 for(const r0 of live('recurring')){if(r0.active===false||!r0.nextDate)continue;const r={...r0};let g=0,changed=false;const step=freqOf(r)[1];
  while(r.nextDate<=td&&g++<36){const id='inv_r_'+r.id+'_'+r.nextDate.replace(/-/g,'');
   const al=r.projectId&&byId('projects',r.projectId)?[{projectId:r.projectId,budgetItemId:r.budgetItemId||null,amount:r3(num(r.amount))}]:[];
   if(!byIdAny('invoices',id)&&!lockReason(r.nextDate,al)){const v=r.vendorName?live('vendors').find(x=>norm(x.name)===norm(r.vendorName)):null;
    await save('invoices',{id,recurringId:r.id,vendorId:v?v.id:null,vendorName:r.vendorName||'',category:r.category||'',invoiceNumber:'',date:r.nextDate,totalAmount:r3(num(r.amount)),subtotalAmount:null,taxAmount:null,
     currency:S.settings.currency,exchangeRate:1,paymentMethod:r.paymentMethod||'bank_transfer',status:'commitment',needsReview:false,tags:['متكرر'],pettyCashId:null,allocations:al,warranty:{hasWarranty:false},attachments:[],notes:r.name});n++}
   r.nextDate=addMonths(r.nextDate,step);changed=true}
  if(changed)await save('recurring',r)}}
 catch(e){console.warn('recurring',e)}finally{RR=false}
 if(n){toast(`أُنشئ ${n} مصروف متكرر بانتظار الدفع`);if(USER&&!F&&!RF&&!$('#modal').classList.contains('open'))rerender()}return n}

/* ================= النسخ الاحتياطي التلقائي ================= */
function backupAgeDays(){const a=[S.settings.lastFullExportAt,S.settings.lastAutoBackupAt].filter(Boolean).sort().pop();return a?Math.floor((Date.now()-new Date(a))/864e5):99999}
function autoBackupCard(){const s=S.settings,i=s.autoBackupInfo;const where=PLAT==='desktop'?'مجلد «المستندات\\Fawateer Backups»':'مجلد «المستندات/Fawateer/Backups» في ذاكرة الهاتف';
 return `<div class="card" id="abCard"><h3>النسخ الاحتياطي التلقائي</h3>${PLAT==='browser'?'<div class="small muted">النسخ التلقائي متاح في برنامج وندوز وتطبيق الهاتف. في المتصفح استخدم صفحة «النسخ الاحتياطي والتصدير».</div>':`
 <div class="small muted" style="margin-top:-6px;margin-bottom:8px">ينشئ البرنامج ملف ZIP كاملاً بالصور وعارض الكمبيوتر في ${where}، ويحتفظ بآخر النسخ ويحذف الأقدم. هذه النسخة مستقلة عن السحابة، فتحميك إن تعطّل الحساب أو حُذفت بيانات بالخطأ.</div>
 <div class="fg"><label class="f"><span>التكرار</span><select id="st_ab">${opts({daily:'يومياً',weekly:'أسبوعياً',off:'متوقف'},s.autoBackup||'weekly')}</select></label>
 <label class="f"><span>عدد النسخ المحفوظة</span><select id="st_abk">${opts({'4':'4','8':'8','12':'12','30':'30'},String(s.autoBackupKeep||8))}</select></label></div>
 <div class="small">${i?`آخر نسخة: <b>${esc(dt16(i.at))}</b> · ${fsize(i.size||0)} · ${num(i.images)} صورة${i.where?` · <span class="muted">${esc(i.where)}</span>`:''}`:'لم تُنشأ نسخة تلقائية بعد'}</div>
 <div class="btns"><button class="btn pri" data-act="bkNow">${I('hard-drive')} نسخ الآن</button>${PLAT==='desktop'?`<button class="btn" data-act="bkOpen">${I('folder-open')} فتح المجلد</button>`:''}</div>`}</div>`}
async function mobileAutoBackup(blob,name){const Fs=CAP('Filesystem');const dir='Fawateer/Backups';const data=await blobToB64(blob);let where='المستندات/Fawateer/Backups',d='DOCUMENTS';
 try{await Fs.writeFile({path:dir+'/'+name,data,directory:d,recursive:true})}catch(e){d='DATA';where='داخل التطبيق';await Fs.writeFile({path:dir+'/'+name,data,directory:d,recursive:true})}
 try{const l=await Fs.readdir({path:dir,directory:d});const fl=(l.files||[]).map(f=>typeof f==='string'?f:f.name).filter(f=>/^fawateer_auto_.*\.zip$/.test(f)).sort();const k=Math.max(2,num(S.settings.autoBackupKeep)||8);
  for(const f of fl.slice(0,Math.max(0,fl.length-k)))await Fs.deleteFile({path:dir+'/'+f,directory:d})}catch(_){}
 return where}
let BK_RUN=false;
async function maybeAutoBackup(force){const s=S.settings;if(BK_RUN)return;
 if(!force){if(PLAT==='browser'||s.autoBackup==='off')return;const per=s.autoBackup==='daily'?1:7;if(s.lastAutoBackupAt&&(Date.now()-new Date(s.lastAutoBackupAt))/864e5<per-0.02)return;
  if(!live('invoices').length&&!live('projects').length&&!live('receivables').length)return}
 if(PLAT==='desktop'&&!(window.fawateerDesktop&&window.fawateerDesktop.bkSave)){if(force)toast('هذه الميزة تحتاج تحديث البرنامج نفسه إلى الإصدار 1.5 من «التحديثات» في الإعدادات');return}
 BK_RUN=true;try{if(force)toast('جارٍ إنشاء النسخة الاحتياطية…');const {blob,n}=await buildZip(scopeData('all'),{images:true,viewer:true});const name=`fawateer_auto_${stamp()}.zip`;let where;
  if(PLAT==='desktop'){const r=await window.fawateerDesktop.bkSave({name,b64:await blobToB64(blob),keep:num(s.autoBackupKeep)||8});where=r.dir}
  else if(PLAT==='mobile')where=await mobileAutoBackup(blob,name);
  else{dl(blob,name);where='التنزيلات'}
  s.lastAutoBackupAt=nowISO();s.autoBackupInfo={at:s.lastAutoBackupAt,where,size:blob.size,images:n};await saveSettings();await addLog('export',name,`نسخة احتياطية تلقائية · ${n} صورة`);
  if(force)toast('تم إنشاء النسخة الاحتياطية');const c=$('#abCard');if(c)c.outerHTML=autoBackupCard()}
 catch(e){console.warn('autobackup',e);if(force)toast('تعذر إنشاء النسخة: '+(e.message||e))}finally{BK_RUN=false}}

/* ================= المظهر ================= */
const DARK_MQ=window.matchMedia?matchMedia('(prefers-color-scheme: dark)'):null;
function applyTheme(){const s=S.settings;const dark=s.theme==='dark'||(s.theme!=='light'&&!!(DARK_MQ&&DARK_MQ.matches));const h=document.documentElement;h.classList.toggle('dark',dark);
 const z=num(s.fontScale||1);h.style.zoom=z&&z!==1?String(z):'';const m=document.querySelector('meta[name=theme-color]');if(m)m.content=dark?'#151b22':'#ffffff'}
if(DARK_MQ&&DARK_MQ.addEventListener)DARK_MQ.addEventListener('change',()=>{applyTheme();if(typeof rerender==='function'&&USER)rerender()});
async function bgJobs(){try{await runRecurring()}catch(_){}try{await maybeAutoBackup()}catch(_){}}

/* ================= الجهات والضمانات والعُهد ================= */"""
rep("\n/* ================= الجهات والضمانات والعُهد ================= */", MODS)

# ---------- معالجات الأوامر ----------
rep(" markReviewed:async el=>{", r""" addItem:()=>{F.items=F.items||[];F.items.push({name:'',qty:'',unit:'',price:''});$('#itemsBox').innerHTML=itemsHTML();F.items.forEach((_,i)=>updItemRow(i));const ins=$$('#itemsBox input[data-k=name]');if(ins.length)ins[ins.length-1].focus()},
 rmItem:el=>{F.items.splice(+el.dataset.i,1);$('#itemsBox').innerHTML=itemsHTML();F.items.forEach((_,i)=>updItemRow(i))},
 itemsToTotal:()=>{F.totalAmount=String(itemsTotal());const t=$('[data-f=totalAmount]');if(t)t.value=F.totalAmount;updAllocSum();updLocEq();updItemsSum();updHints()},
 markPaid:async el=>{const inv={...byId('invoices',el.dataset.id)};inv.status='paid';await commit('invoices',inv,'سُجّلت الفاتورة مدفوعة');rerender()},
 newRec:()=>recModal(),editRec:el=>recModal(byId('recurring',el.dataset.id)),
 recFromInv:el=>{const inv=byId('invoices',el.dataset.id);const a=(inv.allocations||[])[0]||{};recModal({name:inv.category||inv.vendorName||'',amount:loc(inv),vendorName:inv.vendorName,category:inv.category,paymentMethod:inv.paymentMethod,projectId:a.projectId,budgetItemId:a.budgetItemId,frequency:'monthly',nextDate:addMonths(inv.date||today(),1)})},
 saveRec:async el=>{const name=$('#rc_name').value.trim(),amt=r3(num($('#rc_amt').value)),next=$('#rc_next').value;if(!name||!(amt>0)||!next)return toast('أدخل الوصف والمبلغ والموعد القادم');
  const old=el.dataset.id?byId('recurring',el.dataset.id):null;
  const r={...(old||{id:uid('rcr'),active:true}),name,amount:amt,frequency:$('#rc_freq').value,nextDate:next,vendorName:$('#rc_vendor').value.trim(),category:$('#rc_cat').value.trim(),paymentMethod:$('#rc_pay').value,projectId:$('#rc_p').value||null,budgetItemId:$('#rc_i').value||null};
  await commit('recurring',r,'تم حفظ المصروف المتكرر');closeModal();await runRecurring();if(parseHash().parts[0]==='recurring')rerender();else go('#/recurring')},
 toggleRec:async el=>{const r={...byId('recurring',el.dataset.id)};r.active=r.active===false;if(r.active&&r.nextDate<today()&&!await ask(`الموعد القادم (${r.nextDate}) في الماضي، وسيُنشئ التفعيل فواتير للفترات الفائتة. متابعة؟`,{ok:'تفعيل'}))return;await commit('recurring',r,r.active?'تم تفعيل المصروف':'تم إيقاف المصروف');await runRecurring();rerender()},
 delRec:async el=>{if(!await ask('حذف هذا المصروف المتكرر؟ تبقى الفواتير التي أُنشئت سابقاً كما هي.',{ok:'حذف',danger:true}))return;await softDelete('recurring',el.dataset.id,'تم حذف المصروف المتكرر');rerender()},
 setTheme:async el=>{S.settings.theme=el.dataset.v;await saveSettings();applyTheme();rerender()},
 setFont:async el=>{S.settings.fontScale=num(el.dataset.v)||1;await saveSettings();applyTheme();rerender()},
 bkNow:()=>maybeAutoBackup(true),bkOpen:()=>window.fawateerDesktop&&window.fawateerDesktop.bkOpen&&window.fawateerDesktop.bkOpen(),
 markReviewed:async el=>{""")

rep("document.addEventListener('change',async e=>{const t=e.target;",
    """document.addEventListener('change',async e=>{const t=e.target;
 if(t.id==='rc_p'){const i=$('#rc_i');i.innerHTML=itemOpts(t.value,'');i.disabled=!t.value;return}
 if(t.id==='st_ab'||t.id==='st_abk'){S.settings.autoBackup=$('#st_ab').value;S.settings.autoBackupKeep=num($('#st_abk').value)||8;await saveSettings();toast('تم حفظ إعداد النسخ التلقائي');return}""")

# ---------- الإقلاع والمزامنة ----------
rep("(async()=>{await loadAll();deskLayout();", "(async()=>{await loadAll();applyTheme();deskLayout();")
rep(" render();maybeNotify();startCloud();",
    """ if(!S.settings.seqResetV15){S.settings.seqResetV15=1;S.settings.cloudSeq=0;await saveSettings()}
 render();maybeNotify();startCloud();setTimeout(()=>{if(!cloudTok())bgJobs();else setTimeout(()=>maybeAutoBackup(),20000)},4000);setInterval(bgJobs,30*60000);""")
rep("  setCloudState('ok');if(!silent)toast(ch?", "  setCloudState('ok');await runRecurring();if(!silent)toast(ch?")

# ---------- الأنماط ----------
CSS = r"""
/* ===== بنود المواد ===== */
.itgrid{display:grid;grid-template-columns:minmax(120px,2.2fr) minmax(56px,.8fr) minmax(56px,.8fr) minmax(72px,1fr) minmax(64px,.9fr) auto;gap:6px;align-items:center}
.itgrid input{min-width:0}.ithead{padding:0 2px 4px}.itrow{padding:6px 0;border-bottom:1px dashed var(--line)}.itrow:last-of-type{border-bottom:0}
.ittot{text-align:end;font-variant-numeric:tabular-nums;font-size:13.5px}.itrow>.small{margin-top:3px}
@media (max-width:640px){.ithead{display:none}.itgrid{grid-template-columns:1fr 1fr 1fr auto}.itgrid input[data-k=name]{grid-column:1/-1}.ittot{grid-column:1/3;text-align:start}}
/* ===== الوضع الداكن ===== */
html.dark{color-scheme:dark;--bg:#0f141a;--card:#171d24;--ink:#e4e7ec;--ink2:#c3c9d1;--muted:#8d97a5;--line:#29313b;--line2:#3a4450;--pri:#2aa597;--pri-h:#38b8a9;--pri2:#13322f;--ok:#41c08a;--warn:#f0a845;--bad:#f2785c;--debt:#9d86f0;--debt2:#221c3a}
html.dark body{background:var(--bg);color:var(--ink)}
html.dark .topbar,html.dark .statusline,html.dark .sn-user,html.dark .card,html.dark .panel,html.dark .kpi,html.dark .stat,html.dark #modalBody,html.dark .modal .box,html.dark .authcard{background:var(--card);color:var(--ink);border-color:var(--line)}
html.dark input,html.dark select,html.dark textarea{background:#0f141a;color:var(--ink);border-color:var(--line2)}
html.dark input::placeholder,html.dark textarea::placeholder{color:#6b7584}
html.dark .btn{background:#1d242c;color:var(--ink);border-color:var(--line2)}
html.dark .btn:hover{background:#252e38;border-color:#4a5562}
html.dark .btn.pri{background:var(--pri);border-color:var(--pri);color:#06201d}
html.dark .btn.vio{background:var(--debt);border-color:var(--debt);color:#140d2e}
html.dark .btn.danger{background:transparent;color:var(--bad);border-color:#5a2a22}html.dark .btn.danger:hover{background:#2a1612}
html.dark .badge{background:#222a33;color:var(--ink2)}
html.dark .badge.warn,html.dark .aic.o{background:#33240f;color:#f5b85c}
html.dark .badge.bad,html.dark .aic.r{background:#3a1712;color:#f59580}
html.dark .badge.ok{background:#0f2e22;color:#5fd3a0}
html.dark .badge.vio{background:#251d42;color:#c2b3fa}
html.dark .badge.gray,html.dark .thumb,html.dark .kpi .ico,html.dark .kpi .eye,html.dark .aic,html.dark .sn-tog:hover,html.dark .sn a:hover,html.dark .chip{background:#222a33;color:var(--ink2);border-color:var(--line2)}
html.dark .chip.on{background:var(--pri2);color:var(--pri);border-color:var(--pri)}
html.dark .hint.info{background:#10302c;border-color:#1d4a44;color:#8fdcd1}
html.dark .hint.warn{background:#2e2310;border-color:#5a4318;color:#f5c97a}
html.dark .hint.bad{background:#341611;border-color:#5f2a20;color:#f8a796}
html.dark .hint.vio{background:#221b3b;border-color:#3b2f66;color:#c2b3fa}
html.dark body.desk .sidenav{background:#131920}
html.dark .sn a.on{background:var(--pri2);color:var(--pri)}
html.dark .seg{background:#1f262e}html.dark .seg button{color:var(--ink2)}html.dark .seg button.on{background:#2c3540;color:var(--ink)}
html.dark #toast{background:#2c3540;color:#fff}
html.dark table.t th{background:#1b222a;color:var(--ink2)}html.dark table.t td{border-color:var(--line)}html.dark table.t tr:hover td{background:#1c232b}
html.dark .bar{background:#2a323c}
html.dark .li:hover,html.dark .ai:hover{background:#1c232b}
html.dark .tabs{background:var(--card);border-color:var(--line)}
html.dark #auth{background:var(--bg)}
html.dark .qr,html.dark .qrbox{background:#fff;padding:8px;border-radius:8px}
html.dark #printArea{--bg:#f4f6f8;--card:#fff;--ink:#1d2939;--ink2:#344054;--muted:#667085;--line:#e4e7ec;--line2:#d0d5dd;--pri:#0f766e;--pri2:#e8f4f2;--ok:#12855a;--warn:#b54708;--bad:#c4320a;--debt:#5b3cc4;--debt2:#f3f0fd;color:#1d2939}
html.dark #printArea .rp-bar{background:#0b0f14}
"""
last = s.index("</style>")
s = s[:last] + CSS + s[last:]

open(P, 'w', encoding='utf8').write(s)
print('ok part2')

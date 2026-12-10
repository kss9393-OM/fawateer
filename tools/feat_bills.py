#!/usr/bin/env python3
# الفواتير الشهرية: عرض كل فاتورة لكل شهر (مدفوعة / غير مدفوعة / قادمة)، مبالغ متغيرة، سجل سنوي، وتسجيل الدفع
import sys
P = 'web/src.html'
s = open(P, encoding='utf8').read()

def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        sys.exit(f'expected {count} got {n}: {old[:100]!r}')
    s = s.replace(old, new)

# ---------- الموجّه والتنقل ----------
rep("case 'recurring':v=vRecurring();break;", "case 'recurring':case 'bills':v=vBills(q);break;")
rep("""['rents','rents,rent','key-round','الإيجارات','5'],""",
    """['rents','rents,rent','key-round','الإيجارات','5'],['bills','bills,recurring','calendar-check','الفواتير الشهرية',''],""")
rep("""<a href="#/${h==='home'?'':h}" data-r="${r}" title="${t} (Alt+${k})"><span class="sn-i">${I(i)}</span><span class="sn-l">${t}</span><span class="sn-k sn-l">Alt+${k}</span></a>""",
    """<a href="#/${h==='home'?'':h}" data-r="${r}" title="${t}${k?` (Alt+${k})`:''}"><span class="sn-i">${I(i)}</span><span class="sn-l">${t}</span>${k?`<span class="sn-k sn-l">Alt+${k}</span>`:''}</a>""")
rep("if(e.altKey&&/^[0-9]$/.test(k)){stop();const n=NAV[k==='0'?9:+k-1];", "if(e.altKey&&/^[0-9]$/.test(k)){stop();const n=NAV.find(x=>x[4]===k);")
rep("""['analytics','analytics,prices,recurring','chart-column','التحليلات والأسعار','7'],""",
    """['analytics','analytics,prices','chart-column','التحليلات والأسعار','7'],""")
rep("""['#/recurring','refresh-cw','المصروفات المتكررة',`${live('recurring').filter(r=>r.active!==false).length} مصروف نشط · الإيجار والكهرباء والأقساط`],""",
    """['#/bills','calendar-check','الفواتير الشهرية',`${live('recurring').filter(r=>r.active!==false).length} فاتورة · الكهرباء والماء والإنترنت والأقساط، ومن دفع ومن لم يدفع`],""")
rep("""<button class="btn" data-act="open" data-h="#/recurring">${I('refresh-cw')} مصروف متكرر</button>""",
    """<button class="btn" data-act="open" data-h="#/bills">${I('calendar-check')} الفواتير الشهرية</button>""")
rep("""${I('refresh-cw')} جعلها متكررة</button>""", """${I('calendar-check')} إضافة للفواتير الشهرية</button>""")
rep("""const recDue=invs.filter(i=>i.recurringId&&i.status==='commitment'&&(i.date||'')<=today());if(recDue.length)att.push({d:-1,ic:'refresh-cw',cls:'o',h:'#/archive?status=commitment&tag='+encodeURIComponent('متكرر'),t:`${recDue.length} مصروف متكرر بانتظار الدفع`,""",
    """const recDue=invs.filter(i=>i.recurringId&&i.status==='commitment'&&(i.date||'')<=today());if(recDue.length)att.push({d:-1,ic:'calendar-check',cls:'o',h:'#/bills',t:`${recDue.length} فاتورة شهرية غير مدفوعة`,""")

# ---------- لوحة التحكم: شريط فواتير الشهر ----------
rep(""" </div>
 <div class="dgrid">
  <div class="panel span2"><div class="ph"><div><h3>الصرف الشهري</h3>""",
    """ </div>
 ${billsStrip()}
 <div class="dgrid">
  <div class="panel span2"><div class="ph"><div><h3>الصرف الشهري</h3>""")

# ---------- توليد الفترات: المبلغ المتغير يُقدَّر بآخر مبلغ مدفوع ----------
rep("""    await save('invoices',{id,recurringId:r.id,vendorId:v?v.id:null,vendorName:r.vendorName||'',category:r.category||'',invoiceNumber:'',date:r.nextDate,totalAmount:r3(num(r.amount)),""",
    """    const amt=billEstimate(r);if(al[0])al[0].amount=amt;
    await save('invoices',{id,recurringId:r.id,estimated:!!r.variable,vendorId:v?v.id:null,vendorName:r.vendorName||'',category:r.category||'',invoiceNumber:'',date:r.nextDate,totalAmount:amt,""")
rep(""" if(n){toast(`أُنشئ ${n} مصروف متكرر بانتظار الدفع`);""", """ if(n){toast(n===1?'أُضيفت فاتورة شهرية مستحقة':`أُضيفت ${n} فواتير شهرية مستحقة`);""")

# ---------- نموذج الفاتورة الشهرية (يستبدل نموذج المصروف المتكرر) ----------
a = s.index('function recModal(r){'); b = s.index('\nlet RR=false;', a)
s = s[:a] + r"""function recModal(r){r=r||{};const t=r.billType||'other';
 openModal(`<h3>${r.id?'تعديل الفاتورة الشهرية':'فاتورة شهرية جديدة'}</h3>
 <div class="small muted" style="margin:-4px 0 8px">النوع</div><div class="chips" id="rc_types" style="margin-bottom:10px">${Object.entries(BILL_T).map(([k,[n,ic]])=>`<button type="button" class="chip ${t===k?'on':''}" data-act="billType" data-v="${k}">${I(ic)} ${n}</button>`).join('')}</div><input type="hidden" id="rc_type" value="${esc(t)}">
 <div class="fg"><label class="f"><span>الوصف *</span><input id="rc_name" value="${esc(r.name)}" placeholder="مثال: كهرباء المنزل"></label>
 <label class="f"><span>رقم الحساب / العداد</span><input id="rc_acc" value="${esc(r.accountNo)}" dir="ltr" placeholder="اختياري"></label>
 <label class="f"><span>${r.variable?'المبلغ التقريبي':'المبلغ'} (${esc(cur())}) *</span><input id="rc_amt" inputmode="decimal" value="${esc(r.amount??'')}"></label>
 <label class="f"><span>يتكرر</span><select id="rc_freq">${opts(Object.fromEntries(Object.entries(FREQ).map(([k,v])=>[k,v[0]])),r.frequency||'monthly')}</select></label>
 <label class="f"><span>تاريخ الاستحقاق القادم *</span><input type="date" id="rc_next" value="${esc(r.nextDate||today())}"></label>
 <label class="f"><span>الجهة</span><input id="rc_vendor" list="dl_rcv" value="${esc(r.vendorName)}" placeholder="مثال: نماء للكهرباء"><datalist id="dl_rcv">${live('vendors').map(v=>`<option value="${esc(v.name)}">`).join('')}</datalist></label>
 <label class="f"><span>التصنيف</span><input id="rc_cat" value="${esc(r.category)}"></label>
 <label class="f"><span>طريقة الدفع المعتادة</span><select id="rc_pay">${opts(L.pay,r.paymentMethod||'bank_transfer')}</select></label>
 <label class="f"><span>المشروع</span><select id="rc_p">${projOpts(r.projectId||'','— بدون مشروع —',true)}</select></label>
 <label class="f"><span>البند</span><select id="rc_i" ${r.projectId?'':'disabled'}>${itemOpts(r.projectId||'',r.budgetItemId||'')}</select></label></div>
 <label class="chk" style="margin:6px 0"><input type="checkbox" id="rc_var" ${r.variable||(!r.id&&['electricity','water','phone','fuel'].includes(t))?'checked':''}> المبلغ يتغيّر كل مرة (مثل الكهرباء والماء)، فأُدخله عند الدفع</label>
 <div class="btns"><button class="btn pri" data-act="saveRec" data-id="${esc(r.id||'')}">حفظ</button><button class="btn" data-act="close">إلغاء</button></div>`);setTimeout(()=>{const x=$('#rc_name');if(x&&document.activeElement===document.body)x.focus()},50)}
""" + s[b:]

# ---------- قسم الفواتير الشهرية ----------
a = s.index('function vRecurring(){'); b = s.index('\nfunction recModal(r){', a)
s = s[:a] + r"""const BILL_T={electricity:['كهرباء','zap'],water:['ماء','droplet'],internet:['إنترنت','wifi'],phone:['هاتف','phone'],gas:['غاز','flame'],fuel:['وقود','fuel'],tv:['اشتراك','tv'],rent:['إيجار','house'],loan:['قسط','banknote'],other:['أخرى','receipt-text']};
const billIc=r=>(BILL_T[r.billType]||BILL_T.other)[1];
let BM='';
function billInvs(r){return live('invoices').filter(i=>i.recurringId===r.id)}
function billEstimate(r){if(!r.variable)return r3(num(r.amount));const last=billInvs(r).filter(i=>i.status==='paid'&&!i.estimated).sort((a,b)=>(b.date||'').localeCompare(a.date||''))[0];return r3(last?loc(last):num(r.amount))}
/* فترة الفاتورة في شهر معيّن: فاتورة فعلية إن وُجدت، أو موعد قادم محسوب من الاستحقاق التالي */
function billPeriod(r,ym){const inv=billInvs(r).filter(i=>(i.date||'').startsWith(ym)).sort((a,b)=>(a.date||'').localeCompare(b.date||''))[0];
 if(inv)return{inv,date:inv.date,st:inv.status==='paid'?'paid':(dayDiff(inv.date)<0?'late':'due'),amt:loc(inv)};
 if(r.active===false||!r.nextDate)return null;const st=freqOf(r)[1];
 for(let k=0;k<400;k++){const d=addMonths(r.nextDate,st*k);const m=d.slice(0,7);if(m===ym)return{date:d,st:'upcoming',amt:billEstimate(r)};if(m>ym)break}
 return null}
function billMonthStats(ym){const rows=live('recurring').map(r=>({r,p:billPeriod(r,ym)})).filter(x=>x.p);
 const paid=rows.filter(x=>x.p.st==='paid'),open=rows.filter(x=>x.p.st!=='paid');
 return{rows,paid,open,total:r3(rows.reduce((t,x)=>t+x.p.amt,0)),paidAmt:r3(paid.reduce((t,x)=>t+x.p.amt,0)),openAmt:r3(open.reduce((t,x)=>t+x.p.amt,0)),late:rows.filter(x=>x.p.st==='late')}}
const BST={paid:['مدفوعة','ok'],late:['متأخرة','bad'],due:['مستحقة','warn'],upcoming:['لم يحن موعدها','gray']};
function billsStrip(){if(!live('recurring').length)return '';const ym=today().slice(0,7),m=billMonthStats(ym);if(!m.rows.length)return '';
 const pct=m.rows.length?Math.round(m.paid.length/m.rows.length*100):0;
 return `<div class="panel billstrip" data-act="open" data-h="#/bills"><div class="ph"><div><h3>الفواتير الشهرية · ${AR_MONTHS[+ym.slice(5)-1]}</h3><div class="sub">دُفعت ${m.paid.length} من ${m.rows.length}${m.openAmt?` · المتبقي ${M(m.openAmt)}`:' · كلها مدفوعة'}${m.late.length?` · <b style="color:var(--bad)">${m.late.length} متأخرة</b>`:''}</div></div><span class="badge ${m.open.length?m.late.length?'bad':'warn':'ok'}">${pct}%</span></div>
 <div class="bar sm"><i class="${m.late.length?'r':'g'}" style="width:${pct}%"></i></div>
 <div class="bstrip">${m.rows.sort((a,b)=>(a.p.st==='paid')-(b.p.st==='paid')||a.p.date.localeCompare(b.p.date)).slice(0,8).map(({r,p})=>`<span class="bpill ${p.st}">${I(p.st==='paid'?'circle-check':billIc(r))}${esc(r.name)}</span>`).join('')}</div></div>`}
function vBills(q){const ym=BM||today().slice(0,7);const list=live('recurring');const m=billMonthStats(ym);
 const [Y,Mo]=ym.split('-').map(Number);const mName=`${AR_MONTHS[Mo-1]} ${Y}`;const isCur=ym===today().slice(0,7);
 const months=[];for(let k=11;k>=0;k--){const d=new Date(Y,Mo-1-k,1);months.push(mKey(d))}
 const order={late:0,due:1,upcoming:2,paid:3};
 const rowsHtml=m.rows.sort((a,b)=>order[a.p.st]-order[b.p.st]||a.p.date.localeCompare(b.p.date)).map(({r,p})=>{const dd=dayDiff(p.date);
  return `<div class="li bill ${p.st}" ${p.inv?`data-act="open" data-h="#/inv/${p.inv.id}"`:''} style="${p.inv?'':'cursor:default'}"><div class="thumb">${I(billIc(r))}</div>
  <div class="grow"><div class="t">${esc(r.name)}${r.accountNo?` <span class="small muted" dir="ltr">${esc(r.accountNo)}</span>`:''}</div>
  <div class="small muted">${p.st==='paid'?`دُفعت ${esc((p.inv.paidAt||p.inv.date||'').slice(0,10))}${L.pay[p.inv.paymentMethod]?' · '+esc(L.pay[p.inv.paymentMethod]):''}`:`تستحق ${esc(p.date)}${p.st==='late'?` · متأخرة ${-dd} يوم`:dd===0?' · اليوم':dd>0&&dd<=7?` · بعد ${dd} أيام`:''}`}${r.vendorName?' · '+esc(r.vendorName):''}</div></div>
  <div class="bamt"><b>${M(p.amt)}</b>${p.inv&&p.inv.estimated&&p.st!=='paid'?'<div class="small muted">تقديري</div>':''}</div>
  ${p.st==='paid'?`<span class="badge ok">${I('check')} مدفوعة</span><button class="btn sm" data-act="billUnpay" data-iid="${p.inv.id}" title="إلغاء تسجيل الدفع">${I('undo-2')}</button>`
   :`<button class="btn sm ${p.st==='upcoming'?'':'pri'}" data-act="billPay" data-id="${r.id}" data-d="${p.date}">${I('check')} ${p.st==='upcoming'?'دفع مبكر':'تم الدفع'}</button>`}</div>`}).join('');
 const grid=list.length?`<div class="scrollx"><table class="t bgrid"><tr><th>الفاتورة</th>${months.map(k=>`<th class="${k===ym?'cur':''}">${AR_MONTHS[+k.slice(5)-1].slice(0,3)}<div class="small muted">${k.slice(2,4)}</div></th>`).join('')}</tr>
  ${list.sort((a,b)=>(a.active===false)-(b.active===false)||a.name.localeCompare(b.name,'ar')).map(r=>`<tr><td><span class="bn">${I(billIc(r))} ${esc(r.name)}</span>${r.active===false?' <span class="badge gray">متوقفة</span>':''}</td>${months.map(k=>{const p=billPeriod(r,k);if(!p)return `<td class="${k===ym?'cur':''}"><span class="bc none">—</span></td>`;
   const tip=`${r.name} · ${p.date} · ${BST[p.st][0]} · ${mt(p.amt)}`;
   return `<td class="${k===ym?'cur':''}"><button class="bc ${p.st}" title="${esc(tip)}" aria-label="${esc(tip)}" ${p.st==='paid'?`data-act="open" data-h="#/inv/${p.inv.id}"`:`data-act="billPay" data-id="${r.id}" data-d="${p.date}"`}>${p.st==='paid'?I('check'):p.st==='upcoming'?'':'!'}</button></td>`}).join('')}</tr>`).join('')}</table></div>
  <div class="blegend small muted"><span><i class="bc paid">${I('check')}</i> مدفوعة</span><span><i class="bc late">!</i> متأخرة</span><span><i class="bc due">!</i> مستحقة</span><span><i class="bc upcoming"></i> لم يحن موعدها</span><span><i class="bc none">—</i> لا توجد</span></div>`:'';
 return{title:'الفواتير الشهرية',back:false,tab:'more',html:list.length?`
 <div class="monthnav"><button class="btn" data-act="billMonth" data-v="-1" title="الشهر السابق">${I('chevron-right')}</button><h2>${mName}</h2><button class="btn" data-act="billMonth" data-v="1" title="الشهر التالي">${I('chevron-left')}</button>${isCur?'':`<button class="btn sm" data-act="billMonth" data-v="0">الشهر الحالي</button>`}</div>
 <div class="grid"><div class="stat"><div class="l">إجمالي فواتير الشهر</div><div class="v">${M(m.total)}</div><div class="small muted">${m.rows.length} فاتورة</div></div>
 <div class="stat"><div class="l">المدفوع</div><div class="v" style="color:var(--ok)">${M(m.paidAmt)}</div><div class="small muted">${m.paid.length} فاتورة</div></div>
 <div class="stat"><div class="l">غير المدفوع</div><div class="v" style="color:${m.late.length?'var(--bad)':m.open.length?'var(--warn)':'var(--ink)'}">${M(m.openAmt)}</div><div class="small muted">${m.open.length} فاتورة${m.late.length?` · ${m.late.length} متأخرة`:''}</div></div></div>
 <div class="card"><div class="hdr"><h3>فواتير ${mName}</h3><button class="btn sm pri" data-act="newRec">${I('plus')} فاتورة شهرية</button></div>
 ${m.rows.length?rowsHtml:'<div class="small muted">لا توجد فواتير مستحقة في هذا الشهر.</div>'}</div>
 <div class="card"><h3>سجل الدفع (آخر 12 شهراً)</h3>${grid}</div>
 <div class="card"><div class="hdr"><h3>إدارة الفواتير (${list.length})</h3></div>${list.map(r=>`<div class="li" style="cursor:default"><div class="thumb">${I(billIc(r))}</div><div class="grow"><div class="t">${esc(r.name)} ${r.active===false?'<span class="badge gray">متوقفة</span>':''}</div>
  <div class="small muted">${r.variable?'مبلغ متغير · آخر مبلغ '+M(billEstimate(r)):M(num(r.amount))} · ${freqOf(r)[0]}${r.active===false?'':` · القادمة ${esc(r.nextDate||'—')}`}${r.vendorName?' · '+esc(r.vendorName):''}${r.projectId?' · '+esc(projName(r.projectId)):''}</div></div>
  <div class="btns" style="margin:0"><button class="btn sm" data-act="editRec" data-id="${r.id}">تعديل</button><button class="btn sm" data-act="toggleRec" data-id="${r.id}">${r.active===false?'تفعيل':'إيقاف'}</button><button class="btn sm danger" data-act="delRec" data-id="${r.id}" title="حذف">${I('trash-2')}</button></div></div>`).join('')}</div>`
 :`<div class="card empty"><div class="emptyic">${I('calendar-check')}</div><h3>تابع فواتيرك الشهرية في مكان واحد</h3><p class="small">أضف الكهرباء والماء والإنترنت والهاتف والأقساط مرة واحدة، وسيعرض لك البرنامج كل شهر ما دُفع وما لم يُدفع، ويذكّرك بموعدها.</p><button class="btn pri" data-act="newRec">${I('plus')} أضف أول فاتورة</button></div>`}}
function billPayModal(r,inv){window._billImg=null;const amt=inv?loc(inv):billEstimate(r);
 openModal(`<h3>${I(billIc(r))} تسجيل دفع: ${esc(r.name)}</h3>
 <div class="small muted" style="margin-bottom:8px">فاتورة ${esc(inv.date)}${r.accountNo?` · حساب <bdi dir="ltr">${esc(r.accountNo)}</bdi>`:''}${r.variable?' · أدخل المبلغ الفعلي من الفاتورة':''}</div>
 <div class="fg"><label class="f"><span>المبلغ المدفوع (${esc(cur())}) *</span><input id="bp_amt" inputmode="decimal" value="${esc(r.variable&&inv.estimated?'':amt)}" placeholder="${esc(amt)}"></label>
 <label class="f"><span>تاريخ الدفع</span><input type="date" id="bp_date" value="${today()}"></label>
 <label class="f"><span>طريقة الدفع</span><select id="bp_pay">${opts(L.pay,inv.paymentMethod||r.paymentMethod||'bank_transfer')}</select></label>
 <label class="f"><span>رقم الإيصال / المرجع</span><input id="bp_ref" value="${esc(inv.invoiceNumber||'')}" dir="ltr"></label></div>
 <div class="row" style="align-items:center"><div id="bpImg" class="thumb">${I('receipt-text')}</div><label class="btn">${I('camera')} صورة الفاتورة أو الإيصال<input type="file" accept="image/*" id="bp_file" hidden></label></div>
 <div class="btns"><button class="btn pri" data-act="billPaySave" data-iid="${inv.id}">${I('check')} تأكيد الدفع</button><button class="btn" data-act="close">إلغاء</button></div>`);
 setTimeout(()=>{const x=$('#bp_amt');if(x&&document.activeElement===document.body)x.focus()},50)}
async function ensureBillInv(r,date){
 /* الدفع المبكر لفترة لاحقة: تُنشأ الفترات السابقة لها أولاً كفواتير غير مدفوعة حتى لا تضيع */
 if(r.nextDate&&r.nextDate<date){const st=freqOf(r)[1];let d=r.nextDate,g=0;while(d<date&&g++<400){await ensureBillInv1(byId('recurring',r.id)||r,d);d=addMonths(d,st)}r=byId('recurring',r.id)||r}
 return ensureBillInv1(r,date)}
async function ensureBillInv1(r,date){const id='inv_r_'+r.id+'_'+date.replace(/-/g,'');const ex=byIdAny('invoices',id);if(ex&&!ex.deletedAt)return ex;
 const al=r.projectId&&byId('projects',r.projectId)?[{projectId:r.projectId,budgetItemId:r.budgetItemId||null,amount:billEstimate(r)}]:[];const lr=lockReason(date,al);if(lr){toast(lr);return null}
 const v=r.vendorName?live('vendors').find(x=>norm(x.name)===norm(r.vendorName)):null;
 const inv={id,recurringId:r.id,estimated:!!r.variable,vendorId:v?v.id:null,vendorName:r.vendorName||'',category:r.category||'',invoiceNumber:'',date,totalAmount:billEstimate(r),subtotalAmount:null,taxAmount:null,currency:S.settings.currency,exchangeRate:1,
  paymentMethod:r.paymentMethod||'bank_transfer',status:'commitment',needsReview:false,tags:['متكرر'],pettyCashId:null,allocations:al,warranty:{hasWarranty:false},attachments:[],notes:r.name,deletedAt:null};
 await save('invoices',inv);
 /* الدفع المبكر لفترة قادمة: نقدّم موعد الاستحقاق التالي حتى لا تُنشأ مرة أخرى */
 if(r.nextDate&&r.nextDate<=date){const rr={...r};const st=freqOf(rr)[1];let g=0;while(rr.nextDate<=date&&g++<400)rr.nextDate=addMonths(rr.nextDate,st);await save('recurring',rr)}
 return byId('invoices',id)}
""" + s[b:]

# ---------- معالجات ----------
rep(" newRec:()=>recModal(),", r""" billType:el=>{$$('#rc_types .chip').forEach(c=>c.classList.toggle('on',c===el));$('#rc_type').value=el.dataset.v;const n=$('#rc_name');if(n&&!n.value.trim()&&el.dataset.v!=='other')n.value=BILL_T[el.dataset.v][0];const vv=$('#rc_var');if(vv&&!$('[data-act=saveRec]').dataset.id)vv.checked=['electricity','water','phone','fuel'].includes(el.dataset.v)},
 billMonth:el=>{const v=+el.dataset.v;if(!v){BM='';return rerender()}const [y,m]=(BM||today().slice(0,7)).split('-').map(Number);BM=mKey(new Date(y,m-1+v,1));rerender()},
 billPay:async el=>{const r=byId('recurring',el.dataset.id);if(!r)return;const inv=await ensureBillInv(r,el.dataset.d);if(inv)billPayModal(r,inv)},
 billPaySave:async el=>{const inv=clone(byId('invoices',el.dataset.iid));const raw=$('#bp_amt').value.trim();const amt=r3(num(raw||$('#bp_amt').placeholder));if(!(amt>0))return toast('أدخل المبلغ المدفوع');
  const lr=lockReason(inv.date,inv.allocations);if(lr)return toast(lr);
  Object.assign(inv,{totalAmount:amt,exchangeRate:1,currency:S.settings.currency,status:'paid',estimated:false,paidAt:$('#bp_date').value||today(),paymentMethod:$('#bp_pay').value,invoiceNumber:$('#bp_ref').value.trim()});
  if((inv.allocations||[]).length===1)inv.allocations[0].amount=amt;
  if(window._billImg){const fn=`${inv.id}_${Math.random().toString(36).slice(2,6)}.jpg`;await persistImage(fn,window._billImg);inv.attachments=[...(inv.attachments||[]),{id:uid('att'),type:(inv.attachments||[]).some(a=>a.type==='invoice_image')?'other':'invoice_image',fileName:fn}]}
  await commit('invoices',inv,`سُجّلت ${inv.notes||'الفاتورة'} مدفوعة`);closeModal();rerender()},
 billUnpay:async el=>{if(!await ask('إلغاء تسجيل الدفع لهذه الفاتورة وإعادتها «غير مدفوعة»؟',{ok:'إلغاء الدفع'}))return;const inv={...byId('invoices',el.dataset.iid),status:'commitment'};delete inv.paidAt;await commit('invoices',inv,'أُعيدت الفاتورة غير مدفوعة');rerender()},
 newRec:()=>recModal(),""")
rep("""  const r={...(old||{id:uid('rcr'),active:true}),name,amount:amt,frequency:$('#rc_freq').value,""",
    """  const r={...(old||{id:uid('rcr'),active:true}),name,amount:amt,billType:$('#rc_type').value,accountNo:$('#rc_acc').value.trim(),variable:$('#rc_var').checked,frequency:$('#rc_freq').value,""")
rep("""await commit('recurring',r,'تم حفظ المصروف المتكرر');closeModal();await runRecurring();if(parseHash().parts[0]==='recurring')rerender();else go('#/recurring')},""",
    """await commit('recurring',r,'تم حفظ الفاتورة الشهرية');closeModal();await runRecurring();if(['recurring','bills'].includes(parseHash().parts[0]))rerender();else go('#/bills')},""")
rep("ask('حذف هذا المصروف المتكرر؟ تبقى الفواتير التي أُنشئت سابقاً كما هي.'", "ask('حذف هذه الفاتورة الشهرية؟ تبقى الفواتير المسجلة سابقاً في الأرشيف كما هي.'")
rep("const old=el.dataset.id?byId('recurring',el.dataset.id):null;\n  const r={...(old||{id:uid('rcr')", "const old=el.dataset.id?byId('recurring',el.dataset.id):null;\n  const r={...(old||{id:uid('rcr')")  # sanity
rep("recModal({name:inv.category||inv.vendorName||'',amount:loc(inv),",
    "recModal({name:inv.category||inv.vendorName||'',amount:loc(inv),accountNo:'',")
rep(" if(t.id==='rc_p'){", r""" if(t.id==='bp_file'&&t.files[0]){window._billImg=await processImage(t.files[0],{doc:true});$('#bpImg').innerHTML=`<img src="${URL.createObjectURL(window._billImg)}" alt="">`;return}
 if(t.id==='rc_p'){""")
rep("recurring:'المصروفات المتكررة',", "recurring:'الفواتير الشهرية',")
rep("const TRASH_NAME=(c,r)=>c==='rentals'?", "const TRASH_NAME=(c,r)=>c==='recurring'?`فاتورة شهرية: ${r.name||''}`:c==='rentals'?")

CSS = r"""
/* ===== الفواتير الشهرية ===== */
.monthnav{display:flex;align-items:center;gap:10px;margin-bottom:12px}.monthnav h2{margin:0;font-size:19px;min-width:150px;text-align:center}
.li.bill .bamt{text-align:end;min-width:92px;font-variant-numeric:tabular-nums}.li.bill.late{box-shadow:inset 3px 0 0 var(--bad)}.li.bill.due{box-shadow:inset 3px 0 0 var(--warn)}
.li.bill.paid .t{color:var(--muted)}
.bgrid th,.bgrid td{text-align:center;padding:6px 4px}.bgrid th:first-child,.bgrid td:first-child{text-align:start;white-space:nowrap}.bgrid .bn{display:inline-flex;align-items:center;gap:6px}
.bgrid th.cur,.bgrid td.cur{background:var(--pri2)}
.bc{display:inline-flex;align-items:center;justify-content:center;width:26px;height:26px;border-radius:6px;border:1px solid var(--line2);background:transparent;font-weight:700;font-size:13px;font-style:normal;color:var(--muted);padding:0;cursor:pointer}
.bc .i{width:15px;height:15px}.bc.paid{background:var(--ok);border-color:var(--ok);color:#fff}.bc.late{background:var(--bad);border-color:var(--bad);color:#fff}.bc.due{background:#fff4e5;border-color:var(--warn);color:var(--warn)}
.bc.upcoming{border-style:dashed}.bc.none{border:0;cursor:default}
.blegend{display:flex;flex-wrap:wrap;gap:14px;margin-top:10px}.blegend span{display:inline-flex;align-items:center;gap:6px}.blegend .bc{width:18px;height:18px;font-size:11px;cursor:default}.blegend .bc .i{width:11px;height:11px}
.billstrip{cursor:pointer;margin-bottom:14px}.billstrip .bar{margin:4px 0 10px}
.bstrip{display:flex;flex-wrap:wrap;gap:6px}.bpill{display:inline-flex;align-items:center;gap:5px;padding:3px 9px;border-radius:999px;font-size:12.5px;border:1px solid var(--line2);color:var(--ink2)}
.bpill .i{width:14px;height:14px}.bpill.paid{color:var(--ok);border-color:transparent;background:#ecfdf3}.bpill.late{color:var(--bad);border-color:#fecdca;background:#fef3f2}.bpill.due{color:var(--warn);border-color:#fedf89;background:#fffaeb}
html.dark .bc.due{background:#33240f}html.dark .bpill.paid{background:#0f2e22}html.dark .bpill.late{background:#3a1712;border-color:#5f2a20}html.dark .bpill.due{background:#33240f;border-color:#5a4318}
@media (max-width:640px){.li.bill{flex-wrap:wrap}.li.bill .bamt{min-width:0}.monthnav h2{font-size:17px;min-width:0;flex:1}}
"""
i = s.index('</style>'); s = s[:i] + CSS + s[i:]
open(P, 'w', encoding='utf8').write(s)
print('ok bills')

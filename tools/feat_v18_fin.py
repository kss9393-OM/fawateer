#!/usr/bin/env python3
# 1.8 (2): الحسابات والأرصدة والتحويلات، مطابقة كشف البنك، ربحية العقارات، أعمار المتأخرات، تقرير ضريبة القيمة المضافة
import sys
P = 'web/src.html'
s = open(P, encoding='utf8').read()

def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        sys.exit(f'expected {count} got {n}: {old[:110]!r}')
    s = s.replace(old, new)

# ---------- النموذج ----------
rep("'cheques','contracts','wealth','users'];", "'cheques','contracts','wealth','accounts','txns','users'];")
rep("cheques:[],contracts:[],wealth:[],users:[],syncLog:[],", "cheques:[],contracts:[],wealth:[],accounts:[],txns:[],users:[],syncLog:[],")
rep("indexedDB.open('fawateer_db',6)", "indexedDB.open('fawateer_db',7)")
rep("wealth:'الأصول والالتزامات',users:'المستخدمون'}", "wealth:'الأصول والالتزامات',accounts:'الحسابات',txns:'التحويلات والقيود',users:'المستخدمون'}")
rep("contracts:F_?S.contracts:[],wealth:F_?S.wealth:[]}}", "contracts:F_?S.contracts:[],wealth:F_?S.wealth:[],accounts:F_?S.accounts:[],txns:F_?S.txns:[]}}")
rep("'seqResetV16','seqResetV17',", "'seqResetV16','seqResetV17','seqResetV18',")
rep("if(!S.settings.seqResetV17){S.settings.seqResetV15=1;S.settings.seqResetV16=1;S.settings.seqResetV17=1;", "if(!S.settings.seqResetV18){S.settings.seqResetV15=1;S.settings.seqResetV16=1;S.settings.seqResetV17=1;S.settings.seqResetV18=1;")
rep("const TRASH_NAME=(c,r)=>c==='cheques'?", "const TRASH_NAME=(c,r)=>c==='accounts'?`حساب: ${r.name||''}`:c==='txns'?`قيد ${r.kind==='transfer'?'تحويل':''} ${r.amount||''}`:c==='cheques'?")
rep("case 'cheques':v=vCheques(q);break;", "case 'cheques':v=vCheques(q);break;case 'accounts':v=vAccounts(q);break;case 'account':v=vAccount(parts[1]);break;case 'recon':v=vRecon();break;case 'props':v=vProps(q);break;case 'aging':v=vAging();break;case 'vat':v=vVat(q);break;")

# ---------- ربط الحساب والعقار بالنماذج ----------
rep("""<select data-f="paymentMethod">${opts(L.pay,F.paymentMethod)}</select></label>""",
    """<select data-f="paymentMethod">${opts(L.pay,F.paymentMethod)}</select></label>${accs().length&&!F.pettyCashId?`<label class="f"><span>من حساب</span><select data-f="accountId">${opts(Object.fromEntries(accs().map(a=>[a.id,a.name])),F.accountId,'— بلا حساب —')}</select></label>`:''}${!quick&&propNames().length?`<label class="f"><span>العقار</span><select data-f="propertyName">${opts(Object.fromEntries(propNames().map(n=>[n,n])),F.propertyName,'— لا —')}</select></label>`:''}""")
rep("items:[],contractId:'',", "items:[],contractId:'',accountId:defAcc('cash'),propertyName:'',")
rep("contractId:c.contractId||'',retentionRelease:!!c.retentionRelease,", "contractId:c.contractId||'',retentionRelease:!!c.retentionRelease,accountId:c.accountId||'',propertyName:c.propertyName||'',")
rep("contractId:F.contractId||null,", "contractId:F.contractId||null,accountId:F.pettyCashId?null:(F.accountId||null),propertyName:F.propertyName||'',")
rep("if(k==='warranty.hasWarranty')rerender();", "if(k==='warranty.hasWarranty')rerender();if(k==='paymentMethod'&&!F._accManual&&accs().length){F.accountId=defAcc(t.value);const as=$('[data-f=accountId]');if(as)as.value=F.accountId}if(k==='accountId')F._accManual=true;")
rep("""${inv.contractId&&byId('contracts',inv.contractId)?""", """${inv.accountId||inv.propertyName?`<div class="small muted" style="margin:-4px 0 10px">${inv.accountId?`${I('landmark')} من حساب <a href="#/account/${inv.accountId}">${esc(accName(inv.accountId))}</a>`:''}${inv.accountId&&inv.propertyName?' · ':''}${inv.propertyName?`${I('house')} عقار ${esc(inv.propertyName)}`:''}</div>`:''}${inv.contractId&&byId('contracts',inv.contractId)?""")
# الإيجار
rep("""<label class="f"><span>طريقة الاستلام</span><select id="rtp_pay">${opts({cash:'نقداً',bank_transfer:'تحويل بنكي',cheque:'شيك',card:'بطاقة'},p?.paymentMethod||'bank_transfer')}</select></label>""",
    """<label class="f"><span>طريقة الاستلام</span><select id="rtp_pay">${opts({cash:'نقداً',bank_transfer:'تحويل بنكي',cheque:'شيك',card:'بطاقة'},p?.paymentMethod||'bank_transfer')}</select></label>${accSel('rtp_acc',p?p.accountId:undefined,p?.paymentMethod||'bank_transfer','أُودع في')}""")
rep("Object.assign(p,{date:$('#rtp_date').value||today(),amount:amt,paymentMethod:$('#rtp_pay').value,notes:$('#rtp_notes').value.trim()});",
    "Object.assign(p,{date:$('#rtp_date').value||today(),amount:amt,paymentMethod:$('#rtp_pay').value,notes:$('#rtp_notes').value.trim(),accountId:($('#rtp_acc')&&$('#rtp_acc').value)||null});")
rep("""<label class="f"><span>التأمين المستلم</span><input id="rn_dep" inputmode="decimal" value="${esc(r.deposit??'')}"></label></div>""",
    """<label class="f"><span>التأمين المستلم</span><input id="rn_dep" inputmode="decimal" value="${esc(r.deposit??'')}"></label></div>
 <label class="chk" style="margin:4px 0"><input type="checkbox" id="rn_vat" ${num(r.vatRate)?'checked':''}> إيجار تجاري خاضع لضريبة القيمة المضافة 5% (المبلغ المستلم شامل الضريبة)</label>""")
rep("deposit:r3(num($('#rn_dep').value)),", "deposit:r3(num($('#rn_dep').value)),vatRate:$('#rn_vat').checked?5:0,")
# السداد
rep("""<select id="rp_pay">${opts({cash:'نقداً',bank_transfer:'تحويل بنكي',cheque:'شيك',card:'بطاقة'},p?.paymentMethod||'cash')}</select></label>""",
    """<select id="rp_pay">${opts({cash:'نقداً',bank_transfer:'تحويل بنكي',cheque:'شيك',card:'بطاقة'},p?.paymentMethod||'cash')}</select></label>${accSel('rp_acc',p?p.accountId:undefined,p?.paymentMethod||'cash','أُودع في')}""")
rep("Object.assign(p,{date:$('#rp_date').value||today(),amount:amt,paymentMethod:$('#rp_pay').value,notes:$('#rp_notes').value.trim()});",
    "Object.assign(p,{date:$('#rp_date').value||today(),amount:amt,paymentMethod:$('#rp_pay').value,notes:$('#rp_notes').value.trim(),accountId:($('#rp_acc')&&$('#rp_acc').value)||null});")
# الشيكات
rep("""<label class="f"><span>تاريخ الشيك (الاستحقاق) *</span><input type="date" id="cq_due" value="${esc(c.dueDate||today())}"></label>""",
    """<label class="f"><span>تاريخ الشيك (الاستحقاق) *</span><input type="date" id="cq_due" value="${esc(c.dueDate||today())}"></label>${accSel('cq_acc',c.id?c.accountId:undefined,'bank_transfer',isOut?'من حساب':'حساب الإيداع')}""")
rep("rentalId:ln.startsWith('r:')?ln.slice(2):null,", "accountId:($('#cq_acc')&&$('#cq_acc').value)||null,rentalId:ln.startsWith('r:')?ln.slice(2):null,")
rep("x.payments.push({id:pid,date:d,amount:amt,paymentMethod:'cheque',notes:note,chequeId:c.id});", "x.payments.push({id:pid,date:d,amount:amt,paymentMethod:'cheque',notes:note,chequeId:c.id,accountId:c.accountId||null});")
rep("x.repayments.push({id:pid,date:d,amount:amt,paymentMethod:'cheque',notes:note,chequeId:c.id});", "x.repayments.push({id:pid,date:d,amount:amt,paymentMethod:'cheque',notes:note,chequeId:c.id,accountId:c.accountId||null});")
rep("await save('invoices',{...(ex||{}),id:iid,deletedAt:null,contractId:k.id,", "await save('invoices',{...(ex||{}),id:iid,deletedAt:null,contractId:k.id,accountId:c.accountId||null,")
# الفواتير الشهرية
rep("""<label class="f"><span>طريقة الدفع</span><select id="bp_pay">${opts(L.pay,inv.paymentMethod||r.paymentMethod||'bank_transfer')}</select></label>""",
    """<label class="f"><span>طريقة الدفع</span><select id="bp_pay">${opts(L.pay,inv.paymentMethod||r.paymentMethod||'bank_transfer')}</select></label>${accSel('bp_acc',r.accountId||undefined,inv.paymentMethod||r.paymentMethod||'bank_transfer','من حساب')}""")
rep("paymentMethod:$('#bp_pay').value,", "paymentMethod:$('#bp_pay').value,accountId:($('#bp_acc')&&$('#bp_acc').value)||null,")
rep("""<label class="f"><span>التصنيف</span><input id="rc_cat" value="${esc(r.category)}"></label>""",
    """<label class="f"><span>التصنيف</span><input id="rc_cat" value="${esc(r.category)}"></label>${propNames().length?`<label class="f"><span>العقار</span><select id="rc_prop">${opts(Object.fromEntries(propNames().map(n=>[n,n])),r.propertyName||'','— لا —')}</select></label>`:''}${accs().length?`<label class="f"><span>يُدفع عادة من</span><select id="rc_acc">${opts(Object.fromEntries(accs().map(a=>[a.id,a.name])),r.accountId||'','— لا —')}</select></label>`:''}""")
rep("billType:$('#rc_type').value,", "billType:$('#rc_type').value,propertyName:($('#rc_prop')&&$('#rc_prop').value)||'',accountId:($('#rc_acc')&&$('#rc_acc').value)||'',")
rep("await save('invoices',{id,recurringId:r.id,estimated:!!r.variable,", "await save('invoices',{id,recurringId:r.id,propertyName:r.propertyName||'',estimated:!!r.variable,")
rep("const inv={id,recurringId:r.id,estimated:!!r.variable,", "const inv={id,recurringId:r.id,propertyName:r.propertyName||'',estimated:!!r.variable,")
# الصوت والعُهد
rep("const p={id:uid('rpay'),date:today(),amount:r.amount,paymentMethod:r.method||'cash',notes:'بالصوت'};", "const p={id:uid('rpay'),date:today(),amount:r.amount,paymentMethod:r.method||'cash',notes:'بالصوت',accountId:defAcc(r.method||'cash')||null};")
rep("paidAt:today(),paymentMethod:r.method||r.bill.paymentMethod||inv.paymentMethod});", "paidAt:today(),paymentMethod:r.method||r.bill.paymentMethod||inv.paymentMethod,accountId:r.bill.accountId||defAcc(r.method||r.bill.paymentMethod||'bank_transfer')||null});")
rep("tags:['إدخال صوتي'],pettyCashId:null,", "tags:['إدخال صوتي'],pettyCashId:null,accountId:defAcc(r.method||'cash')||null,")
rep("{id:uid('top'),date:today(),amount:v,notes:''}", "{id:uid('top'),date:today(),amount:v,notes:'',accountId:defAcc('cash')||null}")
# الثروة: ربط الأصل العقاري بعقار الإيجار
rep("""<label class="f"><span>تاريخ التقييم</span><input type="date" id="w_at" value="${esc(w.valuedAt||today())}"></label>""",
    """<label class="f"><span>تاريخ التقييم</span><input type="date" id="w_at" value="${esc(w.valuedAt||today())}"></label>${w.kind!=='liability'&&propNames().length?`<label class="f"><span>عقار الإيجار المرتبط</span><select id="w_prop">${opts(Object.fromEntries(propNames().map(n=>[n,n])),w.propertyName||'','— لا —')}</select></label>`:''}""")
rep("notes:$('#w_notes').value.trim()};if($('#w_mon'))", "notes:$('#w_notes').value.trim(),propertyName:($('#w_prop')&&$('#w_prop').value)||''};if($('#w_mon'))")
# الثروة والتوقّع يعتمدان على الحسابات إن وُجدت
rep(" for(const w of items)(w.kind==='liability'?Lb:A).push({...w,value:r3(num(w.value)),ic:(w.kind==='liability'?W_LT:W_AT)[w.type]?.[1]||'package'});",
    """ const AC=accs();const bal=AC.length?accBalances():{};for(const a of AC){const v=r3(bal[a.id]||0);if(v>=0)ad(A,'حساب: '+a.name,v,'#/account/'+a.id,(ACC_T[a.type]||ACC_T.bank)[1]);else ad(Lb,'حساب: '+a.name,-v,'#/account/'+a.id,(ACC_T[a.type]||ACC_T.bank)[1])}
 for(const w of items){if(AC.length&&w.kind==='asset'&&w.type==='cash')continue;(w.kind==='liability'?Lb:A).push({...w,value:r3(num(w.value)),ic:(w.kind==='liability'?W_LT:W_AT)[w.type]?.[1]||'package'})}""")
rep(" return{A,Lb,assets,liabs,net:r3(assets-liabs),cash:r3(items.filter(w=>w.kind==='asset'&&w.type==='cash').reduce((t,w)=>t+num(w.value),0)),hasCash:items.some(w=>w.kind==='asset'&&w.type==='cash')}}",
    " const accCash=AC.length?r3(AC.reduce((t,a)=>t+(bal[a.id]||0),0)):null;\n return{A,Lb,assets,liabs,net:r3(assets-liabs),cash:accCash!=null?accCash:r3(items.filter(w=>w.kind==='asset'&&w.type==='cash').reduce((t,w)=>t+num(w.value),0)),hasCash:accCash!=null||items.some(w=>w.kind==='asset'&&w.type==='cash'),fromAccounts:accCash!=null}}")
rep("""<div class="stat"><div class="l">الرصيد النقدي الآن</div><div class="v">${M(b.start)}</div><div class="small muted"><a href="#/wealth">من صافي الثروة</a></div></div>""",
    """<div class="stat"><div class="l">الرصيد النقدي الآن</div><div class="v">${M(b.start)}</div><div class="small muted">${wealthCalc().fromAccounts?'<a href="#/accounts">مجموع أرصدة الحسابات</a>':'<a href="#/wealth">من صافي الثروة</a>'}</div></div>""")

MOD = r"""
/* ================= الحسابات والأرصدة ================= */
const ACC_T={bank:['حساب بنكي','landmark'],cash:['نقد','wallet'],card:['بطاقة ائتمان','wallet-cards'],wallet:['محفظة إلكترونية','smartphone']};
const accs=()=>live('accounts').filter(a=>!a.archived).sort((a,b)=>(a.order||0)-(b.order||0)||(a.name||'').localeCompare(b.name||'','ar'));
const accName=id=>(byIdAny('accounts',id)||{}).name||'';
const propNames=()=>[...new Set(live('rentals').map(r=>r.propertyName).filter(Boolean))].sort((a,b)=>a.localeCompare(b,'ar'));
function defAcc(method){const A=accs();if(!A.length)return '';const d=A.find(a=>(a.defaultFor||[]).includes(method));if(d)return d.id;const t=method==='cash'?'cash':method==='card'?'card':'bank';return(A.find(a=>a.type===t)||A.find(a=>a.type==='bank')||A[0]).id}
function accSel(id,sel,method,label){const A=accs();if(!A.length)return '';const v=sel===undefined?defAcc(method):(sel||'');return `<label class="f"><span>${label||'الحساب'}</span><select id="${id}">${opts(Object.fromEntries(A.map(a=>[a.id,a.name])),v,'— بلا حساب —')}</select></label>`}
/* كل حركة مالية: موجب = دخل للحساب، سالب = خروج منه */
function allMoves(){const out=[];const P=o=>out.push(o);
 for(const i of live('invoices'))if(i.status!=='commitment'&&!i.pettyCashId)P({acc:i.accountId||'',date:i.date||'',amt:-loc(i),t:i.vendorName||i.category||'فاتورة',s:i.category&&i.vendorName?i.category:'',h:'#/inv/'+i.id,key:'inv:'+i.id,cat:'inv',meth:i.paymentMethod,c:i.createdAt||''});
 for(const r of live('rentals'))for(const p of r.payments||[])P({acc:p.accountId||'',date:p.date||'',amt:num(p.amount),t:'إيجار: '+r.tenantName,s:rentUnit(r),h:'#/rent/'+r.id,key:'rp:'+r.id+':'+p.id,cat:'rent',meth:p.paymentMethod,c:p.createdAt||r.createdAt||''});
 for(const r of live('receivables'))for(const p of r.repayments||[])P({acc:p.accountId||'',date:p.date||'',amt:num(p.amount),t:'سداد دين: '+r.debtorName,s:'',h:'#/debt/'+r.id,key:'dp:'+r.id+':'+p.id,cat:'debt',meth:p.paymentMethod,c:p.createdAt||r.createdAt||''});
 for(const pc of live('pettyCash'))for(const t of pc.topups||[])P({acc:t.accountId||'',date:t.date||'',amt:-num(t.amount),t:'تعبئة عُهدة: '+pc.name,s:'',h:'#/vendors',key:'pt:'+pc.id+':'+t.id,cat:'pc',meth:'cash',c:t.createdAt||pc.createdAt||''});
 for(const c of live('cheques'))if(c.status==='cleared'&&!c.rentalId&&!c.receivableId&&!(c.dir==='out'&&c.contractId))P({acc:c.accountId||'',date:c.clearedAt||c.dueDate||'',amt:(c.dir==='out'?-1:1)*num(c.amount),t:`شيك ${c.dir==='out'?'صادر لـ':'من '}${c.party}`,s:'رقم '+(c.number||''),h:'#/cheques',key:'cq:'+c.id,cat:'chq',meth:'cheque',c:c.createdAt||''});
 for(const x of live('txns')){if(x.kind==='transfer'){P({acc:x.from,date:x.date,amt:-num(x.amount),t:'تحويل إلى '+accName(x.to),s:x.note||'',key:'tx:'+x.id+':o',cat:'tx',tx:x.id,c:x.createdAt||''});P({acc:x.to,date:x.date,amt:num(x.amount),t:'تحويل من '+accName(x.from),s:x.note||'',key:'tx:'+x.id+':i',cat:'tx',tx:x.id,c:x.createdAt||''})}
  else P({acc:x.accountId,date:x.date,amt:x.kind==='expense'?-num(x.amount):num(x.amount),t:x.kind==='income'?'دخل: '+(x.note||'—'):x.kind==='expense'?'مصروف: '+(x.note||'—'):'تسوية الرصيد',s:x.kind==='adjust'?(x.note||''):'',key:'tx:'+x.id,cat:'tx',tx:x.id,c:x.createdAt||''})}
 return out}
const accCounts=(a,m)=>m.date>(a.openingDate||'')||(m.date===(a.openingDate||'')&&(m.c||'')>=(a.createdAt||''));
function accBalances(moves){moves=moves||allMoves();const b={};for(const a of live('accounts')){b[a.id]=num(a.openingBalance)}for(const m of moves){const a=m.acc&&byIdAny('accounts',m.acc);if(a&&!a.deletedAt&&accCounts(a,m))b[a.id]=r3((b[a.id]||0)+m.amt)}return b}
function unassignedMoves(moves){const A=live('accounts');if(!A.length)return[];const since=A.map(a=>a.openingDate||'').sort()[0]||'';return(moves||allMoves()).filter(m=>!m.acc&&m.cat!=='tx'&&m.date>=since)}
function vAccounts(q){const A=accs();const mv=allMoves();const bal=accBalances(mv);const un=unassignedMoves(mv);const mk=today().slice(0,7);
 if(q.assign)return vAssign(un);
 if(!A.length)return{title:'الحسابات',tab:'more',html:`<div class="card empty"><div class="emptyic">${I('landmark')}</div><h3>اعرف رصيد كل حساب تلقائياً</h3><p class="small">أضف حساباتك البنكية والنقد. كل فاتورة تدفعها وكل إيجار تستلمه يُسجَّل في حسابه، فيبقى الرصيد صحيحاً دون إدخال يدوي، وتطابقه مع كشف البنك.</p>
  <div class="btns" style="justify-content:center"><button class="btn pri" data-act="accNew" data-t="bank">${I('landmark')} حساب بنكي</button><button class="btn" data-act="accNew" data-t="cash">${I('wallet')} النقد</button></div></div>`};
 const tot=r3(A.reduce((t,a)=>t+(bal[a.id]||0),0));const inM=r3(mv.filter(m=>m.acc&&m.date.startsWith(mk)&&m.amt>0&&m.cat!=='tx').reduce((t,m)=>t+m.amt,0)),outM=r3(-mv.filter(m=>m.acc&&m.date.startsWith(mk)&&m.amt<0&&m.cat!=='tx').reduce((t,m)=>t+m.amt,0));
 return{title:'الحسابات',tab:'more',html:`<div class="grid"><div class="stat"><div class="l">مجموع الأرصدة</div><div class="v" style="color:${tot<0?'var(--bad)':'var(--ink)'}">${M(tot)}</div><div class="small muted">${A.length} حساب</div></div>
 <div class="stat"><div class="l">الداخل هذا الشهر</div><div class="v" style="color:var(--ok)">${M(inM)}</div></div><div class="stat"><div class="l">الخارج هذا الشهر</div><div class="v" style="color:var(--warn)">${M(outM)}</div></div></div>
 ${un.length?`<div class="hint warn small">${I('triangle-alert')} ${un.length} عملية منذ إنشاء الحسابات بلا حساب محدد، فلا تدخل في الأرصدة. <a href="#/accounts?assign=1">تعيين الحسابات</a></div>`:''}
 <div class="btns" style="margin:0 0 12px"><button class="btn pri" data-act="accNew">${I('plus')} حساب</button><button class="btn" data-act="txNew" data-k="transfer">${I('arrow-up-down')} تحويل بين الحسابات</button><button class="btn" data-act="txNew" data-k="income">${I('plus')} دخل آخر</button></div>
 <div class="card">${A.map(a=>{const b=bal[a.id]||0;const n=mv.filter(m=>m.acc===a.id&&accCounts(a,m)).length;return `<div class="li" data-act="open" data-h="#/account/${a.id}" tabindex="0"><div class="thumb">${I((ACC_T[a.type]||ACC_T.bank)[1])}</div><div class="grow"><div class="t">${esc(a.name)}${a.last4?` <span class="small muted" dir="ltr">••${esc(a.last4)}</span>`:''}</div><div class="small muted">${esc((ACC_T[a.type]||ACC_T.bank)[0])}${a.bankName?' · '+esc(a.bankName):''} · ${n} حركة منذ ${esc(a.openingDate||'')}</div></div><b style="color:${b<0?'var(--bad)':'var(--ink)'}">${M(b)}</b></div>`}).join('')}</div>
 ${live('accounts').some(a=>a.archived)?`<div class="small muted">حسابات مؤرشفة: ${live('accounts').filter(a=>a.archived).map(a=>`<a href="#/account/${a.id}">${esc(a.name)}</a>`).join('، ')}</div>`:''}`}}
function vAssign(un){const A=accs();return{title:'تعيين الحسابات',back:true,tab:'more',html:`<div class="hint info small">اختر الحساب الذي خرج منه أو دخل فيه كل مبلغ. «تعيين تلقائي» يوزّعها حسب طريقة الدفع (النقد للنقد، والتحويل والبطاقة للحساب البنكي).</div>
 <div class="btns" style="margin:0 0 12px"><button class="btn pri" data-act="asgAuto">${I('wand-sparkles')} تعيين تلقائي حسب طريقة الدفع</button></div>
 <div class="card">${un.length?un.slice(0,300).sort((a,b)=>b.date.localeCompare(a.date)).map(m=>`<div class="li" style="cursor:default"><div class="grow"><div class="t">${esc(m.t)}</div><div class="small muted">${esc(m.date)}${m.meth?' · '+esc(L.pay[m.meth]||''):''}</div></div><b style="color:${m.amt<0?'var(--ink)':'var(--ok)'}">${m.amt<0?'−':'+'}${fmt(Math.abs(m.amt))}</b>
 <select data-asg="${esc(m.key)}" style="max-width:170px">${opts(Object.fromEntries(A.map(a=>[a.id,a.name])),'','— اختر —')}</select></div>`).join(''):'<div class="small muted">كل العمليات مرتبطة بحسابات.</div>'}</div>`}}
async function setMoveAcc(key,accId){const [k,a,b]=key.split(':');
 if(k==='inv'){const x=byId('invoices',a);if(x)await save('invoices',{...x,accountId:accId||null})}
 else if(k==='cq'){const x=byId('cheques',a);if(x)await save('cheques',{...x,accountId:accId||null})}
 else{const coll={rp:'rentals',dp:'receivables',pt:'pettyCash'}[k],field={rp:'payments',dp:'repayments',pt:'topups'}[k];const x=clone(byId(coll,a));if(!x)return;const it=(x[field]||[]).find(i=>i.id===b);if(it){it.accountId=accId||null;await save(coll,x)}}}
function vAccount(id){const a=byIdAny('accounts',id);if(!a)return null;const mv=allMoves().filter(m=>m.acc===id&&accCounts(a,m)).sort((x,y)=>x.date.localeCompare(y.date)||(x.c||'').localeCompare(y.c||''));
 let run=num(a.openingBalance);const rows=mv.map(m=>{run=r3(run+m.amt);return{...m,bal:run}}).reverse();const mk=today().slice(0,7);
 const inM=r3(mv.filter(m=>m.date.startsWith(mk)&&m.amt>0).reduce((t,m)=>t+m.amt,0)),outM=r3(-mv.filter(m=>m.date.startsWith(mk)&&m.amt<0).reduce((t,m)=>t+m.amt,0));
 return{title:a.name,back:true,tab:'more',html:`<div class="card"><div class="hdr"><h2>${esc(a.name)}</h2>${a.archived?'<span class="badge gray">مؤرشف</span>':''}</div><div class="small muted">${esc((ACC_T[a.type]||ACC_T.bank)[0])}${a.bankName?' · '+esc(a.bankName):''}${a.last4?' · <span dir="ltr">••'+esc(a.last4)+'</span>':''} · رصيد افتتاحي ${M(num(a.openingBalance))} في ${esc(a.openingDate||'')}</div>
 <div class="grid" style="margin-top:10px"><div class="stat"><div class="l">الرصيد</div><div class="v" style="color:${run<0?'var(--bad)':'var(--ink)'}">${M(rows[0]?rows[0].bal:num(a.openingBalance))}</div></div><div class="stat"><div class="l">داخل هذا الشهر</div><div class="v" style="color:var(--ok)">${M(inM)}</div></div><div class="stat"><div class="l">خارج هذا الشهر</div><div class="v">${M(outM)}</div></div></div>
 <div class="btns"><label class="btn pri">${I('upload')} مطابقة كشف البنك<input type="file" accept=".csv,.xlsx,.txt" data-recon="${a.id}" hidden></label><button class="btn" data-act="txNew" data-k="transfer" data-acc="${a.id}">${I('arrow-up-down')} تحويل</button><button class="btn" data-act="txNew" data-k="income" data-acc="${a.id}">${I('plus')} دخل</button><button class="btn" data-act="open" data-h="#/invform/new">${I('receipt-text')} مصروف</button>
 <button class="btn" data-act="accAdjust" data-id="${a.id}">${I('scale')} تسوية الرصيد</button><button class="btn" data-act="accEdit" data-id="${a.id}">تعديل</button></div></div>
 <div class="card"><h3>كشف الحساب (${rows.length})</h3>${rows.length?`<div class="scrollx"><table class="t"><tr><th>التاريخ</th><th>البيان</th><th>داخل</th><th>خارج</th><th>الرصيد</th></tr>${rows.slice(0,300).map(m=>`<tr ${m.h?`data-act="open" data-h="${m.h}" style="cursor:pointer"`:m.tx?`data-act="txEdit" data-id="${m.tx}" style="cursor:pointer"`:''}><td class="nw">${esc(m.date)}</td><td>${esc(m.t)}${m.s?` <span class="small muted">${esc(m.s)}</span>`:''}</td><td style="color:var(--ok)">${m.amt>0?fmt(m.amt):''}</td><td>${m.amt<0?fmt(-m.amt):''}</td><td><b style="color:${m.bal<0?'var(--bad)':'var(--ink)'}">${fmt(m.bal)}</b></td></tr>`).join('')}</table></div>`:'<div class="small muted">لا توجد حركات بعد الرصيد الافتتاحي.</div>'}</div>`}}
function accModal(a,type){a=a||{type:type||'bank',openingDate:today(),defaultFor:type==='cash'?['cash']:type==='bank'?['bank_transfer','card','cheque']:[]};const isCard=a.type==='card';
 openModal(`<h3>${a.id?'تعديل الحساب':'حساب جديد'}</h3>
 <div class="fg"><label class="f"><span>الاسم *</span><input id="ac_name" value="${esc(a.name||(a.id?'':a.type==='cash'?'النقد':''))}" placeholder="مثال: بنك مسقط - الحساب الجاري"></label>
 <label class="f"><span>النوع</span><select id="ac_type">${opts(Object.fromEntries(Object.entries(ACC_T).map(([k,v])=>[k,v[0]])),a.type)}</select></label>
 <label class="f"><span>البنك</span><input id="ac_bank" list="dl_banks3" value="${esc(a.bankName)}"><datalist id="dl_banks3">${['بنك مسقط','البنك الوطني العماني','بنك ظفار','بنك صحار الدولي','بنك نزوى','البنك الأهلي','بنك العز الإسلامي'].map(b=>`<option value="${b}">`).join('')}</datalist></label>
 <label class="f"><span>آخر 4 أرقام</span><input id="ac_last4" dir="ltr" inputmode="numeric" maxlength="4" value="${esc(a.last4)}"></label>
 <label class="f"><span>${isCard?'المستحق على البطاقة الآن':'الرصيد الحالي'} (${esc(cur())}) *</span><input id="ac_open" inputmode="decimal" value="${a.id?esc(isCard?-num(a.openingBalance):a.openingBalance):''}"></label>
 <label class="f"><span>بتاريخ</span><input type="date" id="ac_date" value="${esc(a.openingDate||today())}"></label></div>
 <div class="small muted" style="margin:4px 0 6px">الحساب الافتراضي لطريقة الدفع:</div><div class="chips">${Object.entries(L.pay).map(([k,v])=>`<label class="chip"><input type="checkbox" data-acdef="${k}" ${(a.defaultFor||[]).includes(k)?'checked':''}> ${v}</label>`).join('')}</div>
 <div class="small muted" style="margin-top:6px">تُحتسب في الرصيد العمليات بعد هذا التاريخ فقط، فلا تتأثر بياناتك القديمة.</div>
 <div class="btns"><button class="btn pri" data-act="accSave" data-id="${esc(a.id||'')}">حفظ</button>${a.id?`<button class="btn" data-act="accArchive" data-id="${a.id}">${a.archived?'إلغاء الأرشفة':'أرشفة'}</button>`:''}<button class="btn" data-act="close">إلغاء</button></div>`);setTimeout(()=>{const x=$('#ac_name');if(x&&document.activeElement===document.body)x.focus()},50)}
function txModal(x,kind,acc){x=x||{kind,date:today(),from:acc||'',to:'',accountId:acc||''};const A=Object.fromEntries(accs().map(a=>[a.id,a.name]));const K={transfer:'تحويل بين الحسابات',income:'دخل آخر',expense:'مصروف مباشر',adjust:'تسوية الرصيد'};
 openModal(`<h3>${x.id?'تعديل':''} ${K[x.kind]}</h3><div class="fg">
 ${x.kind==='transfer'?`<label class="f"><span>من</span><select id="tx_from">${opts(A,x.from,'— اختر —')}</select></label><label class="f"><span>إلى</span><select id="tx_to">${opts(A,x.to,'— اختر —')}</select></label>`:`<label class="f"><span>الحساب</span><select id="tx_acc">${opts(A,x.accountId,'— اختر —')}</select></label>`}
 <label class="f"><span>المبلغ (${esc(cur())}) *</span><input id="tx_amt" inputmode="decimal" value="${esc(x.amount??'')}"></label><label class="f"><span>التاريخ</span><input type="date" id="tx_date" value="${esc(x.date)}"></label></div>
 <label class="f"><span>${x.kind==='income'?'المصدر (مثل: راتب، أرباح)':'ملاحظة'}</span><input id="tx_note" value="${esc(x.note)}"></label>
 <div class="btns"><button class="btn pri" data-act="txSave" data-id="${esc(x.id||'')}" data-k="${x.kind}">حفظ</button>${x.id?`<button class="btn danger" data-act="txDel" data-id="${x.id}">${I('trash-2')} حذف</button>`:''}<button class="btn" data-act="close">إلغاء</button></div>`)}

/* ---------- مطابقة كشف البنك ---------- */
function csvRows(text){const lines=text.replace(/^﻿/,'').split(/\r?\n/).filter(l=>l.trim());if(!lines.length)return[];const hd=lines.slice(0,5).join('\n');const d=[',',';','\t','|'].sort((a,b)=>hd.split(b).length-hd.split(a).length)[0];
 return lines.map(l=>{const out=[];let cur='',q=false;for(let i=0;i<l.length;i++){const ch=l[i];if(q){if(ch==='"'&&l[i+1]==='"'){cur+='"';i++}else if(ch==='"')q=false;else cur+=ch}else if(ch==='"')q=true;else if(ch===d){out.push(cur.trim());cur=''}else cur+=ch}out.push(cur.trim());return out})}
async function xlsxRows(file){const z=await JSZip.loadAsync(file);const P=new DOMParser();const ssx=z.file('xl/sharedStrings.xml');const ss=ssx?[...P.parseFromString(await ssx.async('string'),'application/xml').getElementsByTagName('si')].map(si=>[...si.getElementsByTagName('t')].map(t=>t.textContent).join('')):[];
 const wb=P.parseFromString(await z.file('xl/workbook.xml').async('string'),'application/xml');const first=wb.getElementsByTagName('sheet')[0];let path='xl/worksheets/sheet1.xml';
 try{const rid=first.getAttribute('r:id')||first.getAttributeNS('http://schemas.openxmlformats.org/officeDocument/2006/relationships','id');const rel=P.parseFromString(await z.file('xl/_rels/workbook.xml.rels').async('string'),'application/xml');for(const r of rel.getElementsByTagName('Relationship'))if(r.getAttribute('Id')===rid){const t=r.getAttribute('Target');path=t.startsWith('/')?t.slice(1):'xl/'+t.replace(/^\.\//,'')}}catch(_){}
 const sh=P.parseFromString(await z.file(path).async('string'),'application/xml');const col=ref=>{const m=ref.match(/^[A-Z]+/)[0];let n=0;for(const ch of m)n=n*26+ch.charCodeAt(0)-64;return n-1};
 return[...sh.getElementsByTagName('row')].map(r=>{const out=[];for(const c of r.getElementsByTagName('c')){const t=c.getAttribute('t'),v=c.getElementsByTagName('v')[0];let val=t==='s'?ss[+(v&&v.textContent)]:t==='inlineStr'?[...c.getElementsByTagName('t')].map(x=>x.textContent).join(''):(v?v.textContent:'');out[col(c.getAttribute('r'))]=val==null?'':String(val)}return Array.from(out,x=>x==null?'':x)})}
const MON={jan:1,feb:2,mar:3,apr:4,may:5,jun:6,jul:7,aug:8,sep:9,oct:10,nov:11,dec:12};
function stDate(v){v=String(v||'').trim();if(!v)return '';const p2=n=>String(n).padStart(2,'0');
 if(/^\d{5}(\.\d+)?$/.test(v)){const d=new Date(Date.UTC(1899,11,30)+Math.floor(+v)*864e5);return d.toISOString().slice(0,10)}
 let m=v.match(/^(\d{4})[-\/.](\d{1,2})[-\/.](\d{1,2})/);if(m)return `${m[1]}-${p2(m[2])}-${p2(m[3])}`;
 m=v.match(/^(\d{1,2})[-\/.](\d{1,2})[-\/.](\d{2,4})/);if(m){const y=m[3].length===2?'20'+m[3]:m[3];return `${y}-${p2(m[2])}-${p2(m[1])}`}
 m=v.match(/^(\d{1,2})[-\s\/]([A-Za-z]{3})[A-Za-z]*[-\s\/,]+(\d{2,4})/);if(m&&MON[m[2].toLowerCase()]){const y=m[3].length===2?'20'+m[3]:m[3];return `${y}-${p2(MON[m[2].toLowerCase()])}-${p2(m[1])}`}return ''}
function stNum(v){let t=String(v??'').trim();if(!t)return null;const neg=/^\(.*\)$/.test(t)||/\bdr\b/i.test(t)||/^-/.test(t);t=t.replace(/[^\d.,]/g,'');if(!t)return null;if(/,\d{1,3}$/.test(t)&&!t.includes('.'))t=t.replace(/,(\d{1,3})$/,'.$1');t=t.replace(/,/g,'');const n=parseFloat(t);return isNaN(n)?null:(neg?-n:n)}
function parseStatement(rows){const R=[/date|تاريخ/i,/desc|narr|detail|particular|remark|البيان|التفاصيل|الوصف|الشرح/i,/debit|withdraw|مدين|سحب|مسحوب/i,/credit|deposit|دائن|إيداع|ايداع/i,/amount|المبلغ/i,/balance|الرصيد/i];
 let hi=-1,map=null;for(let i=0;i<Math.min(25,rows.length);i++){const r=rows[i].map(x=>String(x||''));const idx=R.map(re=>r.findIndex(c=>re.test(c)));if(idx[0]>=0&&(idx[2]>=0||idx[3]>=0||idx[4]>=0)){hi=i;map=idx;break}}
 if(hi<0)throw new Error('لم أتعرّف على أعمدة الكشف. يحتاج الملف أعمدة: التاريخ، والمبلغ (أو مدين ودائن).');
 const out=[];for(const r of rows.slice(hi+1)){const d=stDate(r[map[0]]);if(!d)continue;let amt=null;
  if(map[2]>=0||map[3]>=0){const dr=map[2]>=0?stNum(r[map[2]]):null,cr=map[3]>=0?stNum(r[map[3]]):null;if(dr==null&&cr==null)continue;amt=r3((cr?Math.abs(cr):0)-(dr?Math.abs(dr):0))}else{amt=stNum(r[map[4]]);if(amt==null)continue}
  if(!amt)continue;out.push({date:d,desc:String(map[1]>=0?r[map[1]]:'').trim().slice(0,120),amt:r3(amt),bal:map[5]>=0?stNum(r[map[5]]):null})}
 return out}
function reconMatch(accId,st){const a=byIdAny('accounts',accId);const all=allMoves();const mine=all.filter(m=>m.acc===accId),free=all.filter(m=>!m.acc&&m.cat!=='tx');const used=new Set();
 const res=st.map(row=>{let best=null,bd=99;for(const pool of [mine,free]){for(const m of pool){if(used.has(m.key)||Math.abs(m.amt-row.amt)>0.0005)continue;const dd=Math.abs((new Date(m.date)-new Date(row.date))/864e5);if(dd<=5&&dd<bd){bd=dd;best=m}}if(best)break}
  if(best)used.add(best.key);return{...row,m:best,free:!!(best&&!best.acc)}});
 const from=st.map(r=>r.date).sort()[0],to=st.map(r=>r.date).sort().pop();const missing=mine.filter(m=>!used.has(m.key)&&m.date>=from&&m.date<=to&&accCounts(a,m));
 const lastBal=[...st].reverse().find(r=>r.bal!=null);let calc=null;if(lastBal){calc=num(a.openingBalance);for(const m of mine)if(accCounts(a,m)&&m.date<=lastBal.date)calc=r3(calc+m.amt)}
 return{accId,rows:res,missing,from,to,lastBal,calc}}
function vRecon(){const R=window._recon;if(!R)return{title:'مطابقة كشف البنك',back:true,tab:'more',html:'<div class="card empty">افتح حساباً واختر «مطابقة كشف البنك».</div>'};const a=byIdAny('accounts',R.accId);
 const mt_=R.rows.filter(r=>r.m),un=R.rows.filter(r=>!r.m),fr=mt_.filter(r=>r.free);const diff=R.lastBal&&R.calc!=null?r3(R.lastBal.bal-R.calc):null;
 return{title:'مطابقة: '+(a?a.name:''),back:true,tab:'more',html:`<div class="grid"><div class="stat"><div class="l">حركات الكشف</div><div class="v">${R.rows.length}</div><div class="small muted">${esc(R.from)} ← ${esc(R.to)}</div></div>
 <div class="stat"><div class="l">مطابقة</div><div class="v" style="color:var(--ok)">${mt_.length}</div>${fr.length?`<div class="small muted">${fr.length} منها بلا حساب، تُعيَّن لهذا الحساب</div>`:''}</div>
 <div class="stat"><div class="l">في الكشف وغير مسجلة</div><div class="v" style="color:${un.length?'var(--warn)':'var(--ink)'}">${un.length}</div></div><div class="stat"><div class="l">مسجلة وليست في الكشف</div><div class="v" style="color:${R.missing.length?'var(--bad)':'var(--ink)'}">${R.missing.length}</div></div></div>
 ${diff!=null?`<div class="hint ${Math.abs(diff)<0.0005?'info':'warn'} small">رصيد الكشف في ${esc(R.lastBal.date)}: <b>${M(R.lastBal.bal)}</b> · رصيد البرنامج في التاريخ نفسه: <b>${M(R.calc)}</b>${Math.abs(diff)<0.0005?' · <b>متطابقان</b>':` · الفرق <b>${M(diff)}</b>`}</div>`:''}
 ${fr.length?`<div class="btns" style="margin:0 0 10px"><button class="btn pri" data-act="reconAssign">${I('check')} تعيين ${fr.length} عملية مطابقة لهذا الحساب</button></div>`:''}
 <div class="card"><div class="hdr"><h3>في الكشف وغير مسجلة في البرنامج (${un.length})</h3>${un.length?`<button class="btn sm pri" data-act="reconAddAll">إضافة الكل</button>`:''}</div>${un.length?un.map((r,i)=>`<div class="li" style="cursor:default"><div class="grow"><div class="t">${esc(r.desc||'—')}</div><div class="small muted">${esc(r.date)}</div></div><b style="color:${r.amt>0?'var(--ok)':'var(--ink)'}">${r.amt>0?'+':'−'}${fmt(Math.abs(r.amt))}</b><button class="btn sm" data-act="reconAdd" data-i="${R.rows.indexOf(r)}">${r.amt<0?'إضافة كمصروف':'إضافة كدخل'}</button></div>`).join(''):'<div class="small muted">كل حركات الكشف موجودة في البرنامج.</div>'}</div>
 <div class="card"><h3>مسجلة في البرنامج وليست في الكشف (${R.missing.length})</h3>${R.missing.length?R.missing.map(m=>`<div class="li" ${m.h?`data-act="open" data-h="${m.h}"`:''}><div class="grow"><div class="t">${esc(m.t)}</div><div class="small muted">${esc(m.date)} · قد تكون غير مصروفة بعد، أو مسجلة على الحساب الخطأ، أو مكررة</div></div><b>${m.amt>0?'+':'−'}${fmt(Math.abs(m.amt))}</b></div>`).join(''):'<div class="small muted">لا توجد.</div>'}</div>
 <div class="card"><h3>المطابقة (${mt_.length})</h3>${mt_.slice(0,200).map(r=>`<div class="li" ${r.m.h?`data-act="open" data-h="${r.m.h}"`:''}><span class="dg ok">${I('check')}</span><div class="grow"><div class="t">${esc(r.desc||'—')}</div><div class="small muted">${esc(r.date)} ← ${esc(r.m.t)} (${esc(r.m.date)})${r.free?' · <b>بلا حساب</b>':''}</div></div><b>${fmt(r.amt)}</b></div>`).join('')}</div>`}}

/* ================= ربحية العقارات ================= */
function vProps(q){const Y=q.y||today().slice(0,4);const names=propNames();const isCur=Y===today().slice(0,4);const mEl=isCur?+today().slice(5,7):12;
 const rows=names.map(n=>{const rs=live('rentals').filter(r=>r.propertyName===n);let inc=0,due=0,occ=0;
  for(const r of rs){const c=rentCalc(r);inc+=(r.payments||[]).filter(p=>(p.date||'').startsWith(Y)).reduce((t,p)=>t+num(p.amount),0);due+=c.due.filter(d=>d.startsWith(Y)).length*c.amt;
   for(let m=1;m<=mEl;m++){const ms=`${Y}-${String(m).padStart(2,'0')}`;const st=ms+'-01',en=ms+'-31';if((r.startDate||'')<=en&&(!r.endedAt||r.endedAt>=st)&&(!r.endDate||r.endDate>=st))occ++}}
  const units=new Set(rs.map(r=>r.unitName||r.id)).size;const exp=live('invoices').filter(i=>i.propertyName===n&&(i.date||'').startsWith(Y)&&i.status!=='commitment').reduce((t,i)=>t+loc(i),0);
  const val=live('wealth').filter(w=>w.kind==='asset'&&w.propertyName===n).reduce((t,w)=>t+num(w.value),0);const net=r3(inc-exp);const ann=net*(12/Math.max(1,mEl));
  return{n,units,inc:r3(inc),due:r3(due),exp:r3(exp),net,occ:units?occ/(units*mEl)*100:0,col:due?inc/due*100:null,val,yld:val?ann/val*100:null}}).sort((a,b)=>b.net-a.net);
 const T=k=>r3(rows.reduce((t,r)=>t+r[k],0));const yrs=[...new Set([today().slice(0,4),...live('rentals').flatMap(r=>(r.payments||[]).map(p=>(p.date||'').slice(0,4))).filter(Boolean)])].sort().reverse();
 return{title:'ربحية العقارات',back:true,tab:'more',html:`<div class="row" style="margin-bottom:12px;align-items:center;gap:8px"><span class="small muted">السنة</span><div class="seg" style="margin:0">${yrs.slice(0,5).map(y=>`<button data-act="open" data-h="#/props?y=${y}" class="${y===Y?'on':''}">${y}</button>`).join('')}</div></div>
 ${names.length?`<div class="grid"><div class="stat"><div class="l">دخل الإيجارات</div><div class="v" style="color:var(--ok)">${M(T('inc'))}</div></div><div class="stat"><div class="l">مصروفات العقارات</div><div class="v">${M(T('exp'))}</div></div><div class="stat"><div class="l">صافي الدخل</div><div class="v" style="color:${T('net')<0?'var(--bad)':'var(--ink)'}">${M(T('net'))}</div></div></div>
 <div class="card"><div class="scrollx"><table class="t"><tr><th>العقار</th><th>الوحدات</th><th>الإشغال</th><th>المحصّل</th><th>نسبة التحصيل</th><th>المصروفات</th><th>الصافي</th><th>العائد السنوي</th></tr>
 ${rows.map(r=>`<tr data-act="open" data-h="#/rents" style="cursor:pointer"><td><b>${esc(r.n)}</b></td><td>${r.units}</td><td>${Math.round(r.occ)}%</td><td>${M(r.inc)}</td><td>${r.col==null?'—':Math.round(r.col)+'%'}</td><td>${M(r.exp)}</td><td><b style="color:${r.net<0?'var(--bad)':'var(--ink)'}">${M(r.net)}</b></td><td>${r.yld==null?'<span class="small muted">أضف قيمة العقار</span>':r.yld.toFixed(1)+'%'}</td></tr>`).join('')}</table></div></div>
 <div class="small muted">المصروفات: الفواتير المحدد فيها «العقار» (ومنها الفواتير الشهرية المرتبطة به). العائد = الصافي السنوي ÷ قيمة العقار المسجلة في «صافي الثروة» مع ربطها بالعقار.${isCur?' السنة الحالية تُحسب حتى اليوم، والعائد مُقدَّر سنوياً.':''}</div>`
 :`<div class="card empty">سجّل عقود الإيجار أولاً لتظهر ربحية كل عقار.</div>`}`}}

/* ================= أعمار المتأخرات ================= */
const AGE=[['0–30 يوماً',30],['31–60',60],['61–90',90],['أكثر من 90',1e9]];
function agingData(){const rows={};const add=(key,name,type,h,age,amt)=>{if(amt<=0.0005)return;const r=rows[key]||(rows[key]={name,type,h,b:[0,0,0,0],tot:0,max:0});const i=AGE.findIndex(x=>age<=x[1]);r.b[i]=r3(r.b[i]+amt);r.tot=r3(r.tot+amt);r.max=Math.max(r.max,age)};
 for(const r of live('rentals')){const c=rentCalc(r);for(const x of c.sched)if(x.st!=='paid'){const age=Math.max(0,-dayDiff(x.d));add('r:'+r.id,r.tenantName+' · '+rentUnit(r),'إيجار','#/rent/'+r.id,age,r3(x.amt-x.paid))}}
 for(const r of live('receivables')){if(r.status==='written_off')continue;const c=recCalc(r);if(c.remaining<=0)continue;
  if((r.installments||[]).length){let cum=0;for(const it of [...r.installments].sort((a,b)=>(a.dueDate||'').localeCompare(b.dueDate||''))){cum+=num(it.amount);if(!it.dueDate||dayDiff(it.dueDate)>0)continue;const un=r3(Math.min(num(it.amount),Math.max(0,cum-c.paid)));add('d:'+r.id,r.debtorName,'دين','#/debt/'+r.id,-dayDiff(it.dueDate),un)}}
  else if(r.dueDate&&dayDiff(r.dueDate)<=0)add('d:'+r.id,r.debtorName,'دين','#/debt/'+r.id,-dayDiff(r.dueDate),c.remaining)}
 for(const c of live('cheques'))if(c.status==='bounced'&&c.dir!=='out'&&!c.rentalId&&!c.receivableId)add('q:'+c.id,c.party,'شيك مرتجع','#/cheques',Math.max(0,-dayDiff(c.dueDate)),num(c.amount));
 return Object.values(rows).sort((a,b)=>b.max-a.max||b.tot-a.tot)}
function vAging(){const rows=agingData();const B=[0,1,2,3].map(i=>r3(rows.reduce((t,r)=>t+r.b[i],0)));const tot=r3(B.reduce((a,b)=>a+b,0));const cls=['ok','warn','o','bad'];
 return{title:'أعمار المتأخرات',back:true,tab:'more',html:`<div class="hint info small">المبالغ المستحقة لك ولم تُحصَّل، مقسّمة حسب مدة التأخير. ابدأ المتابعة من الأقدم.</div>
 <div class="grid">${AGE.map((a,i)=>`<div class="stat"><div class="l">${a[0]}</div><div class="v" style="color:${i>=2?'var(--bad)':i===1?'var(--warn)':'var(--ink)'}">${M(B[i])}</div><div class="small muted">${tot?Math.round(B[i]/tot*100):0}%</div></div>`).join('')}</div>
 ${tot?`<div class="agebar">${B.map((v,i)=>v?`<i class="${cls[i]}" style="width:${v/tot*100}%" title="${AGE[i][0]}: ${esc(mt(v))}"></i>`:'').join('')}</div>`:''}
 <div class="btns" style="margin:8px 0 12px">${rows.length?`<button class="btn" data-act="agingXlsx">${I('file-spreadsheet')} Excel</button>`:''}</div>
 <div class="card">${rows.length?`<div class="scrollx"><table class="t"><tr><th>الجهة</th><th>النوع</th>${AGE.map(a=>`<th>${a[0]}</th>`).join('')}<th>الإجمالي</th><th>أقدم تأخير</th></tr>${rows.map(r=>`<tr data-act="open" data-h="${r.h}" style="cursor:pointer"><td><b>${esc(r.name)}</b></td><td>${esc(r.type)}</td>${r.b.map((v,i)=>`<td style="${v&&i>=2?'color:var(--bad)':''}">${v?fmt(v):'—'}</td>`).join('')}<td><b>${fmt(r.tot)}</b></td><td>${r.max} يوم</td></tr>`).join('')}
 <tr style="font-weight:700"><td colspan="2">الإجمالي</td>${B.map(v=>`<td>${fmt(v)}</td>`).join('')}<td>${fmt(tot)}</td><td></td></tr></table></div>`:'<div class="empty small">لا توجد متأخرات. ممتاز.</div>'}</div>`}}

/* ================= ضريبة القيمة المضافة ================= */
function vatData(Q){const [y,q]=Q.split('-Q').map(Number);const from=`${y}-${String((q-1)*3+1).padStart(2,'0')}-01`,to=`${y}-${String(q*3).padStart(2,'0')}-31`;const inR=d=>d>=from&&d<=to;
 const ins=live('invoices').filter(i=>i.status!=='commitment'&&inR(i.date||'')&&num(i.taxAmount)>0).map(i=>({i,vat:r3(num(i.taxAmount)*rate(i)),base:r3((i.subtotalAmount!=null?num(i.subtotalAmount):num(i.totalAmount)-num(i.taxAmount))*rate(i))}));
 const outs=[];for(const r of live('rentals'))if(num(r.vatRate)>0)for(const p of r.payments||[])if(inR(p.date||'')){const g=num(p.amount);const v=r3(g*num(r.vatRate)/(100+num(r.vatRate)));outs.push({r,p,gross:g,vat:v,base:r3(g-v)})}
 const inV=r3(ins.reduce((t,x)=>t+x.vat,0)),outV=r3(outs.reduce((t,x)=>t+x.vat,0));return{Q,from,to,ins,outs,inV,outV,net:r3(outV-inV)}}
function vVat(q){const cq=`${today().slice(0,4)}-Q${Math.ceil(+today().slice(5,7)/3)}`;const Q=q.q||cq;const d=vatData(Q);const qs=[];{let [y,n]=cq.split('-Q').map(Number);for(let k=0;k<6;k++){qs.push(`${y}-Q${n}`);n--;if(!n){n=4;y--}}}
 return{title:'ضريبة القيمة المضافة',back:true,tab:'more',html:`<div class="row" style="margin-bottom:12px;align-items:center;gap:8px;flex-wrap:wrap"><span class="small muted">الربع</span><div class="seg" style="margin:0">${qs.map(x=>`<button data-act="open" data-h="#/vat?q=${x}" class="${x===Q?'on':''}">${x.replace('-Q',' ر')}</button>`).join('')}</div></div>
 <div class="grid"><div class="stat"><div class="l">ضريبة المخرجات (المحصّلة)</div><div class="v">${M(d.outV)}</div><div class="small muted">${d.outs.length} دفعة إيجار تجاري</div></div>
 <div class="stat"><div class="l">ضريبة المدخلات (المدفوعة)</div><div class="v">${M(d.inV)}</div><div class="small muted">${d.ins.length} فاتورة</div></div>
 <div class="stat"><div class="l">${d.net>=0?'الصافي المستحق للدفع':'الصافي القابل للاسترداد'}</div><div class="v" style="color:${d.net>0?'var(--warn)':'var(--ok)'}">${M(Math.abs(d.net))}</div><div class="small muted">${esc(d.from)} ← ${esc(d.to)}</div></div></div>
 <div class="btns" style="margin:0 0 12px"><button class="btn" data-act="vatXlsx" data-q="${Q}">${I('file-spreadsheet')} Excel</button></div>
 <div class="card"><h3>ضريبة المدخلات: الفواتير المسجّل فيها مبلغ الضريبة</h3>${d.ins.length?`<div class="scrollx"><table class="t"><tr><th>التاريخ</th><th>المورد</th><th>رقم الفاتورة</th><th>قبل الضريبة</th><th>الضريبة</th></tr>${d.ins.sort((a,b)=>(a.i.date||'').localeCompare(b.i.date||'')).map(x=>`<tr data-act="open" data-h="#/inv/${x.i.id}" style="cursor:pointer"><td class="nw">${esc(x.i.date)}</td><td>${esc(x.i.vendorName||'—')}</td><td dir="ltr">${esc(x.i.invoiceNumber||'')}</td><td>${fmt(x.base)}</td><td>${fmt(x.vat)}</td></tr>`).join('')}</table></div>`:'<div class="small muted">لا توجد فواتير بضريبة مسجلة في هذا الربع. أدخل «الضريبة» في الوضع التفصيلي للفاتورة لتظهر هنا.</div>'}</div>
 <div class="card"><h3>ضريبة المخرجات: الإيجارات التجارية</h3>${d.outs.length?`<div class="scrollx"><table class="t"><tr><th>التاريخ</th><th>المستأجر</th><th>المستلم</th><th>الضريبة</th></tr>${d.outs.map(x=>`<tr><td class="nw">${esc(x.p.date)}</td><td>${esc(x.r.tenantName)} · ${esc(rentUnit(x.r))}</td><td>${fmt(x.gross)}</td><td>${fmt(x.vat)}</td></tr>`).join('')}</table></div>`:'<div class="small muted">لا توجد. لتفعيلها على إيجار تجاري: عدّل العقد وفعّل «خاضع لضريبة القيمة المضافة».</div>'}</div>
 <div class="small muted">تقرير مساعد لتجهيز الإقرار، وليس إقراراً رسمياً. راجع متطلبات جهاز الضرائب أو محاسبك قبل التقديم.</div>`}}
"""
rep("\n/* ================= التنبيهات الذكية ================= */", MOD + "\n/* ================= التنبيهات الذكية ================= */")

# ---------- معالجات ----------
rep(" dismissAlert:async el=>{", r""" accNew:el=>accModal(null,el.dataset.t),accEdit:el=>accModal(byIdAny('accounts',el.dataset.id)),
 accSave:async el=>{const name=$('#ac_name').value.trim(),ov=$('#ac_open').value.trim();if(!name||ov==='')return toast('أدخل اسم الحساب ورصيده الحالي');const type=$('#ac_type').value;const old=el.dataset.id?byIdAny('accounts',el.dataset.id):null;
  const defs=$$('[data-acdef]').filter(x=>x.checked).map(x=>x.dataset.acdef);const ob=r3(num(ov))*(type==='card'?-1:1);
  const a={...(old||{id:uid('acc')}),name,type,bankName:$('#ac_bank').value.trim(),last4:$('#ac_last4').value.trim(),openingBalance:type==='card'?-Math.abs(ob):ob,openingDate:$('#ac_date').value||today(),defaultFor:defs};
  for(const o of live('accounts'))if(o.id!==a.id&&(o.defaultFor||[]).some(d=>defs.includes(d)))await save('accounts',{...o,defaultFor:(o.defaultFor||[]).filter(d=>!defs.includes(d))});
  await commit('accounts',a,'تم حفظ الحساب');closeModal();go('#/account/'+a.id)},
 accArchive:async el=>{const a=byIdAny('accounts',el.dataset.id);await commit('accounts',{...a,archived:!a.archived},a.archived?'أُلغيت الأرشفة':'أُرشف الحساب');closeModal();go('#/accounts')},
 accAdjust:async el=>{const a=byIdAny('accounts',el.dataset.id);const cur_=accBalances()[a.id]||0;const v=await ask(`رصيد «${esc(a.name)}» في البرنامج ${mt(cur_)}. أدخل الرصيد الفعلي الآن (من البنك أو المحفظة)، وسيُسجَّل الفرق كتسوية:`,{ok:'تسوية',input:{ph:String(cur_)}});if(v==null||String(v).trim()==='')return;
  const d=r3(num(v)-cur_);if(Math.abs(d)<0.0005)return toast('الرصيد مطابق، لا حاجة للتسوية');await commit('txns',{id:uid('tx'),kind:'adjust',accountId:a.id,amount:d,date:today(),note:`من ${fmt(cur_)} إلى ${fmt(num(v))}`},'تمت التسوية');rerender()},
 txNew:el=>{if(!accs().length)return toast('أضف حساباً أولاً');txModal(null,el.dataset.k,el.dataset.acc)},txEdit:el=>{const x=byId('txns',el.dataset.id);if(x)txModal(x,x.kind)},
 txSave:async el=>{const k=el.dataset.k;const amt=r3(num($('#tx_amt').value));if(!amt||(k!=='adjust'&&amt<0))return toast('أدخل مبلغاً صحيحاً');const old=el.dataset.id?byId('txns',el.dataset.id):null;const x={...(old||{id:uid('tx'),kind:k}),amount:amt,date:$('#tx_date').value||today(),note:$('#tx_note').value.trim()};
  if(k==='transfer'){x.from=$('#tx_from').value;x.to=$('#tx_to').value;if(!x.from||!x.to||x.from===x.to)return toast('اختر حسابين مختلفين')}else{x.accountId=$('#tx_acc').value;if(!x.accountId)return toast('اختر الحساب')}
  await commit('txns',x,'تم الحفظ');closeModal();rerender()},
 txDel:async el=>{if(!await ask('حذف هذا القيد؟',{ok:'حذف',danger:true}))return;await softDelete('txns',el.dataset.id,'تم الحذف');closeModal();rerender()},
 asgAuto:async()=>{const un=unassignedMoves();let n=0;for(const m of un){const a=defAcc(m.meth||'cash');if(a){await setMoveAcc(m.key,a);n++}}toast(`عُيّنت ${n} عملية`);rerender()},
 reconAssign:async()=>{const R=window._recon;let n=0;for(const r of R.rows)if(r.m&&r.free){await setMoveAcc(r.m.key,R.accId);r.free=false;r.m.acc=R.accId;n++}toast(`عُيّنت ${n} عملية للحساب`);rerender()},
 reconAdd:async el=>{const R=window._recon;const r=R.rows[+el.dataset.i];await reconAddRow(R,r);rerender()},
 reconAddAll:async()=>{const R=window._recon;const un=R.rows.filter(r=>!r.m);if(!await ask(`إضافة ${un.length} حركة من الكشف إلى البرنامج؟ المصروفات تُضاف كفواتير «تحتاج مراجعة» لتصنيفها لاحقاً.`,{ok:'إضافة'}))return;for(const r of un)await reconAddRow(R,r);toast('تمت الإضافة');rerender()},
 agingXlsx:async()=>{const rows=agingData();const A=[['الجهة','النوع',...AGE.map(a=>a[0]),'الإجمالي','أقدم تأخير (يوم)'],...rows.map(r=>[r.name,r.type,...r.b,r.tot,r.max])];deliver(await buildXlsx([{name:'أعمار المتأخرات',rows:A}]),`aging_${stamp()}.xlsx`)},
 vatXlsx:async el=>{const d=vatData(el.dataset.q);deliver(await buildXlsx([{name:'ملخص',rows:[['الربع',d.Q],['من',d.from],['إلى',d.to],['ضريبة المخرجات',d.outV],['ضريبة المدخلات',d.inV],['الصافي',d.net]]},
  {name:'المدخلات',rows:[['التاريخ','المورد','رقم الفاتورة','قبل الضريبة','الضريبة'],...d.ins.map(x=>[x.i.date,x.i.vendorName||'',x.i.invoiceNumber||'',x.base,x.vat])]},
  {name:'المخرجات',rows:[['التاريخ','المستأجر','الوحدة','المستلم','الضريبة'],...d.outs.map(x=>[x.p.date,x.r.tenantName,rentUnit(x.r),x.gross,x.vat])]}]),`vat_${d.Q}.xlsx`)},
 dismissAlert:async el=>{""")
rep(" if(t.id==='st_err'){", r""" if(t.dataset.asg){if(t.value){await setMoveAcc(t.dataset.asg,t.value);toast('تم التعيين');const li=t.closest('.li');if(li)li.remove()}return}
 if(t.dataset.recon&&t.files[0]){const f=t.files[0];t.value='';toast('جارٍ قراءة الكشف…');
  try{let rows;if(/\.xlsx$/i.test(f.name))rows=await xlsxRows(f);else{const buf=await f.arrayBuffer();let txt=new TextDecoder('utf-8').decode(buf);if(txt.includes('�'))txt=new TextDecoder('windows-1256').decode(buf);rows=csvRows(txt)}
   const st=parseStatement(rows);if(!st.length)return toast('لم أجد حركات في الملف');window._recon=reconMatch(t.dataset.recon,st);go('#/recon')}catch(e){toast(''+(e.message||e))}return}
 if(t.id==='st_err'){""")

MOD2 = r"""
async function reconAddRow(R,r){if(r.m)return;const a=byIdAny('accounts',R.accId);
 if(r.amt<0){const id=uid('inv');await save('invoices',{id,vendorId:null,vendorName:(r.desc||'').slice(0,60),category:'',invoiceNumber:'',date:r.date,totalAmount:-r.amt,subtotalAmount:null,taxAmount:null,currency:S.settings.currency,exchangeRate:1,paymentMethod:a&&a.type==='cash'?'cash':'bank_transfer',status:'paid',needsReview:true,tags:['من كشف البنك'],pettyCashId:null,accountId:R.accId,allocations:[],warranty:{hasWarranty:false},attachments:[],notes:r.desc||''});r.m={key:'inv:'+id,t:r.desc,date:r.date,acc:R.accId}}
 else{const id=uid('tx');await save('txns',{id,kind:'income',accountId:R.accId,amount:r.amt,date:r.date,note:r.desc||'إيداع'});r.m={key:'tx:'+id,t:r.desc,date:r.date,acc:R.accId}}}
"""
rep("\n/* ================= ربحية العقارات ================= */", MOD2 + "\n/* ================= ربحية العقارات ================= */")

# روابط مؤقتة في «المزيد» (المرحلة الثالثة تعيد تنظيمها)
rep("""['#/diag','shield-check','فحص الجهاز',""", """['#/accounts','landmark','الحسابات والأرصدة','رصيد كل حساب تلقائياً، والتحويلات، ومطابقة كشف البنك'],['#/props','house','ربحية العقارات','الدخل والمصروفات والإشغال والعائد لكل عقار'],['#/aging','hourglass','أعمار المتأخرات','من تأخر وكم ومنذ متى'],['#/vat','file-text','ضريبة القيمة المضافة','ملخص ربع سنوي للمدخلات والمخرجات'],['#/diag','shield-check','فحص الجهاز',""")

CSS = r"""
/* ===== الحسابات والتقارير ===== */
.agebar{display:flex;height:12px;border-radius:6px;overflow:hidden;background:var(--line);margin-top:4px}.agebar i{display:block;height:100%}.agebar i.ok{background:#7cc4a4}.agebar i.warn{background:var(--warn)}.agebar i.o{background:#e1773d}.agebar i.bad{background:var(--bad)}
.chips label.chip{display:inline-flex;align-items:center;gap:6px;cursor:pointer}.chips label.chip input{margin:0}
"""
i = s.index('</style>'); s = s[:i] + CSS + s[i:]
open(P, 'w', encoding='utf8').write(s)
print('ok fin')

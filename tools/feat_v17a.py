#!/usr/bin/env python3
# 1.7 (أ): النموذج المشترك + الشيكات المؤجلة + عقود المقاولين ومحجوزات الضمان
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
rep("'recurring','rentals','users'];", "'recurring','rentals','cheques','contracts','wealth','users'];")
rep("recurring:[],rentals:[],users:[],syncLog:[],", "recurring:[],rentals:[],cheques:[],contracts:[],wealth:[],users:[],syncLog:[],")
rep("indexedDB.open('fawateer_db',5)", "indexedDB.open('fawateer_db',6)")
rep("rentals:'عقود الإيجار',users:'المستخدمون'}", "rentals:'عقود الإيجار',cheques:'الشيكات',contracts:'عقود المقاولين',wealth:'الأصول والالتزامات',users:'المستخدمون'}")
rep("rentals:F_?S.rentals:[]}}", "rentals:F_?S.rentals:[],cheques:F_?S.cheques:[],contracts:F_?S.contracts:[],wealth:F_?S.wealth:[]}}")
rep("'seqResetV16','bioLock','welcomeSeen'];", "'seqResetV16','seqResetV17','bioLock','welcomeSeen','notifs','notifHour','notifAsked'];")
rep("if(!S.settings.seqResetV16){S.settings.seqResetV15=1;S.settings.seqResetV16=1;", "if(!S.settings.seqResetV17){S.settings.seqResetV15=1;S.settings.seqResetV16=1;S.settings.seqResetV17=1;")
rep("for(const r of S.rentals||[])if(!r.purged){for(const a of r.attachments||[])s.add(a.fileName);for(const p of r.payments||[])if(p.attachmentFileName)s.add(p.attachmentFileName)}return s}",
    "for(const r of S.rentals||[])if(!r.purged){for(const a of r.attachments||[])s.add(a.fileName);for(const p of r.payments||[])if(p.attachmentFileName)s.add(p.attachmentFileName)}\n for(const c of S.cheques||[])if(!c.purged&&c.attachmentFileName)s.add(c.attachmentFileName);return s}")
rep("for(const r of data.rentals||[]){for(const a of r.attachments||[])s.add(a.fileName);for(const p of r.payments||[])if(p.attachmentFileName)s.add(p.attachmentFileName)}return[...s]}",
    "for(const r of data.rentals||[]){for(const a of r.attachments||[])s.add(a.fileName);for(const p of r.payments||[])if(p.attachmentFileName)s.add(p.attachmentFileName)}for(const c of data.cheques||[])if(c.attachmentFileName)s.add(c.attachmentFileName);return[...s]}")
rep("const TRASH_NAME=(c,r)=>c==='recurring'?",
    "const TRASH_NAME=(c,r)=>c==='cheques'?`شيك ${r.number||''} · ${r.party||''}`:c==='contracts'?`عقد مقاول: ${r.contractor||''}`:c==='wealth'?`${r.name||''}`:c==='recurring'?")
# rentCalc يعرض جدول التغطية الكامل (للتوقعات)
rep("return{amt,due,sched,paid,arrears:Math.max(0,arrears),dueTotal,status,lateDays,payCover,next,advance,paidThrough,firstUnpaid,grace}}",
    "return{amt,due,sched,paid,arrears:Math.max(0,arrears),dueTotal,status,lateDays,payCover,next,advance,paidThrough,firstUnpaid,grace,cov}}")
rep("return{amt,due:[],sched:[],paid:0,arrears:0,dueTotal:0,status:r.endedAt?'ended':'ok',lateDays:0,payCover:{},next:null,advance:0};",
    "return{amt,due:[],sched:[],paid:0,arrears:0,dueTotal:0,status:r.endedAt?'ended':'ok',lateDays:0,payCover:{},next:null,advance:0,cov:[]};")

# ---------- الموجّه والتنقل ----------
rep("case 'rents':v=vRents(q);break;",
    "case 'rents':v=vRents(q);break;case 'cheques':v=vCheques(q);break;case 'contracts':v=vContracts();break;case 'contract':v=vContract(parts[1]);break;case 'wealth':v=vWealth();break;case 'forecast':v=vForecast();break;")
rep("""['bills','bills,recurring','calendar-check','الفواتير الشهرية',''],""",
    """['bills','bills,recurring','calendar-check','الفواتير الشهرية',''],['cheques','cheques','wallet-cards','الشيكات',''],['contracts','contracts,contract','hammer','عقود المقاولين',''],['forecast','forecast,wealth','trending-up','السيولة والثروة',''],""")
rep("""['#/bills','calendar-check','الفواتير الشهرية',""",
    """['#/forecast','trending-up','توقّع السيولة و«ماذا لو»','رصيدك المتوقع للأشهر القادمة وأثر القرارات قبل اتخاذها'],['#/wealth','scale','صافي الثروة','ما تملك وما عليك وتطوره شهراً بعد شهر'],['#/cheques','wallet-cards','الشيكات المؤجلة',`${live('cheques').filter(c=>['held','deposited'].includes(c.status)).length} شيك قيد التحصيل أو الصرف`],['#/contracts','hammer','عقود المقاولين','الدفع مقابل نسبة الإنجاز، ومحجوزات الضمان'],['#/bills','calendar-check','الفواتير الشهرية',""")

MOD = r"""
/* ================= الشيكات المؤجلة ================= */
const CHQ_ST={in:{held:['لديك، لم يُودَع','gray'],deposited:['مودَع، بانتظار التحصيل','vio'],cleared:['محصَّل','ok'],bounced:['مرتجع','bad'],cancelled:['مُعاد / ملغى','gray']},
 out:{held:['صادر، لم يُصرف','warn'],cleared:['صُرف','ok'],bounced:['مرتجع','bad'],cancelled:['ملغى','gray']}};
const chqSt=c=>(CHQ_ST[c.dir]||CHQ_ST.in)[c.status]||['—','gray'];
const chqOpen=c=>['held','deposited'].includes(c.status);
let CQD='in',CQF='open';
function chqLinkName(c){const r=c.rentalId&&byIdAny('rentals',c.rentalId),d=c.receivableId&&byIdAny('receivables',c.receivableId),k=c.contractId&&byIdAny('contracts',c.contractId);
 return r?`إيجار ${rentUnit(r)}`:d?`دين: ${d.debtorName||''}`:k?`عقد مقاول: ${k.contractor}`:''}
function chqRow(c){const st=chqSt(c),dd=dayDiff(c.dueDate);const soon=chqOpen(c)&&dd!=null&&dd<=(c.dir==='out'?3:1);
 return `<div class="li" style="cursor:default"><div class="thumb" ${c.attachmentFileName?`data-thumb="${esc(c.attachmentFileName)}" data-act="view" data-fn="${esc(c.attachmentFileName)}" style="cursor:zoom-in"`:''}>${I('wallet-cards')}</div>
 <div class="grow"><div class="t">${esc(c.party||'—')} <span class="small muted" dir="ltr">#${esc(c.number||'')}</span></div>
 <div class="small muted">${esc(c.bank||'')}${c.bank?' · ':''}تاريخ الشيك <span class="nw">${esc(c.dueDate||'—')}</span>${soon?` · <b style="color:${dd<0?'var(--bad)':'var(--warn)'}">${dd<0?`فات ${-dd} يوم`:dd===0?'اليوم':`بعد ${dd} يوم`}</b>`:''}${chqLinkName(c)?' · '+esc(chqLinkName(c)):''}</div></div>
 <div class="bamt"><b>${M(num(c.amount))}</b></div><span class="badge ${st[1]}">${st[0]}</span>
 <div class="btns" style="margin:0">${chqActions(c)}<button class="btn sm" data-act="chqEdit" data-id="${c.id}" title="تعديل">${I('pencil')}</button></div></div>`}
function chqActions(c){const b=(v,t,cls='')=>`<button class="btn sm ${cls}" data-act="chqSet" data-id="${c.id}" data-v="${v}">${t}</button>`;
 if(c.dir==='out')return c.status==='held'?b('cleared','تم الصرف','pri')+b('bounced','مرتجع','danger'):c.status==='bounced'?b('held','أُعيد إصداره'):'';
 return c.status==='held'?b('deposited','إيداع','pri')+b('cleared','تحصيل مباشر'):c.status==='deposited'?b('cleared','تم التحصيل','pri')+b('bounced','مرتجع','danger'):c.status==='bounced'?b('deposited','إعادة إيداع')+b('cancelled','أُعيد للمستأجر'):''}
function vCheques(q){if(q.dir)CQD=q.dir==='out'?'out':'in';const all=live('cheques');const td=today(),me=today().slice(0,7);
 const inOpen=all.filter(c=>c.dir!=='out'&&chqOpen(c)),outOpen=all.filter(c=>c.dir==='out'&&chqOpen(c)),bounced=all.filter(c=>c.status==='bounced');
 const sum=a=>r3(a.reduce((t,c)=>t+num(c.amount),0));const dueM=inOpen.filter(c=>c.status==='held'&&(c.dueDate||'')<=me+'-31');
 const list=all.filter(c=>(c.dir||'in')===CQD).filter(c=>CQF==='all'||(CQF==='open'?chqOpen(c):c.status===CQF)).sort((a,b)=>(a.dueDate||'').localeCompare(b.dueDate||''));
 const cnt=f=>all.filter(c=>(c.dir||'in')===CQD).filter(c=>f==='all'||(f==='open'?chqOpen(c):c.status===f)).length;
 return{title:'الشيكات المؤجلة',tab:'more',html:`<div class="grid">
 <div class="stat"><div class="l">شيكات واردة لم تُحصَّل</div><div class="v">${M(sum(inOpen))}</div><div class="small muted">${inOpen.length} شيك</div></div>
 <div class="stat"><div class="l">للإيداع حتى نهاية الشهر</div><div class="v" style="color:var(--pri)">${M(sum(dueM))}</div><div class="small muted">${dueM.length} شيك${dueM.filter(c=>c.dueDate<=td).length?` · ${dueM.filter(c=>c.dueDate<=td).length} حان موعده`:''}</div></div>
 <div class="stat"><div class="l">شيكات صادرة لم تُصرف</div><div class="v" style="color:var(--warn)">${M(sum(outOpen))}</div><div class="small muted">تأكد من كفاية الرصيد</div></div>
 <div class="stat"><div class="l">مرتجعة</div><div class="v" style="color:${bounced.length?'var(--bad)':'var(--ink)'}">${M(sum(bounced))}</div><div class="small muted">${bounced.length} شيك</div></div></div>
 <div class="row" style="margin:0 0 12px;gap:8px;flex-wrap:wrap"><div class="seg" style="margin:0">${[['in','واردة إليّ'],['out','صادرة مني']].map(([k,t])=>`<button data-act="chqDir" data-v="${k}" class="${CQD===k?'on':''}">${t}</button>`).join('')}</div>
 <button class="btn pri" data-act="chqNew">${I('plus')} شيك ${CQD==='out'?'صادر':'وارد'}</button></div>
 <div class="chips scroll">${[['open','قيد التحصيل'],['all','الكل'],['cleared',CQD==='out'?'صُرفت':'محصَّلة'],['bounced','مرتجعة'],['cancelled','ملغاة']].map(([k,t])=>`<button class="chip ${CQF===k?'on':''}" data-act="chqFilter" data-v="${k}">${t} (${cnt(k)})</button>`).join('')}</div>
 <div class="card">${list.length?list.map(chqRow).join(''):`<div class="empty small"><div class="emptyic">${I('wallet-cards')}</div>${all.length?'لا توجد شيكات في هذا التصنيف':'سجّل الشيكات المؤجلة التي تستلمها من المستأجرين أو تصدرها للمقاولين، وسيذكّرك البرنامج بموعد كل شيك. عند التحصيل تُسجَّل الدفعة في عقد الإيجار تلقائياً.'}</div>`}</div>`}}
function chqModal(c,pre){c=c||{dir:CQD,status:'held',...(pre||{})};const isOut=c.dir==='out';
 const parties=[...new Set([...live('rentals').map(r=>r.tenantName),...live('receivables').map(r=>r.debtorName),...live('vendors').map(v=>v.name),...live('contracts').map(k=>k.contractor)].filter(Boolean))];
 openModal(`<h3>${c.id?'تعديل شيك':isOut?'شيك صادر':'شيك وارد'}</h3>
 <div class="fg"><label class="f"><span>${isOut?'المستفيد':'من (الساحب)'} *</span><input id="cq_party" list="dl_cqp" value="${esc(c.party)}"><datalist id="dl_cqp">${parties.map(p=>`<option value="${esc(p)}">`).join('')}</datalist></label>
 <label class="f"><span>المبلغ (${esc(cur())}) *</span><input id="cq_amt" inputmode="decimal" value="${esc(c.amount??'')}"></label>
 <label class="f"><span>رقم الشيك *</span><input id="cq_no" dir="ltr" inputmode="numeric" value="${esc(c.number)}"></label>
 <label class="f"><span>البنك</span><input id="cq_bank" list="dl_banks" value="${esc(c.bank)}"><datalist id="dl_banks">${['بنك مسقط','البنك الوطني العماني','بنك ظفار','بنك صحار الدولي','بنك نزوى','البنك الأهلي','بنك العز الإسلامي','بنك إتش إس بي سي عُمان'].map(b=>`<option value="${b}">`).join('')}</datalist></label>
 <label class="f"><span>تاريخ الشيك (الاستحقاق) *</span><input type="date" id="cq_due" value="${esc(c.dueDate||today())}"></label>
 <label class="f"><span>مرتبط بـ</span><select id="cq_link">${isOut?opts(Object.fromEntries([['','— بدون ربط —'],...live('contracts').map(k=>['k:'+k.id,'عقد مقاول: '+k.contractor+' · '+projName(k.projectId)])]),c.contractId?'k:'+c.contractId:''):
  opts(Object.fromEntries([['','— بدون ربط —'],...live('rentals').filter(r=>!r.endedAt||c.rentalId===r.id).map(r=>['r:'+r.id,'إيجار: '+r.tenantName+' · '+rentUnit(r)]),...live('receivables').map(d=>['d:'+d.id,'دين: '+d.debtorName])]),c.rentalId?'r:'+c.rentalId:c.receivableId?'d:'+c.receivableId:'')}</select></label></div>
 <label class="f"><span>ملاحظة</span><input id="cq_notes" value="${esc(c.notes)}"></label>
 <div class="row" style="align-items:center"><div id="cqImg" class="thumb" ${c.attachmentFileName?`data-thumb="${esc(c.attachmentFileName)}"`:''}>${I('wallet-cards')}</div><label class="btn">${I('camera')} صورة الشيك<input type="file" accept="image/*" id="cq_file" hidden></label></div>
 <div class="small muted" style="margin-top:6px">${isOut?'عند «تم الصرف» لشيك مرتبط بعقد مقاول تُسجَّل دفعة للمقاول تلقائياً.':'عند «تم التحصيل» لشيك مرتبط بإيجار أو دين تُسجَّل الدفعة فيه تلقائياً، وإن ارتد بعد ذلك تُلغى الدفعة.'}</div>
 <div class="btns"><button class="btn pri" data-act="chqSave" data-id="${esc(c.id||'')}" data-dir="${c.dir}">حفظ</button>${c.id?`<button class="btn danger" data-act="chqDel" data-id="${c.id}">${I('trash-2')} حذف</button>`:''}<button class="btn" data-act="close">إلغاء</button></div>`);window._chqImg=null}
function chqBulkModal(r){const c=rentCalc(r);const left=rentPeriodsN(r,600).filter(d=>!(c.cov.find(x=>x.d===d&&x.paid>=c.amt-0.0005)));const has=new Set(live('cheques').filter(q=>q.rentalId===r.id&&q.status!=='cancelled').map(q=>q.dueDate));
 const free=left.filter(d=>!has.has(d));const n=Math.min(12,free.length||12);
 openModal(`<h3>${I('wallet-cards')} شيكات عقد: ${esc(r.tenantName)}</h3><div class="small muted" style="margin-bottom:8px">${esc(rentUnit(r))} · ${M(c.amt)} ${freqOf(r)[0]}. يُنشأ شيك لكل فترة غير مدفوعة ولا شيك لها، بدءاً من ${esc(free[0]||'—')}.</div>
 <div class="fg"><label class="f"><span>عدد الشيكات</span><input id="cb_n" inputmode="numeric" value="${n}"></label><label class="f"><span>رقم أول شيك *</span><input id="cb_no" dir="ltr" inputmode="numeric" placeholder="مثال: 100231"></label>
 <label class="f"><span>البنك</span><input id="cb_bank" list="dl_banks2"><datalist id="dl_banks2">${['بنك مسقط','البنك الوطني العماني','بنك ظفار','بنك صحار الدولي','بنك نزوى'].map(b=>`<option value="${b}">`).join('')}</datalist></label><label class="f"><span>مبلغ كل شيك</span><input id="cb_amt" inputmode="decimal" value="${c.amt}"></label></div>
 <div class="small muted">الأرقام تتسلسل تلقائياً (100231، 100232، …)، ويمكن تعديل أي شيك بعد الإنشاء.</div>
 <div class="btns"><button class="btn pri" data-act="chqBulkSave" data-id="${r.id}">إنشاء الشيكات</button><button class="btn" data-act="close">إلغاء</button></div>`);window._chqFree=free}
/* مزامنة أثر الشيك على الإيجار/الدين/العقد: الدفعة موجودة فقط ما دام الشيك «محصَّلاً» */
async function chqApply(c){const pid='chq_'+c.id;const on=c.status==='cleared';const amt=r3(num(c.amount)),d=c.clearedAt||today(),note=`شيك رقم ${c.number||''}${c.bank?' · '+c.bank:''}`;
 for(const r of live('rentals')){const has=(r.payments||[]).some(p=>p.id===pid);const want=on&&c.rentalId===r.id&&c.dir!=='out';
  if(has&&!want){const x=clone(r);x.payments=x.payments.filter(p=>p.id!==pid);await save('rentals',x)}
  else if(want){const x=clone(r);x.payments=(x.payments||[]).filter(p=>p.id!==pid);x.payments.push({id:pid,date:d,amount:amt,paymentMethod:'cheque',notes:note,chequeId:c.id});await save('rentals',x)}}
 for(const r of live('receivables')){const has=(r.repayments||[]).some(p=>p.id===pid);const want=on&&c.receivableId===r.id&&c.dir!=='out';
  if(has&&!want){const x=clone(r);x.repayments=x.repayments.filter(p=>p.id!==pid);await save('receivables',x)}
  else if(want){const x=clone(r);x.repayments=(x.repayments||[]).filter(p=>p.id!==pid);x.repayments.push({id:pid,date:d,amount:amt,paymentMethod:'cheque',notes:note,chequeId:c.id});await save('receivables',x)}}
 const iid='inv_chq_'+c.id;const ex=byIdAny('invoices',iid);const k=c.contractId&&byId('contracts',c.contractId);const wantInv=on&&c.dir==='out'&&k;
 if(wantInv){const v=live('vendors').find(x=>norm(x.name)===norm(k.contractor));await save('invoices',{...(ex||{}),id:iid,deletedAt:null,contractId:k.id,vendorId:v?v.id:null,vendorName:k.contractor,category:'مقاولات',invoiceNumber:c.number||'',date:d,totalAmount:amt,subtotalAmount:null,taxAmount:null,currency:S.settings.currency,exchangeRate:1,paymentMethod:'cheque',status:'paid',needsReview:false,tags:['شيك'],pettyCashId:null,allocations:[{projectId:k.projectId,budgetItemId:k.budgetItemId||null,amount:amt}],warranty:{hasWarranty:false},attachments:ex?.attachments||[],notes:'دفعة للمقاول بشيك'})}
 else if(ex&&!ex.deletedAt)await save('invoices',{...ex,deletedAt:nowISO()})}

/* ================= عقود المقاولين: الدفع مقابل الإنجاز ================= */
const MS_TPL=[['الأساسات',15],['الهيكل الخرساني',30],['البلوك واللياسة',15],['الكهرباء والسباكة',15],['التشطيبات',20],['التسليم',5]];
function kPayments(k,excl){return live('invoices').filter(i=>i.contractId===k.id&&i.id!==excl&&i.status!=='commitment')}
function kCalc(k,excl){const ms=k.milestones||[];const W=ms.reduce((t,m)=>t+num(m.weight),0)||1;const prog=r3(ms.reduce((t,m)=>t+num(m.weight)*Math.min(100,num(m.progress)),0)/W);
 const value=r3(num(k.value)),ret=num(k.retentionPct||0);const earned=r3(value*prog/100);const retHeld=k.retentionReleased?0:r3(earned*ret/100);const payable=r3(earned-retHeld);
 const pays=kPayments(k,excl);const paid=r3(pays.reduce((t,i)=>t+loc(i),0));const over=r3(paid-payable);const paidPct=value?paid/value*100:0;
 const releaseDate=k.handoverDate?addMonths(k.handoverDate,num(k.defectsMonths||12)):null;const retFull=r3(value*ret/100);
 return{prog,value,earned,retHeld,payable,paid,over:over>0.0005?over:0,allowed:Math.max(0,r3(payable-paid)),paidPct,pays,releaseDate,retFull,remaining:r3(value-paid)}}
function kBars(c){return `<div class="kbars"><div class="kb"><span>الإنجاز الفعلي</span><div class="bar"><i class="g" style="width:${Math.min(100,c.prog)}%"></i></div><b>${Math.round(c.prog)}%</b></div>
 <div class="kb"><span>المدفوع من العقد</span><div class="bar"><i class="${c.over?'r':'o'}" style="width:${Math.min(100,c.paidPct)}%"></i></div><b>${Math.round(c.paidPct)}%</b></div></div>`}
function kRow(k){const c=kCalc(k);return `<div class="li" data-act="open" data-h="#/contract/${k.id}" tabindex="0"><div class="thumb">${I('hammer')}</div><div class="grow"><div class="t">${esc(k.contractor)} ${c.over?`<span class="badge bad">مدفوع مقدماً ${M(c.over)}</span>`:''}${k.status==='closed'?'<span class="badge gray">مُغلق</span>':''}</div>
 <div class="small muted">${esc(projName(k.projectId))} · عقد ${M(c.value)}</div>${kBars(c)}</div></div>`}
function vContracts(){const ks=live('contracts');const act=ks.filter(k=>k.status!=='closed');const cs=act.map(k=>kCalc(k));
 return{title:'عقود المقاولين',tab:'more',html:`<div class="hint info small">سجّل عقد كل مقاول ومراحله ونسبة إنجاز كل مرحلة. يقارن البرنامج ما دفعته بما أنجزه المقاول فعلاً، وينبّهك قبل أي دفعة تتجاوز المستحق.</div>
 <div class="grid"><div class="stat"><div class="l">قيمة العقود السارية</div><div class="v">${M(r3(cs.reduce((t,c)=>t+c.value,0)))}</div><div class="small muted">${act.length} عقد</div></div>
 <div class="stat"><div class="l">المدفوع</div><div class="v">${M(r3(cs.reduce((t,c)=>t+c.paid,0)))}</div></div>
 <div class="stat"><div class="l">مدفوع مقدماً عن الإنجاز</div><div class="v" style="color:${cs.some(c=>c.over)?'var(--bad)':'var(--ok)'}">${M(r3(cs.reduce((t,c)=>t+c.over,0)))}</div></div>
 <div class="stat"><div class="l">محجوز الضمان</div><div class="v">${M(r3(cs.reduce((t,c)=>t+c.retHeld,0)))}</div></div></div>
 <div class="btns" style="margin:0 0 12px"><button class="btn pri" data-act="kNew">${I('plus')} عقد مقاول</button></div>
 <div class="card">${ks.length?ks.sort((a,b)=>(a.status==='closed')-(b.status==='closed')).map(kRow).join(''):`<div class="empty small"><div class="emptyic">${I('hammer')}</div>لا توجد عقود مقاولين بعد.</div>`}</div>`}}
function vContract(id){const k=byId('contracts',id);if(!k)return null;const c=kCalc(k);const ms=k.milestones||[];const W=ms.reduce((t,m)=>t+num(m.weight),0)||1;
 const relD=c.releaseDate?dayDiff(c.releaseDate):null;
 return{title:k.contractor,back:true,tab:'more',html:`
 <div class="card"><div class="hdr"><h2>${esc(k.contractor)}</h2>${k.status==='closed'?'<span class="badge gray">مُغلق</span>':''}</div><div class="small muted">${esc(projName(k.projectId))}${k.budgetItemId?' · '+esc(byId('budgetItems',k.budgetItemId)?.name||''):''}${k.startDate?' · بدأ '+esc(k.startDate):''}</div>
 ${c.over?`<div class="hint bad" style="margin-top:10px">${I('triangle-alert')} دفعت للمقاول <b>${M(c.over)}</b> أكثر من قيمة ما أنجزه حتى الآن (بعد خصم محجوز الضمان). لا تدفع مجدداً قبل أن يتقدّم الإنجاز.</div>`:c.allowed>0?`<div class="hint info" style="margin-top:10px">المستحق للمقاول الآن حسب الإنجاز: <b>${M(c.allowed)}</b></div>`:''}
 <div class="grid" style="margin-top:10px"><div class="stat"><div class="l">قيمة العقد</div><div class="v">${M(c.value)}</div></div><div class="stat"><div class="l">قيمة المُنجز</div><div class="v">${M(c.earned)}</div><div class="small muted">${Math.round(c.prog)}% إنجاز</div></div>
 <div class="stat"><div class="l">المدفوع</div><div class="v" style="color:${c.over?'var(--bad)':'var(--ink)'}">${M(c.paid)}</div><div class="small muted">${Math.round(c.paidPct)}% من العقد</div></div>
 <div class="stat"><div class="l">محجوز الضمان (${num(k.retentionPct||0)}%)</div><div class="v">${k.retentionReleased?'<span class="small">أُفرج عنه</span>':M(c.retHeld)}</div>${c.releaseDate&&!k.retentionReleased?`<div class="small muted">الإفراج ${esc(c.releaseDate)}</div>`:''}</div></div>
 ${kBars(c)}
 <div class="btns"><button class="btn pri" data-act="open" data-h="#/invform/new?contract=${k.id}">${I('banknote')} تسجيل دفعة للمقاول</button>
 <button class="btn" data-act="kEdit" data-id="${k.id}">تعديل العقد</button>
 ${k.handoverDate?'':`<button class="btn" data-act="kHandover" data-id="${k.id}">${I('circle-check')} تسليم الأعمال</button>`}
 ${k.handoverDate&&!k.retentionReleased?`<button class="btn" data-act="kRelease" data-id="${k.id}">${I('lock-open')} الإفراج عن الضمان</button>`:''}
 <button class="btn danger" data-act="kDel" data-id="${k.id}" title="حذف">${I('trash-2')}</button></div></div>
 ${k.handoverDate&&!k.retentionReleased&&relD!=null&&relD<=30?`<div class="hint warn">${I('triangle-alert')} ${relD<0?'انتهت':'تنتهي بعد '+relD+' يوم'} فترة الصيانة (${esc(c.releaseDate)}). افحص الأعمال وسجّل العيوب وأبلغ المقاول بإصلاحها <b>قبل</b> الإفراج عن محجوز الضمان (${M(c.retHeld)}).</div>`:''}
 <div class="card"><div class="hdr"><h3>المراحل ونسب الإنجاز</h3><button class="btn sm pri" data-act="kSaveProg" data-id="${k.id}">${I('save')} حفظ النسب</button></div>
 <div class="scrollx"><table class="t"><tr><th>المرحلة</th><th>الوزن</th><th>الإنجاز %</th><th>قيمة المُنجز</th></tr>${ms.map((m,i)=>`<tr><td>${esc(m.name)}</td><td>${num(m.weight)}%</td><td><input class="pin" data-mp="${i}" inputmode="numeric" value="${num(m.progress)}" aria-label="نسبة إنجاز ${esc(m.name)}" style="width:76px"></td><td>${M(r3(c.value*num(m.weight)/W*Math.min(100,num(m.progress))/100))}</td></tr>`).join('')}</table></div></div>
 <div class="card"><h3>الدفعات (${c.pays.length})</h3>${c.pays.length?c.pays.sort((a,b)=>(b.date||'').localeCompare(a.date||'')).map(i=>`<div class="li" data-act="open" data-h="#/inv/${i.id}"><div class="thumb">${I('banknote')}</div><div class="grow"><div class="t">${M(loc(i))}</div><div class="small muted">${esc(i.date)} · ${esc(L.pay[i.paymentMethod]||'')}${i.retentionRelease?' · إفراج عن الضمان':''}${i.notes?' · '+esc(i.notes):''}</div></div></div>`).join(''):'<div class="small muted">لا توجد دفعات بعد. الدفعات المرتبطة بهذا العقد تُحتسب تلقائياً، ومنها الشيكات الصادرة له عند صرفها.</div>'}</div>`}}
function kModal(k,pre){k=k||{retentionPct:5,defectsMonths:12,startDate:today(),milestones:MS_TPL.map(([n,w])=>({id:uid('ms'),name:n,weight:w,progress:0})),...(pre||{})};window._ms=clone(k.milestones||[]);
 openModal(`<h3>${k.id?'تعديل عقد المقاول':'عقد مقاول جديد'}</h3>
 <div class="fg"><label class="f"><span>المقاول *</span><input id="k_name" list="dl_kv" value="${esc(k.contractor)}"><datalist id="dl_kv">${live('vendors').map(v=>`<option value="${esc(v.name)}">`).join('')}</datalist></label>
 <label class="f"><span>المشروع *</span><select id="k_p">${projOpts(k.projectId||'','— المشروع —',true)}</select></label>
 <label class="f"><span>البند</span><select id="k_i" ${k.projectId?'':'disabled'}>${itemOpts(k.projectId||'',k.budgetItemId||'')}</select></label>
 <label class="f"><span>قيمة العقد (${esc(cur())}) *</span><input id="k_val" inputmode="decimal" value="${esc(k.value??'')}"></label>
 <label class="f"><span>محجوز الضمان %</span><input id="k_ret" inputmode="decimal" value="${esc(k.retentionPct??5)}"></label>
 <label class="f"><span>فترة الصيانة (أشهر)</span><input id="k_def" inputmode="numeric" value="${esc(k.defectsMonths??12)}"></label>
 <label class="f"><span>تاريخ البدء</span><input type="date" id="k_start" value="${esc(k.startDate||'')}"></label></div>
 <div class="hdr" style="margin-top:6px"><h3 style="margin:0">المراحل (الوزن % من قيمة العقد)</h3><button class="btn sm" data-act="msAdd">${I('plus')} مرحلة</button></div><div id="msBox">${msRows()}</div>
 <div class="btns"><button class="btn pri" data-act="kSave" data-id="${esc(k.id||'')}">حفظ</button><button class="btn" data-act="close">إلغاء</button></div>`)}
function msRows(){const W=r3(window._ms.reduce((t,m)=>t+num(m.weight),0));return window._ms.map((m,i)=>`<div class="msrow"><input data-msn="${i}" value="${esc(m.name)}" placeholder="اسم المرحلة" aria-label="اسم المرحلة"><input data-msw="${i}" inputmode="decimal" value="${esc(m.weight)}" aria-label="الوزن" style="width:72px"><span class="small muted">%</span><button class="btn sm danger" data-act="msRm" data-i="${i}" title="حذف">${I('x')}</button></div>`).join('')+`<div class="small ${Math.abs(W-100)>0.01?'':'muted'}" id="msSum" style="${Math.abs(W-100)>0.01?'color:var(--warn)':''}">مجموع الأوزان ${W}%${Math.abs(W-100)>0.01?' — يُفضّل أن يكون 100%':''}</div>`}
function projContractsCard(p){const ks=live('contracts').filter(k=>k.projectId===p.id);
 return `<div class="card"><div class="hdr"><h3>عقود المقاولين</h3><button class="btn sm" data-act="kNew" data-p="${p.id}">${I('plus')} عقد مقاول</button></div>${ks.length?ks.map(kRow).join(''):'<div class="small muted">سجّل عقد المقاول ومراحله ليقارن البرنامج المدفوع بالإنجاز الفعلي ويحميك من الدفع المقدّم.</div>'}</div>`}
"""
rep("\n/* ================= الترحيب والدخول بالبصمة أو الوجه ================= */", MOD + "\n/* ================= الترحيب والدخول بالبصمة أو الوجه ================= */")

# ---------- ربط الفاتورة بعقد المقاول ----------
rep("""items:[],allocations:[{projectId:pOk,budgetItemId:pOk&&q.i||'',amount:''}],warranty:""",
    """items:[],contractId:'',allocations:[{projectId:pOk,budgetItemId:pOk&&q.i||'',amount:''}],warranty:""")
rep("function newForm(q){const pid=q.p||S.settings.lastProjectId||'';",
    "function newForm(q){if(q.contract){const k=byId('contracts',q.contract);if(k){const f=newForm({});const c=kCalc(k);return{...f,contractId:k.id,vendorName:k.contractor,category:'مقاولات',totalAmount:q.amt?String(q.amt):c.allowed>0?String(c.allowed):'',retentionRelease:!!q.rel,notes:q.rel?'إفراج عن محجوز الضمان':'',allocations:[{projectId:k.projectId,budgetItemId:k.budgetItemId||'',amount:''}]}}}\n const pid=q.p||S.settings.lastProjectId||'';")
rep("tagsText:tagsTxt(c.tags),pettyCashId:c.pettyCashId||'',", "tagsText:tagsTxt(c.tags),pettyCashId:c.pettyCashId||'',contractId:c.contractId||'',retentionRelease:!!c.retentionRelease,")
rep("""<label class="f"><span>طريقة الدفع</span><select data-f="paymentMethod">${opts(L.pay,F.paymentMethod)}</select></label>""",
    """<label class="f"><span>طريقة الدفع</span><select data-f="paymentMethod">${opts(L.pay,F.paymentMethod)}</select></label>${!quick&&(live('contracts').length||F.contractId)?`<label class="f"><span>عقد مقاول</span><select data-f="contractId">${opts(Object.fromEntries(live('contracts').filter(k=>k.status!=='closed'||k.id===F.contractId).map(k=>[k.id,k.contractor+' · '+projName(k.projectId)])),F.contractId,'— لا —')}</select></label>`:''}""")
rep("  tags:parseTags(F.tagsText),pettyCashId:F.pettyCashId||null,allocations:al,",
    "  tags:parseTags(F.tagsText),pettyCashId:F.pettyCashId||null,contractId:F.contractId||null,retentionRelease:!!F.retentionRelease||undefined,allocations:al,")
rep(" const old=byId('invoices',F.id)||{};const w=F.warranty;",
    """ if(F.contractId&&F.status!=='commitment'){const k=byId('contracts',F.contractId);if(k){const c=kCalc(k,F.id);const np=r3(c.paid+localTotal);if(np>c.payable+0.0005&&!F.retentionRelease){
  if(!await ask(`<b>تحذير: دفع يتجاوز الإنجاز</b><br><br>بهذه الدفعة يصبح المدفوع للمقاول ${esc(k.contractor)} <b>${mt(np)}</b> (${Math.round(np/(c.value||1)*100)}% من العقد)، بينما الإنجاز الفعلي <b>${Math.round(c.prog)}%</b> وقيمته بعد خصم محجوز الضمان ${mt(c.payable)}.<br><br>أنت تدفع مقدماً بمبلغ <b>${mt(r3(np-c.payable))}</b>. هل تريد المتابعة؟`,{ok:'متابعة رغم ذلك',danger:true}))return}}}
 const old=byId('invoices',F.id)||{};const w=F.warranty;""")
rep(""" ${itemsCard(inv)}""", """ ${inv.contractId&&byId('contracts',inv.contractId)?`<div class="hint info small">${I('hammer')} دفعة ضمن <a href="#/contract/${inv.contractId}">عقد المقاول ${esc(byId('contracts',inv.contractId).contractor)}</a></div>`:''}
 ${itemsCard(inv)}""")
# بطاقة العقود في صفحة المشروع
rep(""" <div class="card"><div class="hdr"><h3>البنود الفرعية</h3>""", """ ${projContractsCard(p)}
 <div class="card"><div class="hdr"><h3>البنود الفرعية</h3>""")
# شيكات العقد في صفحة الإيجار
rep(""" <div class="card"><h3>جدول الاستحقاق</h3>${sched.length||upcoming.length?""",
    """ <div class="card"><div class="hdr"><h3>الشيكات (${live('cheques').filter(q=>q.rentalId===r.id).length})</h3><div class="btns" style="margin:0"><button class="btn sm" data-act="chqBulk" data-id="${r.id}">${I('wallet-cards')} شيكات العقد</button><button class="btn sm" data-act="chqNew" data-rental="${r.id}">${I('plus')} شيك</button></div></div>
 ${live('cheques').filter(q=>q.rentalId===r.id).sort((a,b)=>(a.dueDate||'').localeCompare(b.dueDate||'')).map(chqRow).join('')||'<div class="small muted">إن استلمت شيكات مؤجلة من المستأجر فسجّلها هنا، وعند تحصيل كل شيك تُسجَّل الدفعة تلقائياً.</div>'}</div>
 <div class="card"><h3>جدول الاستحقاق</h3>${sched.length||upcoming.length?""")

# ---------- معالجات ----------
rep(" newRent:()=>rentModal(),", r""" chqDir:el=>{CQD=el.dataset.v;rerender()},chqFilter:el=>{CQF=el.dataset.v;rerender()},
 chqNew:el=>chqModal(null,el.dataset.rental?{dir:'in',rentalId:el.dataset.rental,party:byId('rentals',el.dataset.rental)?.tenantName,amount:rentCalc(byId('rentals',el.dataset.rental)).amt}:null),
 chqEdit:el=>chqModal(byId('cheques',el.dataset.id)),chqBulk:el=>chqBulkModal(byId('rentals',el.dataset.id)),
 chqSave:async el=>{const party=$('#cq_party').value.trim(),amt=r3(num($('#cq_amt').value)),no=$('#cq_no').value.trim(),due=$('#cq_due').value;if(!party||!(amt>0)||!no||!due)return toast('أدخل الجهة والمبلغ ورقم الشيك وتاريخه');
  const old=el.dataset.id?byId('cheques',el.dataset.id):null;const ln=$('#cq_link').value;
  const c={...(old||{id:uid('chq'),dir:el.dataset.dir||'in',status:'held',history:[{st:'held',at:nowISO()}]}),party,amount:amt,number:no,bank:$('#cq_bank').value.trim(),dueDate:due,notes:$('#cq_notes').value.trim(),
   rentalId:ln.startsWith('r:')?ln.slice(2):null,receivableId:ln.startsWith('d:')?ln.slice(2):null,contractId:ln.startsWith('k:')?ln.slice(2):null};
  if(window._chqImg){const fn=`${c.id}_${Math.random().toString(36).slice(2,6)}.jpg`;await persistImage(fn,window._chqImg);c.attachmentFileName=fn}
  await commit('cheques',c,'تم حفظ الشيك');await chqApply(c);closeModal();rerender()},
 chqDel:async el=>{if(!await ask('حذف هذا الشيك؟ إن كان محصّلاً تُلغى الدفعة المرتبطة به.',{ok:'حذف',danger:true}))return;const c={...byId('cheques',el.dataset.id),status:'cancelled'};await chqApply(c);await softDelete('cheques',el.dataset.id,'تم حذف الشيك');closeModal();rerender()},
 chqSet:async el=>{const c=clone(byId('cheques',el.dataset.id));const v=el.dataset.v;
  if(v==='bounced'&&!await ask(`تسجيل الشيك رقم ${esc(c.number)} (${mt(num(c.amount))}) <b>مرتجعاً</b>؟${c.status==='cleared'?'<br>ستُلغى الدفعة التي سُجّلت عند تحصيله.':''}`,{ok:'مرتجع',danger:true}))return;
  c.status=v;c.history=[...(c.history||[]),{st:v,at:nowISO()}];if(v==='cleared')c.clearedAt=today();if(v==='deposited')c.depositedAt=today();
  await commit('cheques',c,{deposited:'سُجّل الشيك مودَعاً',cleared:c.dir==='out'?'سُجّل الشيك مصروفاً':'تم تحصيل الشيك',bounced:'سُجّل الشيك مرتجعاً',held:'أُعيد الشيك قيد الانتظار',cancelled:'سُجّل الشيك مُعاداً'}[v]);await chqApply(c);rerender()},
 chqBulkSave:async el=>{const r=byId('rentals',el.dataset.id);const n=Math.max(1,Math.min(60,Math.round(num($('#cb_n').value)))),no=$('#cb_no').value.trim(),amt=r3(num($('#cb_amt').value));if(!no||!(amt>0))return toast('أدخل رقم أول شيك والمبلغ');
  const free=window._chqFree||[];const ds=free.slice(0,n);if(ds.length<n){const st=freqOf(r)[1];let last=ds[ds.length-1]||rentCalc(r).next||today();while(ds.length<n){last=addMonths(last,st);if(r.endDate&&last>r.endDate)break;ds.push(last)}}
  const m=no.match(/^(.*?)(\d+)$/);let k=0;for(const d of ds){const num_=m?m[1]+String(BigInt(m[2])+BigInt(k)).padStart(m[2].length,'0'):no+'-'+(k+1);
   await save('cheques',{id:uid('chq'),dir:'in',status:'held',history:[{st:'held',at:nowISO()}],party:r.tenantName,amount:amt,number:num_,bank:$('#cb_bank').value.trim(),dueDate:d,rentalId:r.id,notes:''});k++}
  closeModal();toast(`أُنشئ ${k} شيك`);rerender()},
 kNew:el=>kModal(null,el.dataset.p?{projectId:el.dataset.p}:null),kEdit:el=>kModal(byId('contracts',el.dataset.id)),
 msAdd:()=>{window._ms.push({id:uid('ms'),name:'',weight:0,progress:0});$('#msBox').innerHTML=msRows()},msRm:el=>{window._ms.splice(+el.dataset.i,1);$('#msBox').innerHTML=msRows()},
 kSave:async el=>{const name=$('#k_name').value.trim(),pid=$('#k_p').value,val=r3(num($('#k_val').value));if(!name||!pid||!(val>0))return toast('أدخل المقاول والمشروع وقيمة العقد');
  const ms=window._ms.filter(m=>String(m.name).trim()).map(m=>({id:m.id||uid('ms'),name:String(m.name).trim(),weight:r3(num(m.weight)),progress:Math.min(100,num(m.progress))}));if(!ms.length)return toast('أضف مرحلة واحدة على الأقل');
  const old=el.dataset.id?byId('contracts',el.dataset.id):null;
  const k={...(old||{id:uid('ctr'),status:'active'}),contractor:name,projectId:pid,budgetItemId:$('#k_i').value||null,value:val,retentionPct:num($('#k_ret').value),defectsMonths:Math.round(num($('#k_def').value))||12,startDate:$('#k_start').value||'',milestones:ms};
  if(!live('vendors').some(v=>norm(v.name)===norm(name)))await save('vendors',{id:uid('vendor'),name,phone:'',defaultCategory:'مقاولات',contractTotal:val,notes:''});
  await commit('contracts',k,'تم حفظ عقد المقاول');closeModal();go('#/contract/'+k.id)},
 kSaveProg:async el=>{const k=clone(byId('contracts',el.dataset.id));$$('[data-mp]').forEach(i=>{const m=k.milestones[+i.dataset.mp];if(m)m.progress=Math.max(0,Math.min(100,num(i.value)))});k.progressUpdatedAt=today();await commit('contracts',k,'تم حفظ نسب الإنجاز');rerender()},
 kHandover:async el=>{const d=await ask('تاريخ تسليم الأعمال (تبدأ منه فترة الصيانة):',{ok:'تسجيل التسليم',input:{type:'date',value:today()}});if(d==null)return;const k={...byId('contracts',el.dataset.id),handoverDate:d||today()};await commit('contracts',k,'سُجّل تسليم الأعمال');rerender()},
 kRelease:async el=>{const k=byId('contracts',el.dataset.id);const c=kCalc(k);if(!await ask(`هل فحصت الأعمال وتأكدت من إصلاح العيوب؟<br><br>سيُفرج عن محجوز الضمان <b>${mt(c.retHeld)}</b> وتُفتح فاتورة دفعه للمقاول.`,{ok:'الإفراج'}))return;
  await commit('contracts',{...k,retentionReleased:true,retentionReleasedAt:today()},'أُفرج عن محجوز الضمان');go(`#/invform/new?contract=${k.id}&amt=${c.retHeld}&rel=1`)},
 kDel:async el=>{if(!await ask('حذف عقد المقاول؟ تبقى الدفعات المسجلة في الأرشيف.',{ok:'حذف',danger:true}))return;await softDelete('contracts',el.dataset.id,'تم حذف العقد');go('#/contracts')},
 newRent:()=>rentModal(),""")
rep(" if(t.id==='rc_p'){", r""" if(t.id==='cq_file'&&t.files[0]){window._chqImg=await processImage(t.files[0],{doc:true});$('#cqImg').innerHTML=`<img src="${URL.createObjectURL(window._chqImg)}" alt="">`;return}
 if(t.id==='k_p'){const i=$('#k_i');i.innerHTML=itemOpts(t.value,'');i.disabled=!t.value;return}
 if(t.id==='rc_p'){""")
rep("else if(t.id==='ptq')renderPT();else if(t.id==='mtq')renderMT()});",
    "else if(t.id==='ptq')renderPT();else if(t.id==='mtq')renderMT();else if(t.dataset.msn!=null&&window._ms){window._ms[+t.dataset.msn].name=t.value}else if(t.dataset.msw!=null&&window._ms){window._ms[+t.dataset.msw].weight=t.value;const W=r3(window._ms.reduce((a,m)=>a+num(m.weight),0));const e=$('#msSum');if(e){e.textContent=`مجموع الأوزان ${W}%${Math.abs(W-100)>0.01?' — يُفضّل أن يكون 100%':''}`;e.style.color=Math.abs(W-100)>0.01?'var(--warn)':''}}});")

CSS = r"""
/* ===== الشيكات والعقود ===== */
.kbars{display:grid;gap:6px;margin-top:8px}.kb{display:grid;grid-template-columns:120px 1fr 44px;align-items:center;gap:8px;font-size:12.5px;color:var(--muted)}.kb b{text-align:end;color:var(--ink);font-variant-numeric:tabular-nums}.kb .bar{margin:0}
.msrow{display:flex;gap:6px;align-items:center;margin-bottom:6px}.msrow input:first-child{flex:1;min-width:0}
input.pin{padding:6px 8px;text-align:center}
@media (max-width:640px){.kb{grid-template-columns:96px 1fr 40px}}
"""
i = s.index('</style>'); s = s[:i] + CSS + s[i:]
open(P, 'w', encoding='utf8').write(s)
print('ok v17a')

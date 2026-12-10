#!/usr/bin/env python3
# 1.7 (ب): كشف الفواتير غير الطبيعية + تنبيهات الشيكات والعقود + صافي الثروة + توقّع السيولة و«ماذا لو»
import sys
P = 'web/src.html'
s = open(P, encoding='utf8').read()

def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        sys.exit(f'expected {count} got {n}: {old[:110]!r}')
    s = s.replace(old, new)

rep("'notifs','notifHour','notifAsked'];", "'notifs','notifHour','notifAsked','dismissedAlerts'];")

# ---------- قائمة الانتباه: مصادر جديدة + تجاهل + عرض الباقي ----------
rep(""" const bkAge=backupAgeDays();""", """ for(const a of smartAlerts())att.push(a);
 const bkAge=backupAgeDays();""")
rep("""<div class="att">${att.slice(0,7).map(a=>`<div class="ai" data-act="open" data-h="${a.h}"><span class="aic ${a.cls}">${I(a.ic)}</span><div class="grow"><div class="t">${a.t}</div><div class="small muted">${a.s}</div></div><span class="chipd ${a.cls}">${a.chip}</span></div>`).join('')}</div>""",
    """<div class="att">${(()=>{const row=a=>`<div class="ai" data-act="open" data-h="${a.h}"><span class="aic ${a.cls}">${I(a.ic)}</span><div class="grow"><div class="t">${a.t}</div><div class="small muted">${a.s}</div></div><span class="chipd ${a.cls}">${a.chip}</span>${a.k?`<button class="aix" data-act="dismissAlert" data-k="${esc(a.k)}" title="تجاهل هذا التنبيه" aria-label="تجاهل">${I('x')}</button>`:''}</div>`;
   return att.slice(0,7).map(row).join('')+(att.length>7?`<details class="attmore"><summary>${att.length-7} تنبيهات أخرى</summary>${att.slice(7).map(row).join('')}</details>`:'')})()}</div>""")

MOD = r"""
/* ================= التنبيهات الذكية ================= */
function smartAlerts(){const out=[];const td=today();const invs=live('invoices');const dis=new Set(S.settings.dismissedAlerts||[]);const push=a=>{if(!a.k||!dis.has(a.k))out.push(a)};
 /* 1) فاتورة شهرية أعلى من معدلها بوضوح */
 for(const r of live('recurring')){const paid=invs.filter(i=>i.recurringId===r.id&&i.status==='paid'&&!i.estimated).sort((a,b)=>(b.date||'').localeCompare(a.date||''));if(paid.length<3)continue;
  const last=paid[0];if(dayDiff((last.paidAt||last.date||'').slice(0,10))<-45)continue;const prev=paid.slice(1,4);const avg=prev.reduce((t,i)=>t+loc(i),0)/prev.length;const v=loc(last);
  const ly=paid.find(i=>(i.date||'').slice(0,7)===addMonths(last.date,-12).slice(0,7));
  if(avg>0&&v>avg*1.4&&v-avg>=3){const pct=Math.round((v/avg-1)*100);push({k:'spike_'+last.id,d:-30,ic:'trending-up',cls:'r',h:'#/inv/'+last.id,t:`${esc(r.name)} أعلى ${pct}% من المعتاد`,
   s:`${M(v)} مقابل معدل ${M(r3(avg))}${ly?' · نفس الشهر العام الماضي '+M(loc(ly)):''}${['electricity','water'].includes(r.billType)?' · تحقّق من وجود تسرب أو جهاز معطل':''}`,chip:'+'+pct+'%'})}}
 /* 2) دفع مكرر محتمل: نفس الجهة ونفس المبلغ خلال 3 أيام */
 const rec=invs.filter(i=>!i.recurringId&&!i.contractId&&i.vendorName&&dayDiff(i.date)!=null&&dayDiff(i.date)>=-30&&loc(i)>0).sort((a,b)=>(a.date||'').localeCompare(b.date||''));
 for(let a=0;a<rec.length;a++)for(let b=a+1;b<rec.length;b++){const x=rec[a],y=rec[b];if(dayDiff(y.date)-dayDiff(x.date)>3)break;
  if(norm(x.vendorName)!==norm(y.vendorName)||Math.abs(loc(x)-loc(y))>0.0005)continue;if(x.invoiceNumber&&y.invoiceNumber&&x.invoiceNumber!==y.invoiceNumber)continue;
  push({k:'dup_'+x.id+'_'+y.id,d:-25,ic:'copy',cls:'o',h:'#/archive?q='+encodeURIComponent(x.vendorName),t:`دفع مكرر محتمل: ${esc(x.vendorName)}`,s:`فاتورتان بنفس المبلغ ${M(loc(x))} في ${esc(x.date)} و ${esc(y.date)}`,chip:'تحقّق'})}
 /* 3) قفزة سعر مادة عن آخر شراء */
 for(const n of itemNames()){const h=priceHist(n);if(h.length<2)continue;const [a,b]=h;if(dayDiff(a.date)<-30||!(b.price>0))continue;
  if(a.price>b.price*1.15){const pct=Math.round((a.price/b.price-1)*100);push({k:'price_'+a.invId+'_'+norm(n),d:-15,ic:'tag',cls:'o',h:'#/prices?m='+encodeURIComponent(n),t:`سعر ${esc(n)} ارتفع ${pct}%`,s:`${M(a.price)} من ${esc(a.vendor||'—')} مقابل ${M(b.price)} من ${esc(b.vendor||'—')} في الشراء السابق`,chip:'+'+pct+'%'})}}
 /* 4) الشيكات */
 for(const c of live('cheques')){const dd=dayDiff(c.dueDate);
  if(c.status==='bounced')push({k:'bounce_'+c.id+'_'+(c.history||[]).length,d:-50,ic:'wallet-cards',cls:'r',h:'#/cheques',t:`شيك مرتجع: ${esc(c.party)}`,s:`رقم ${esc(c.number)} · ${M(num(c.amount))}${chqLinkName(c)?' · '+esc(chqLinkName(c)):''}`,chip:'مرتجع'});
  else if(c.dir!=='out'&&c.status==='held'&&dd!=null&&dd<=1)push({d:-20+Math.max(-5,dd),ic:'wallet-cards',cls:dd<0?'r':'o',h:'#/cheques',t:`أودِع شيك ${esc(c.party)}`,s:`رقم ${esc(c.number)}${c.bank?' · '+esc(c.bank):''} · تاريخه ${esc(c.dueDate)}`,chip:M(num(c.amount))});
  else if(c.dir==='out'&&c.status==='held'&&dd!=null&&dd<=3)push({d:-18,ic:'wallet-cards',cls:'o',h:'#/cheques?dir=out',t:`شيك صادر لـ${esc(c.party)} ${dd<0?'فات موعده':dd===0?'يُصرف اليوم':'يُصرف بعد '+dd+' يوم'}`,s:'تأكد من كفاية الرصيد في الحساب',chip:M(num(c.amount))})}
 /* 5) عقود المقاولين */
 for(const k of live('contracts').filter(k=>k.status!=='closed')){const c=kCalc(k);
  if(c.over)push({k:'over_'+k.id+'_'+Math.round(c.over),d:-40,ic:'hammer',cls:'r',h:'#/contract/'+k.id,t:`دفعت مقدماً للمقاول ${esc(k.contractor)}`,s:`المدفوع ${Math.round(c.paidPct)}% من العقد والإنجاز ${Math.round(c.prog)}%`,chip:M(c.over)});
  if(c.releaseDate&&!k.retentionReleased){const d=dayDiff(c.releaseDate);if(d<=30)push({d:-10,ic:'lock-open',cls:'o',h:'#/contract/'+k.id,t:`افحص أعمال ${esc(k.contractor)} قبل الإفراج عن الضمان`,s:`تنتهي فترة الصيانة ${esc(c.releaseDate)} · المحجوز ${M(c.retHeld)}`,chip:d<0?'حان':'بعد '+d+' يوم'})}}
 return out}

/* ================= صافي الثروة ================= */
const W_AT={cash:['نقد وحسابات بنكية','landmark'],property:['عقار','house'],vehicle:['مركبة','car'],investment:['استثمارات وأسهم','trending-up'],gold:['ذهب ومجوهرات','gem'],other:['أصل آخر','package']};
const W_LT={loan:['قرض أو تمويل','landmark'],card:['بطاقة ائتمان','wallet-cards'],other:['التزام آخر','receipt-text']};
function wealthCalc(){const items=live('wealth').filter(w=>w.kind!=='snap');const A=[],Lb=[];const ad=(arr,t,v,h,ic)=>{v=r3(v);if(v>0.0005)arr.push({auto:true,name:t,value:v,h,ic})};
 ad(A,'ديون مستحقة لك',live('receivables').filter(r=>r.status!=='written_off').reduce((t,r)=>t+recCalc(r).remaining,0),'#/debts','hand-coins');
 ad(A,'متأخرات إيجار مستحقة',live('rentals').reduce((t,r)=>t+rentCalc(r).arrears,0),'#/rents','key-round');
 ad(A,'شيكات واردة غير مرتبطة لم تُحصَّل',live('cheques').filter(c=>c.dir!=='out'&&chqOpen(c)&&!c.rentalId&&!c.receivableId).reduce((t,c)=>t+num(c.amount),0),'#/cheques','wallet-cards');
 ad(A,'أرصدة العُهد النقدية',live('pettyCash').reduce((t,p)=>t+Math.max(0,pcCalc(p).remaining),0),'#/vendors','wallet');
 ad(Lb,'تأمينات المستأجرين (تُرد عند الإخلاء)',live('rentals').filter(r=>!r.endedAt).reduce((t,r)=>t+num(r.deposit),0),'#/rents','key-round');
 ad(Lb,'فواتير والتزامات غير مدفوعة',live('invoices').filter(i=>i.status==='commitment').reduce((t,i)=>t+loc(i),0),'#/archive?status=commitment','hourglass');
 ad(Lb,'شيكات صادرة لم تُصرف',live('cheques').filter(c=>c.dir==='out'&&chqOpen(c)).reduce((t,c)=>t+num(c.amount),0),'#/cheques?dir=out','wallet-cards');
 const ks=live('contracts').filter(k=>k.status!=='closed').map(k=>kCalc(k));
 ad(Lb,'مستحق للمقاولين حسب الإنجاز',ks.reduce((t,c)=>t+c.allowed,0),'#/contracts','hammer');ad(Lb,'محجوزات ضمان للمقاولين',ks.reduce((t,c)=>t+c.retHeld,0),'#/contracts','lock');
 for(const w of items)(w.kind==='liability'?Lb:A).push({...w,value:r3(num(w.value)),ic:(w.kind==='liability'?W_LT:W_AT)[w.type]?.[1]||'package'});
 const assets=r3(A.reduce((t,x)=>t+x.value,0)),liabs=r3(Lb.reduce((t,x)=>t+x.value,0));
 return{A,Lb,assets,liabs,net:r3(assets-liabs),cash:r3(items.filter(w=>w.kind==='asset'&&w.type==='cash').reduce((t,w)=>t+num(w.value),0)),hasCash:items.some(w=>w.kind==='asset'&&w.type==='cash')}}
async function wealthSnap(){const c=wealthCalc();if(!c.assets&&!c.liabs)return;const m=today().slice(0,7),id='snap_'+m;const ex=byId('wealth',id);
 if(ex&&Math.abs(num(ex.net)-c.net)<0.001&&Math.abs(num(ex.assets)-c.assets)<0.001)return;await save('wealth',{id,kind:'snap',month:m,assets:c.assets,liabs:c.liabs,net:c.net,name:'لقطة '+m})}
function vWealth(){const c=wealthCalc();const snaps=live('wealth').filter(w=>w.kind==='snap').sort((a,b)=>a.month.localeCompare(b.month)).slice(-12);
 const row=(x,kind)=>x.auto?`<div class="li" data-act="open" data-h="${x.h}"><div class="thumb">${I(x.ic)}</div><div class="grow"><div class="t">${esc(x.name)}</div><div class="small muted">يُحسب تلقائياً من البرنامج</div></div><b>${M(x.value)}</b></div>`
  :`<div class="li" data-act="wEdit" data-id="${x.id}"><div class="thumb">${I(x.ic)}</div><div class="grow"><div class="t">${esc(x.name)}</div><div class="small muted">${esc(((kind==='liability'?W_LT:W_AT)[x.type]||['—'])[0])}${x.valuedAt?' · قيمة '+esc(x.valuedAt):''}${num(x.monthly)?' · قسط شهري '+M(num(x.monthly)):''}${x.valuedAt&&dayDiff(x.valuedAt)<-180?' · <span style="color:var(--warn)">حدّث القيمة</span>':''}</div></div><b>${M(x.value)}</b></div>`;
 setTimeout(()=>{wealthSnap();const el=$('#chW');if(el&&snaps.length>1)lineChart(el,snaps.map(s=>AR_MONTHS[+s.month.slice(5)-1].slice(0,3)+' '+s.month.slice(2,4)),[{name:'صافي الثروة',vals:snaps.map(s=>num(s.net)),cls:'s1'}])},0);
 return{title:'صافي الثروة',tab:'more',html:`<div class="card nwhero"><div class="l">صافي الثروة</div><div class="v" style="color:${c.net<0?'var(--bad)':'var(--ink)'}">${M(c.net)}</div>
 <div class="nwsplit"><span>ما تملك <b>${M(c.assets)}</b></span><span>ما عليك <b>${M(c.liabs)}</b></span></div>
 <div class="bar"><i class="g" style="width:${c.assets+c.liabs?Math.round(c.assets/(c.assets+c.liabs)*100):0}%"></i></div></div>
 ${snaps.length>1?`<div class="panel" style="margin-bottom:12px"><div class="ph"><div><h3>التطور الشهري</h3><div class="sub">لقطة تلقائية كل شهر</div></div></div><div class="chart" id="chW" style="height:200px" role="img" aria-label="رسم تطور صافي الثروة"></div></div>`:''}
 <div class="dgrid2"><div class="card"><div class="hdr"><h3>ما تملك</h3><button class="btn sm pri" data-act="wNew" data-k="asset">${I('plus')} أصل</button></div>${c.A.map(x=>row(x,'asset')).join('')||'<div class="small muted">أضف رصيدك النقدي في البنوك، وقيمة العقارات والمركبات والاستثمارات.</div>'}
 ${c.hasCash?'':`<div class="hint info small" style="margin-top:8px">أضف «نقد وحسابات بنكية» برصيدك الحالي، فهو نقطة البداية في توقّع السيولة.</div>`}</div>
 <div class="card"><div class="hdr"><h3>ما عليك</h3><button class="btn sm" data-act="wNew" data-k="liability">${I('plus')} التزام</button></div>${c.Lb.map(x=>row(x,'liability')).join('')||'<div class="small muted">لا التزامات مسجلة.</div>'}</div></div>
 <div class="small muted">القيم اليدوية تقديرية بحسب ما تدخله. حدّث قيمة العقارات والمركبات كل ستة أشهر تقريباً.</div>`}}
function wModal(w,kind){w=w||{kind,type:kind==='liability'?'loan':'cash',valuedAt:today()};const T=w.kind==='liability'?W_LT:W_AT;
 openModal(`<h3>${w.id?'تعديل':'إضافة'} ${w.kind==='liability'?'التزام':'أصل'}</h3>
 <div class="fg"><label class="f"><span>الاسم *</span><input id="w_name" value="${esc(w.name)}" placeholder="${w.kind==='liability'?'مثال: تمويل المنزل':'مثال: حساب بنك مسقط'}"></label>
 <label class="f"><span>النوع</span><select id="w_type">${opts(Object.fromEntries(Object.entries(T).map(([k,v])=>[k,v[0]])),w.type)}</select></label>
 <label class="f"><span>${w.kind==='liability'?'المبلغ المتبقي':'القيمة الحالية'} (${esc(cur())}) *</span><input id="w_val" inputmode="decimal" value="${esc(w.value??'')}"></label>
 <label class="f"><span>تاريخ التقييم</span><input type="date" id="w_at" value="${esc(w.valuedAt||today())}"></label>
 ${w.kind==='liability'?`<label class="f"><span>القسط الشهري</span><input id="w_mon" inputmode="decimal" value="${esc(w.monthly??'')}" placeholder="اختياري"></label>`:''}</div>
 ${w.kind==='liability'?'<div class="small muted">القسط الشهري يدخل في توقّع السيولة. إن كان مسجلاً في «الفواتير الشهرية» فاتركه فارغاً حتى لا يُحتسب مرتين.</div>':''}
 <label class="f"><span>ملاحظات</span><input id="w_notes" value="${esc(w.notes)}"></label>
 <div class="btns"><button class="btn pri" data-act="wSave" data-id="${esc(w.id||'')}" data-k="${w.kind}">حفظ</button>${w.id?`<button class="btn danger" data-act="wDel" data-id="${w.id}">${I('trash-2')} حذف</button>`:''}<button class="btn" data-act="close">إلغاء</button></div>`);setTimeout(()=>{const x=$('#w_name');if(x&&document.activeElement===document.body)x.focus()},50)}

/* ================= رسم خطي (يمين ← يسار للزمن) ================= */
function lineChart(el,labels,series){const w=el.clientWidth||600,h=el.clientHeight||220,pl=8,pr=52,pt=12,pb=26;const all=series.flatMap(s=>s.vals).concat([0]);let mn=Math.min(...all),mx=Math.max(...all);if(mx===mn){mx+=1;mn-=1}
 const pad=(mx-mn)*.08;mn-=pad;mx+=pad;const n=labels.length;const X=i=>w-pr-(n<2?0:i*(w-pr-pl)/(n-1));const Y=v=>pt+(mx-v)/(mx-mn)*(h-pt-pb);
 const ticks=[mn,(mn+mx)/2,mx].map(v=>`<text x="${w-pr+6}" y="${Y(v)+4}" class="lc-t" text-anchor="start">${compact(v)}</text><line x1="${pl}" x2="${w-pr}" y1="${Y(v)}" y2="${Y(v)}" class="lc-g"/>`).join('');
 const zero=mn<0&&mx>0?`<line x1="${pl}" x2="${w-pr}" y1="${Y(0)}" y2="${Y(0)}" class="lc-z"/>`:'';
 const lines=series.map(s=>`<polyline points="${s.vals.map((v,i)=>X(i).toFixed(1)+','+Y(v).toFixed(1)).join(' ')}" class="lc-l ${s.cls}"/>${s.vals.map((v,i)=>`<circle cx="${X(i).toFixed(1)}" cy="${Y(v).toFixed(1)}" r="3.5" class="lc-d ${s.cls} ${v<0?'neg':''}"><title>${esc(labels[i])}: ${esc(mt(v))}</title></circle>`).join('')}`).join('');
 const lab=labels.map((l,i)=>i%Math.ceil(n/8)===0||i===n-1?`<text x="${X(i)}" y="${h-6}" class="lc-t" text-anchor="middle">${esc(l)}</text>`:'').join('');
 el.innerHTML=`<svg viewBox="0 0 ${w} ${h}" width="100%" height="100%" role="presentation">${ticks}${zero}${lines}${lab}</svg>`}

/* ================= توقّع السيولة و«ماذا لو» ================= */
let WIF={rent:0,rentFrom:1,vac:'',vacFrom:1,proj:'',over:0,xo:0,xoM:1,xi:0,xiM:1};
function fcMonths(){const now=new Date();return Array.from({length:12},(_,k)=>mKey(new Date(now.getFullYear(),now.getMonth()+k,1)))}
function forecast(sc){const ms=fcMonths(),td=today();const idx=d=>{const m=(d||'').slice(0,7);if(!m)return -1;const i=ms.indexOf(m);return i>=0?i:(m<ms[0]?0:-1)};
 const rows=ms.map(m=>({m,inR:0,inD:0,inX:0,outB:0,outC:0,outQ:0,outK:0,outL:0,outX:0}));const add=(d,k,v)=>{const i=typeof d==='number'?d:idx(d);if(i>=0&&i<12&&v>0.0005)rows[i][k]=r3(rows[i][k]+v)};
 for(const r of live('rentals')){if(r.endedAt)continue;const c=rentCalc(r);const vac=sc&&sc.vac===r.id;
  if(c.arrears&&!(vac&&sc.vacFrom<=0))add(0,'inR',c.arrears);
  for(const x of c.cov){if(x.d<=td)continue;const left=r3(c.amt-x.paid);const i=idx(x.d);if(i<0||left<=0)continue;let v=left;if(sc){if(vac&&i>=sc.vacFrom)continue;if(sc.rent&&i>=sc.rentFrom)v=r3(v*(1+sc.rent/100))}add(i,'inR',v)}}
 for(const r of live('receivables')){if(r.status==='written_off')continue;const c=recCalc(r);if(c.remaining<=0)continue;
  if((r.installments||[]).length){let cum=0;for(const it of [...r.installments].sort((a,b)=>(a.dueDate||'').localeCompare(b.dueDate||''))){const before=cum;cum+=num(it.amount);const un=r3(Math.min(num(it.amount),Math.max(0,cum-c.paid)));if(un>0&&before+0.0005>=0)add(it.dueDate||td,'inD',un)}}
  else if(r.dueDate)add(r.dueDate,'inD',c.remaining)}
 for(const c of live('cheques'))if(c.dir!=='out'&&chqOpen(c)&&!c.rentalId&&!c.receivableId)add(c.dueDate||td,'inD',num(c.amount));
 const vIdx=new Set();for(const r of live('recurring')){if(r.active===false)continue;ms.forEach((m,k)=>{const p=billPeriod(r,m);if(p&&p.st!=='paid'){add(k,'outB',p.amt);if(p.inv)vIdx.add(p.inv.id)}})}
 for(const i of live('invoices'))if(i.status==='commitment'&&!vIdx.has(i.id))add(i.date||td,i.recurringId?'outB':'outC',loc(i));
 const heldK={};for(const c of live('cheques'))if(c.dir==='out'&&chqOpen(c)){add(c.dueDate||td,'outQ',num(c.amount));if(c.contractId)heldK[c.contractId]=(heldK[c.contractId]||0)+num(c.amount)}
 for(const k of live('contracts').filter(k=>k.status!=='closed')){const c=kCalc(k);add(0,'outK',Math.max(0,c.allowed-(heldK[k.id]||0)))}
 for(const w of live('wealth'))if(w.kind==='liability'&&num(w.monthly)>0){let left=num(w.value);for(let k=0;k<12&&left>0.0005;k++){const v=Math.min(num(w.monthly),left);add(k,'outL',v);left-=v}}
 if(sc){if(sc.proj&&sc.over){const p=byId('projects',sc.proj);const b=p?projStats(p).budget:0;const x=r3(b*sc.over/100/3);for(let k=1;k<=3;k++)add(k,'outX',x)}
  if(sc.xo)add(+sc.xoM,'outX',num(sc.xo));if(sc.xi)add(+sc.xiM,'inX',num(sc.xi))}
 const start=wealthCalc().cash;let bal=start;let minB=Infinity,minI=0,neg=-1;
 for(const [i,r] of rows.entries()){r.inn=r3(r.inR+r.inD+r.inX);r.out=r3(r.outB+r.outC+r.outQ+r.outK+r.outL+r.outX);r.net=r3(r.inn-r.out);bal=r3(bal+r.net);r.bal=bal;if(bal<minB){minB=bal;minI=i}if(bal<0&&neg<0)neg=i}
 return{ms,rows,start,minB,minI,neg,end:bal,inn:r3(rows.reduce((t,r)=>t+r.inn,0)),out:r3(rows.reduce((t,r)=>t+r.out,0))}}
const mLabel=m=>`${AR_MONTHS[+m.slice(5)-1]} ${m.slice(0,4)}`;
function scActive(){return !!(WIF.rent||WIF.vac||(WIF.proj&&WIF.over)||WIF.xo||WIF.xi)}
function fcOut(){const b=forecast(null),on=scActive(),s=on?forecast(WIF):null;const ms=b.ms;
 const sum=(f,lab)=>`<div class="stat"><div class="l">${lab}</div><div class="v" style="color:${f.minB<0?'var(--bad)':'var(--ink)'}">${M(f.minB)}</div><div class="small muted">أقل رصيد · ${mLabel(ms[f.minI])}${f.neg>=0?` · <b style="color:var(--bad)">عجز من ${mLabel(ms[f.neg])}</b>`:''}</div></div>`;
 const T=s||b;
 setTimeout(()=>{const el=$('#chFc');if(el)lineChart(el,ms.map(m=>AR_MONTHS[+m.slice(5)-1].slice(0,3)),[{name:'الأساسي',vals:b.rows.map(r=>r.bal),cls:'s1'},...(s?[{name:'السيناريو',vals:s.rows.map(r=>r.bal),cls:'s2'}]:[])])},0);
 return `<div class="grid"><div class="stat"><div class="l">الرصيد النقدي الآن</div><div class="v">${M(b.start)}</div><div class="small muted"><a href="#/wealth">من صافي الثروة</a></div></div>
 <div class="stat"><div class="l">الداخل المتوقع (12 شهراً)</div><div class="v" style="color:var(--ok)">${M(T.inn)}</div></div><div class="stat"><div class="l">الخارج المتوقع (12 شهراً)</div><div class="v" style="color:var(--warn)">${M(T.out)}</div></div>
 ${sum(b,on?'الأساسي':'الرصيد المتوقع')}${s?sum(s,'مع السيناريو'):''}</div>
 ${s?`<div class="hint ${s.end<b.end?'warn':'info'} small">بنهاية 12 شهراً يصبح رصيدك <b>${M(s.end)}</b> بدل ${M(b.end)} (فرق ${M(r3(s.end-b.end))}).${s.neg>=0&&b.neg<0?` <b>هذا السيناريو يُدخلك في عجز ابتداءً من ${mLabel(ms[s.neg])}.</b>`:''}</div>`:''}
 <div class="panel" style="margin-bottom:12px"><div class="ph"><div><h3>الرصيد المتوقع شهرياً</h3><div class="sub"><span class="lgd s1"></span> الأساسي${s?' <span class="lgd s2"></span> مع السيناريو':''}</div></div></div><div class="chart" id="chFc" style="height:220px" role="img" aria-label="رسم الرصيد المتوقع"></div></div>
 <div class="card"><h3>التفاصيل الشهرية${s?' (مع السيناريو)':''}</h3><div class="scrollx"><table class="t fct"><tr><th>الشهر</th><th>إيجارات</th><th>ديون وشيكات</th><th>فواتير شهرية</th><th>التزامات</th><th>مقاولون وشيكات صادرة</th><th>أقساط</th>${s?'<th>السيناريو</th>':''}<th>الصافي</th><th>الرصيد</th></tr>
 ${T.rows.map(r=>`<tr><td>${mLabel(r.m)}</td><td>${r.inR?M(r.inR):'—'}</td><td>${r.inD?M(r.inD):'—'}</td><td>${r.outB?'−'+fmt(r.outB):'—'}</td><td>${r.outC?'−'+fmt(r.outC):'—'}</td><td>${r.outQ+r.outK?'−'+fmt(r3(r.outQ+r.outK)):'—'}</td><td>${r.outL?'−'+fmt(r.outL):'—'}</td>${s?`<td>${r.inX-r.outX?fmt(r3(r.inX-r.outX)):'—'}</td>`:''}<td style="color:${r.net<0?'var(--bad)':'var(--ok)'}">${fmt(r.net)}</td><td><b style="color:${r.bal<0?'var(--bad)':'var(--ink)'}">${fmt(r.bal)}</b></td></tr>`).join('')}</table></div>
 <div class="small muted" style="margin-top:8px">الشهر الأول يشمل المتأخرات المتوقع تحصيلها والمستحق للمقاولين حسب الإنجاز. الإيجارات تُحتسب حتى نهاية العقد المسجلة فقط.</div></div>`}
function vForecast(){const ms=fcMonths();const mo=(id,v)=>`<select id="${id}">${ms.map((m,k)=>`<option value="${k}" ${+v===k?'selected':''}>${mLabel(m)}</option>`).join('')}</select>`;const wc=wealthCalc();
 return{title:'توقّع السيولة',tab:'more',html:`${wc.hasCash?'':`<div class="card"><h3>${I('landmark')} ما رصيدك النقدي الحالي؟</h3><div class="small muted" style="margin-bottom:8px">مجموع ما في حساباتك البنكية ونقدك الآن. هو نقطة بداية التوقّع، ويُحفظ في «صافي الثروة» لتحدّثه متى شئت.</div><div class="row"><input id="fc_cash" inputmode="decimal" placeholder="0.000" style="max-width:220px"><button class="btn pri" data-act="fcCash">حفظ</button></div></div>`}
 <div id="fcOut">${fcOut()}</div>
 <div class="card"><div class="hdr"><h3>${I('sliders-horizontal')} ماذا لو؟</h3><button class="btn sm" data-act="wifReset">إعادة ضبط</button></div><div class="small muted" style="margin:-4px 0 10px">جرّب قراراً قبل اتخاذه وشاهد أثره على رصيدك. لا يُحفظ شيء.</div>
 <div class="wif"><div class="wrow"><span>تغيير الإيجارات</span><input id="wf_rent" inputmode="decimal" value="${WIF.rent||''}" placeholder="مثال: 5 أو −10" aria-label="نسبة تغيير الإيجارات">%<span class="muted">من</span>${mo('wf_rentFrom',WIF.rentFrom)}</div>
 <div class="wrow"><span>خروج مستأجر</span><select id="wf_vac">${opts(Object.fromEntries(live('rentals').filter(r=>!r.endedAt).map(r=>[r.id,r.tenantName+' · '+rentUnit(r)])),WIF.vac,'— لا —')}</select><span class="muted">من</span>${mo('wf_vacFrom',WIF.vacFrom)}</div>
 <div class="wrow"><span>تجاوز ميزانية مشروع</span><select id="wf_proj">${projOpts(WIF.proj,'— لا —')}</select><input id="wf_over" inputmode="decimal" value="${WIF.over||''}" placeholder="10" aria-label="نسبة التجاوز">%<span class="muted">على 3 أشهر</span></div>
 <div class="wrow"><span>مصروف طارئ</span><input id="wf_xo" inputmode="decimal" value="${WIF.xo||''}" placeholder="0.000" aria-label="مبلغ المصروف الطارئ"><span class="muted">في</span>${mo('wf_xoM',WIF.xoM)}</div>
 <div class="wrow"><span>دخل إضافي</span><input id="wf_xi" inputmode="decimal" value="${WIF.xi||''}" placeholder="0.000" aria-label="مبلغ الدخل الإضافي"><span class="muted">في</span>${mo('wf_xiM',WIF.xiM)}</div></div></div>`}}
function wifRead(){const g=id=>$('#'+id)?.value??'';WIF={rent:num(String(g('wf_rent')).replace('−','-')),rentFrom:+g('wf_rentFrom')||0,vac:g('wf_vac'),vacFrom:+g('wf_vacFrom')||0,proj:g('wf_proj'),over:num(g('wf_over')),xo:num(g('wf_xo')),xoM:+g('wf_xoM')||0,xi:num(g('wf_xi')),xiM:+g('wf_xiM')||0};$('#fcOut').innerHTML=fcOut()}
"""
rep("\n/* ================= الشيكات المؤجلة ================= */", MOD + "\n/* ================= الشيكات المؤجلة ================= */")

# ---------- معالجات ----------
rep(" chqDir:el=>{", r""" dismissAlert:async el=>{S.settings.dismissedAlerts=[...(S.settings.dismissedAlerts||[]),el.dataset.k].slice(-300);await saveSettings();rerender()},
 wNew:el=>wModal(null,el.dataset.k),wEdit:el=>wModal(byId('wealth',el.dataset.id)),
 wSave:async el=>{const name=$('#w_name').value.trim(),val=r3(num($('#w_val').value));if(!name||!(val>=0)||$('#w_val').value.trim()==='')return toast('أدخل الاسم والقيمة');
  const old=el.dataset.id?byId('wealth',el.dataset.id):null;const w={...(old||{id:uid('wl'),kind:el.dataset.k}),name,type:$('#w_type').value,value:val,valuedAt:$('#w_at').value||today(),notes:$('#w_notes').value.trim()};if($('#w_mon'))w.monthly=r3(num($('#w_mon').value));
  await commit('wealth',w,'تم الحفظ');closeModal();await wealthSnap();rerender()},
 wDel:async el=>{if(!await ask('حذف هذا البند؟',{ok:'حذف',danger:true}))return;await softDelete('wealth',el.dataset.id,'تم الحذف');closeModal();rerender()},
 fcCash:async()=>{const v=$('#fc_cash').value.trim();if(v==='')return toast('أدخل الرصيد');await commit('wealth',{id:uid('wl'),kind:'asset',type:'cash',name:'الرصيد النقدي',value:r3(num(v)),valuedAt:today()},'تم حفظ الرصيد');rerender()},
 wifReset:()=>{WIF={rent:0,rentFrom:1,vac:'',vacFrom:1,proj:'',over:0,xo:0,xoM:1,xi:0,xiM:1};rerender()},
 chqDir:el=>{""")
rep(" if(t.id==='k_p'){", """ if(t.id&&t.id.startsWith('wf_')){wifRead();return}
 if(t.id==='k_p'){""")
rep("async function bgJobs(){try{await runRecurring()}catch(_){}", "async function bgJobs(){try{await runRecurring()}catch(_){}try{await wealthSnap()}catch(_){}")

CSS = r"""
/* ===== التنبيهات والثروة والتوقّع ===== */
.aix{background:none;border:0;color:var(--muted);width:28px;height:28px;border-radius:6px;display:grid;place-items:center;cursor:pointer;flex:none}.aix:hover{background:var(--line);color:var(--ink)}.aix .i{width:15px;height:15px}
.attmore summary{cursor:pointer;color:var(--pri);font-size:13.5px;padding:8px 4px;list-style:none}.attmore summary::-webkit-details-marker{display:none}
.nwhero{text-align:center;padding:22px 16px}.nwhero .l{color:var(--muted);font-size:13.5px}.nwhero .v{font-size:32px;font-weight:700;margin:4px 0 10px;font-variant-numeric:tabular-nums}
.nwsplit{display:flex;justify-content:space-between;font-size:13.5px;color:var(--muted);margin-bottom:6px}.nwsplit b{color:var(--ink)}
.dgrid2{display:grid;grid-template-columns:1fr 1fr;gap:12px}.dgrid2>.card{margin:0}@media (max-width:820px){.dgrid2{grid-template-columns:1fr}.dgrid2>.card{margin-bottom:12px}}
.lc-t{font-size:11px;fill:var(--muted)}.lc-g{stroke:var(--line);stroke-width:1}.lc-z{stroke:var(--bad);stroke-dasharray:4 4;stroke-width:1}
.lc-l{fill:none;stroke-width:2.2;stroke-linejoin:round}.lc-l.s1{stroke:var(--pri)}.lc-l.s2{stroke:var(--warn);stroke-dasharray:6 4}
.lc-d{stroke:var(--card);stroke-width:1.5}.lc-d.s1{fill:var(--pri)}.lc-d.s2{fill:var(--warn)}.lc-d.neg{fill:var(--bad)}
.lgd{display:inline-block;width:14px;height:3px;border-radius:2px;vertical-align:middle;margin-inline:8px 4px}.lgd.s1{background:var(--pri)}.lgd.s2{background:var(--warn)}
.wif{display:grid;gap:8px}.wrow{display:flex;align-items:center;gap:8px;flex-wrap:wrap}.wrow>span:first-child{min-width:150px;font-weight:600;font-size:14px}.wrow input{width:110px}.wrow select{max-width:240px}
.fct td,.fct th{white-space:nowrap;font-variant-numeric:tabular-nums}
@media (max-width:640px){.wrow>span:first-child{min-width:100%}}
"""
i = s.index('</style>'); s = s[:i] + CSS + s[i:]
open(P, 'w', encoding='utf8').write(s)
print('ok v17b')

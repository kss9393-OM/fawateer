#!/usr/bin/env python3
# 1.8 (3): أربعة محاور (المصروفات، الدخل، أموالي، التقارير) في القائمة الجانبية وتبويبات الهاتف وصفحات المحاور، وسجل التعديلات
import sys, re
P = 'web/src.html'
s = open(P, encoding='utf8').read()

def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        sys.exit(f'expected {count} got {n}: {old[:110]!r}')
    s = s.replace(old, new)

# ---------- القائمة الجانبية المجمّعة ----------
a = s.index('const NAV=[['); b = s.index('];', a) + 2
s = s[:a] + """const NAV=[['home','home','house','الرئيسية'],
 'المصروفات',['projects','projects,project','folder','المشاريع'],['archive','archive,inv,invform','search','الأرشيف والفواتير'],['bills','bills,recurring','calendar-check','الفواتير الشهرية'],['contracts','contracts,contract','hammer','عقود المقاولين'],['vendors','vendors,prices','handshake','الجهات والعُهد'],
 'الدخل',['rents','rents,rent','key-round','الإيجارات'],['debts','debts,debt,debtform','hand-coins','الديون المستحقة لي'],['cheques','cheques','wallet-cards','الشيكات'],
 'أموالي',['accounts','accounts,account,recon','landmark','الحسابات'],['forecast','forecast','trending-up','توقّع السيولة'],['wealth','wealth','scale','صافي الثروة'],
 'التقارير',['analytics','analytics','chart-column','التحليلات'],['props','props','house','ربحية العقارات'],['aging','aging','hourglass','أعمار المتأخرات'],['vat','vat','file-text','ضريبة القيمة المضافة'],
 'النظام',['devices','devices,diag','cloud','المزامنة والأجهزة'],['backup','backup,trash','package','النسخ والتصدير'],['settings','settings,more','settings','الإعدادات']];
/* المحور الذي تنتمي إليه كل صفحة (لتبويبات الهاتف) */
const HUBOF={projects:'exp',project:'exp',archive:'exp',inv:'exp',invform:'exp',bills:'exp',recurring:'exp',contracts:'exp',contract:'exp',vendors:'exp',prices:'exp',
 rents:'inc',rent:'inc',debts:'inc',debt:'inc',debtform:'inc',cheques:'inc',aging:'inc',accounts:'money',account:'money',recon:'money',forecast:'money',wealth:'money',props:'money',vat:'money'};""" + s[b:]
s, n = re.subn(r"\$\{NAV\.map\(\(\[h,r,i,t,k\]\)=>`(<a href=\"#/\$\{h==='home'\?'':h\}\" data-r=\"\$\{r\}\" title=\"\$\{t\}\"><span class=\"sn-i\">\$\{I\(i\)\}</span><span class=\"sn-l\">\$\{t\}</span></a>)`\)\.join\(''\)\}",
               lambda m: "${NAV.map(x=>typeof x==='string'?`<div class=\"sn-g\"><span class=\"sn-l\">${x}</span></div>`:(([h,r,i,t])=>`" + m.group(1) + "`)(x)).join('')}", s)
if n != 1: sys.exit('sidenav map not found')

# ---------- تبويبات الهاتف ----------
a = s.index('<nav class="tabs">'); b = s.index('</nav>', a) + 6
tab = lambda h, t, ic, lbl: f' <a href="{h}" data-tab="{t}"><span class="ic"><svg class="i " aria-hidden="true"><use href="#i-{ic}"/></svg></span>{lbl}</a>\n'
s = s[:a] + '<nav class="tabs">\n' + tab('#/', 'home', 'house', 'الرئيسية') + tab('#/hub/exp', 'exp', 'receipt-text', 'المصروفات') + tab('#/hub/inc', 'inc', 'hand-coins', 'الدخل') + tab('#/hub/money', 'money', 'landmark', 'أموالي') + tab('#/more', 'more', 'menu', 'المزيد') + '</nav>' + s[b:]
rep("$$('.tabs a').forEach(a=>a.classList.toggle('on',a.dataset.tab===(v.tab||r)))",
    "{const ht=r==='hub'?parseHash().parts[1]:HUBOF[r]||(r==='home'?'home':(v.tab&&['home','exp','inc','money'].includes(v.tab)?v.tab:'more'));$$('.tabs a').forEach(a=>a.classList.toggle('on',a.dataset.tab===ht))}")
rep("case 'cheques':v=vCheques(q);break;", "case 'cheques':v=vCheques(q);break;case 'hub':v=vHub(parts[1]);break;")

# «المزيد»: التقارير والنظام فقط (البقية في المحاور)
rep("L2.map(([h,i,t,d])=>", "L2.filter(x=>MORE_KEEP.includes(x[0])).sort((a,b)=>MORE_KEEP.indexOf(a[0])-MORE_KEEP.indexOf(b[0])).map(([h,i,t,d])=>")

MOD = r"""
/* ================= صفحات المحاور ================= */
const MORE_KEEP=['#/analytics','#/prices','#/props','#/aging','#/vat','#/devices','#/backup','#/trash','#/settings','#/diag'];
function hubTile(h,ic,t,v,sub,cls){return `<a class="hubt" href="${h}"><span class="hubi">${I(ic)}</span><div class="grow"><div class="t">${t}</div>${v!=null?`<div class="v ${cls||''}">${v}</div>`:''}${sub?`<div class="small muted">${sub}</div>`:''}</div><span class="muted">${I('chevron-left')}</span></a>`}
function vHub(k){const mk=today().slice(0,7);let title='',quick='',tiles=[];
 if(k==='exp'){title='المصروفات';const ps=live('projects');const st=ps.map(projStats);const bud=st.reduce((t,x)=>t+x.budget,0),sp=st.reduce((t,x)=>t+x.spent,0);
  const mSp=r3(live('invoices').filter(i=>isSpent(i)&&(i.date||'').startsWith(mk)).reduce((t,i)=>t+loc(i),0));const bm=billMonthStats(mk);const ks=live('contracts').filter(x=>x.status!=='closed').map(kCalc);const over=r3(ks.reduce((t,c)=>t+c.over,0));
  quick=`<button class="btn pri" data-act="open" data-h="#/invform/new">${I('plus')} فاتورة جديدة</button><button class="btn" data-act="open" data-h="#/invform/new?mode=quick">${I('zap')} إدخال سريع</button>${PLAT==='mobile'||voiceOK()?`<button class="btn" data-act="voice">${I('mic')} بالصوت</button>`:''}`;
  tiles=[hubTile('#/archive','search','الأرشيف والفواتير',M(mSp),'مصروف هذا الشهر'),hubTile('#/projects','folder','المشاريع',ps.length,bud?`استهلاك الميزانيات ${Math.round(sp/bud*100)}%`:'لا ميزانيات بعد'),
   hubTile('#/bills','calendar-check','الفواتير الشهرية',bm.rows.length?`${bm.paid.length} من ${bm.rows.length}`:'—',bm.rows.length?(bm.late.length?`<b style="color:var(--bad)">${bm.late.length} متأخرة</b> · المتبقي ${M(bm.openAmt)}`:`مدفوعة هذا الشهر · المتبقي ${M(bm.openAmt)}`):'أضف الكهرباء والماء والإنترنت'),
   hubTile('#/contracts','hammer','عقود المقاولين',ks.length,over?`<b style="color:var(--bad)">مدفوع مقدماً ${M(over)}</b>`:'الدفع مقابل الإنجاز'),
   hubTile('#/vendors','handshake','الجهات والعُهد',live('vendors').length,'الموردون والمقاولون والعُهد النقدية'),hubTile('#/prices','tag','أسعار المواد',itemNames().length,'آخر سعر وأرخص مورد')]}
 else if(k==='inc'){title='الدخل';const rs=live('rentals').map(r=>({r,c:rentCalc(r)}));const exp=r3(rs.filter(x=>!x.r.endedAt).reduce((t,x)=>t+x.c.amt/freqOf(x.r)[1],0));
  const col=r3(live('rentals').flatMap(r=>r.payments||[]).filter(p=>(p.date||'').startsWith(mk)).reduce((t,p)=>t+num(p.amount),0));const late=rs.filter(x=>x.c.status==='late').length;
  const recs=live('receivables').filter(r=>r.status!=='written_off');const out=r3(recs.reduce((t,r)=>t+recCalc(r).remaining,0));const qs=live('cheques').filter(c=>c.dir!=='out'&&chqOpen(c));const ag=agingData();const agT=r3(ag.reduce((t,r)=>t+r.tot,0));
  quick=`<button class="btn pri" data-act="open" data-h="#/rents">${I('banknote')} تسجيل دفعة إيجار</button><button class="btn" data-act="open" data-h="#/debtform/new">${I('hand-coins')} دين جديد</button><button class="btn" data-act="chqNew">${I('wallet-cards')} شيك وارد</button>`;
  tiles=[hubTile('#/rents','key-round','الإيجارات',M(col),`محصّل هذا الشهر من ${M(exp)} متوقع${late?` · <b style="color:var(--bad)">${late} متأخر</b>`:''}`),hubTile('#/debts','hand-coins','الديون المستحقة لي',M(out),`${recs.filter(r=>recCalc(r).remaining>0).length} مدين`),
   hubTile('#/cheques','wallet-cards','الشيكات',M(r3(qs.reduce((t,c)=>t+num(c.amount),0))),`${qs.length} شيك لم يُحصَّل${live('cheques').some(c=>c.status==='bounced')?' · <b style="color:var(--bad)">يوجد مرتجع</b>':''}`),
   hubTile('#/aging','hourglass','أعمار المتأخرات',M(agT),agT?`أقدم تأخير ${Math.max(0,...ag.map(r=>r.max))} يوم`:'لا متأخرات',agT?'bad':'')]}
 else{title='أموالي';k='money';const A=accs();const bal=accBalances();const tot=r3(A.reduce((t,a)=>t+(bal[a.id]||0),0));const f=forecast(null);const w=wealthCalc();const vq=vatData(`${today().slice(0,4)}-Q${Math.ceil(+today().slice(5,7)/3)}`);
  quick=A.length?`<button class="btn pri" data-act="txNew" data-k="transfer">${I('arrow-up-down')} تحويل</button><button class="btn" data-act="txNew" data-k="income">${I('plus')} دخل آخر</button>`:`<button class="btn pri" data-act="accNew" data-t="bank">${I('plus')} أضف حسابك البنكي</button>`;
  tiles=[hubTile('#/accounts','landmark','الحسابات',A.length?M(tot):'—',A.length?`${A.length} حساب`:'أضف حساباتك ليُحسب الرصيد تلقائياً'),hubTile('#/forecast','trending-up','توقّع السيولة',M(f.minB),`أقل رصيد متوقع · ${mLabel(f.ms[f.minI])}${f.neg>=0?' · <b style="color:var(--bad)">عجز متوقع</b>':''}`,f.minB<0?'bad':''),
   hubTile('#/wealth','scale','صافي الثروة',M(w.net),`تملك ${M(w.assets)} · عليك ${M(w.liabs)}`),hubTile('#/props','house','ربحية العقارات',propNames().length||'—','الدخل والمصروفات والعائد'),
   hubTile('#/vat','file-text','ضريبة القيمة المضافة',M(Math.abs(vq.net)),`${vq.net>=0?'مستحقة':'قابلة للاسترداد'} هذا الربع`),hubTile('#/analytics','chart-column','التحليلات',null,'الصرف الشهري والبنود والوسوم')]}
 return{title,tab:k,html:`<div class="btns" style="margin:0 0 12px">${quick}</div><div class="hubg">${tiles.join('')}</div>`}}

/* ================= سجل التعديلات ================= */
const AUD={invoices:{totalAmount:'المبلغ',status:'الحالة',date:'التاريخ',vendorName:'الجهة',paymentMethod:'طريقة الدفع',accountId:'الحساب',category:'التصنيف'},
 rentals:{rentAmount:'الإيجار',tenantName:'المستأجر',endDate:'نهاية العقد',endedAt:'إنهاء العقد',_paid:'إجمالي المدفوع'},receivables:{principalAmount:'المبلغ',debtorName:'المدين',_paid:'إجمالي المسدد',status:'الحالة'},
 cheques:{status:'الحالة',amount:'المبلغ',dueDate:'التاريخ',number:'الرقم'},contracts:{value:'قيمة العقد',_prog:'الإنجاز %',handoverDate:'التسليم',retentionReleased:'الإفراج عن الضمان'},accounts:{name:'الاسم',openingBalance:'الرصيد الافتتاحي',archived:'مؤرشف'}};
function audVal(o,f){if(!o)return '';if(f==='_paid')return r3((o.payments||o.repayments||[]).reduce((t,p)=>t+num(p.amount),0));if(f==='_prog'){const ms=o.milestones||[];const W=ms.reduce((t,m)=>t+num(m.weight),0)||1;return Math.round(ms.reduce((t,m)=>t+num(m.weight)*Math.min(100,num(m.progress)),0)/W)}const v=o[f];return v==null?'':v}
function auditTrack(coll,obj,prev){const A=AUD[coll];if(!A)return;const by=(typeof USER!=='undefined'&&USER&&USER.displayName)||'';const dev=PLAT==='mobile'?'الهاتف':PLAT==='desktop'?'الكمبيوتر':'المتصفح';
 if(!prev){if(!obj.createdBy)obj.createdBy=by;if(!obj._log)obj._log=[{at:nowISO(),by,dev,ch:[['+']]}];return}
 const ch=[];for(const f in A){const a=audVal(prev,f),b=audVal(obj,f);if(String(a)!==String(b))ch.push([f,a,b])}
 const base=obj._log||prev._log||[];obj.updatedBy=by;if(ch.length)obj._log=[...base,{at:nowISO(),by,dev,ch}].slice(-40);else if(base.length)obj._log=base}
function auditCard(coll,rec){const lg=rec._log||[];if(!lg.length)return rec.createdBy?`<div class="small muted">أنشأه ${esc(rec.createdBy)}</div>`:'';const A=AUD[coll]||{};
 const fv=(f,v)=>{if(v===''||v==null)return '—';if(f==='status')return L.status[v]||(CHQ_ST.in[v]||CHQ_ST.out[v]||[v])[0];if(f==='accountId')return accName(v)||'—';if(f==='paymentMethod')return L.pay[v]||v;if(typeof v==='boolean')return v?'نعم':'لا';if(typeof v==='number')return fmt(v);return v};
 return `<details class="card audit"><summary>${I('history')} سجل التعديلات <span class="badge gray">${lg.length}</span>${rec.updatedBy?` <span class="small muted">· آخر تعديل: ${esc(rec.updatedBy)}</span>`:''}</summary>${[...lg].reverse().map(e=>`<div class="aud"><div class="small muted">${esc(dt16(e.at))} · ${esc(e.by||'—')}${e.dev?' · '+esc(e.dev):''}</div><div>${e.ch.map(c=>c[0]==='+'?'أُنشئ':`<span class="audf">${esc(A[c[0]]||c[0])}:</span> ${esc(String(fv(c[0],c[1])))} ← <b>${esc(String(fv(c[0],c[2])))}</b>`).join('<br>')}</div></div>`).join('')}</details>`}
"""
rep("\n/* ================= الحسابات والأرصدة ================= */", MOD + "\n/* ================= الحسابات والأرصدة ================= */")

# الحفظ يسجّل التعديلات (ولا يسجّلها عند الدمج القادم من جهاز آخر)
rep("async function save(coll,obj,{touch=true}={}){const t=nowISO();subDelTrack(coll,obj);",
    "async function save(coll,obj,{touch=true,audit=touch}={}){const t=nowISO();if(audit)try{auditTrack(coll,obj,S[coll].find(x=>x.id===obj.id))}catch(_){}subDelTrack(coll,obj);")
rep("  if(m)await save(c,m);else await save(c,{...r},{touch:false});", "  if(m)await save(c,m,{audit:false});else await save(c,{...r},{touch:false});")
rep("else if((r.updatedAt||'')<(l.updatedAt||'')&&!r.deletedAt&&!l.deletedAt){const m=subMerge(c,l,r);if(m){await save(c,m);u++}}",
    "else if((r.updatedAt||'')<(l.updatedAt||'')&&!r.deletedAt&&!l.deletedAt){const m=subMerge(c,l,r);if(m){await save(c,m,{audit:false});u++}}")

# عرض السجل في صفحات التفاصيل
rep(""" <div class="small muted" style="margin-top:10px">أُنشئت ${esc(dt16(inv.createdAt))} · آخر تعديل ${esc(dt16(inv.updatedAt))}</div>`}}""",
    """ ${auditCard('invoices',inv)}<div class="small muted" style="margin-top:10px">أُنشئت ${esc(dt16(inv.createdAt))}${inv.createdBy?' بواسطة '+esc(inv.createdBy):''} · آخر تعديل ${esc(dt16(inv.updatedAt))}</div>`}}""")
rep(""" <div class="small muted">أُنشئ ${esc(dt16(r.createdAt))} · آخر تعديل ${esc(dt16(r.updatedAt))}</div>`}}""",
    """ ${auditCard('rentals',r)}<div class="small muted">أُنشئ ${esc(dt16(r.createdAt))}${r.createdBy?' بواسطة '+esc(r.createdBy):''} · آخر تعديل ${esc(dt16(r.updatedAt))}</div>`}}""")
rep(""":'<div class="muted small">لم تُستلم أي دفعة بعد</div>'}</div>`}}""", """:'<div class="muted small">لم تُستلم أي دفعة بعد</div>'}</div>${auditCard('receivables',r)}`}}""")
rep("""ومنها الشيكات الصادرة له عند صرفها.</div>'}</div>`}}""", """ومنها الشيكات الصادرة له عند صرفها.</div>'}</div>${auditCard('contracts',k)}`}}""")

CSS = r"""
/* ===== المحاور والتنقل المجمّع ===== */
body.desk .sidenav .sn{overflow-y:auto;min-height:0;padding-bottom:6px}body.desk .sidenav .sn a{padding-block:7px}
.sn-g{font-size:11.5px;font-weight:600;color:var(--muted);padding:12px 10px 3px;letter-spacing:.2px}
body.desk.navc .sn-g{padding:4px 0;margin:6px 12px 2px;border-top:1px solid var(--line)}body.desk.navc .sn-g .sn-l{display:none}
.hubg{display:grid;grid-template-columns:1fr 1fr;gap:10px}@media (max-width:760px){.hubg{grid-template-columns:1fr}}
.hubt{display:flex;align-items:center;gap:12px;padding:14px;border:1px solid var(--line);border-radius:10px;background:var(--card);color:var(--ink);text-decoration:none}.hubt:hover{border-color:var(--line2)}
.hubi{width:42px;height:42px;border-radius:10px;background:var(--pri2);color:var(--pri);display:grid;place-items:center;flex:none}.hubi .i{width:22px;height:22px}
.hubt .t{font-weight:600}.hubt .v{font-size:19px;font-weight:700;margin:2px 0;font-variant-numeric:tabular-nums}.hubt .v.bad{color:var(--bad)}
details.audit summary{cursor:pointer;display:flex;align-items:center;gap:8px;font-weight:600;list-style:none}details.audit summary::-webkit-details-marker{display:none}
.aud{padding:8px 0;border-top:1px dashed var(--line);font-size:13.5px}.aud:first-of-type{margin-top:8px}.audf{color:var(--muted)}
"""
i = s.index('</style>'); s = s[:i] + CSS + s[i:]
open(P, 'w', encoding='utf8').write(s)
print('ok nav')

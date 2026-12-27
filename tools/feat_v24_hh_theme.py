#!/usr/bin/env python3
# 2.4: (1) مصروف البيت تحكمه صلاحية العُهدة لا صلاحية الفواتير + قالب «متابعة ومصروف البيت» + تعديل وحذف مصروفات البيت
#      (2) ألوان التطبيق: كلاسيكي، وردي، أزرق، بنفسجي، كحلي، رمادي (لكل جهاز)
import re, sys
P = 'web/src.html'
s = open(P, encoding='utf8').read()

def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        sys.exit(f'expected {count} got {n}: {old[:110]!r}')
    s = s.replace(old, new)

# ================= (1) الصلاحيات ومصروف البيت =================
rep("function canRead(c,d){const p=PERMS();if(!p)return true;if(lvl(c)<1)return false;",
    "function canRead(c,d){const p=PERMS();if(!p)return true;if(c==='invoices'&&d.pettyCashId&&lvl('pettyCash')>=1&&inScope('pettyCash',d.pettyCashId))return true;if(lvl(c)<1)return false;")
a = s.index('function permOK(c,obj,prev){'); b = s.index('\n return true}', a) + len('\n return true}')
s = s[:a] + """function permOK(c,obj,prev){const own=!prev||prev._owner===USER.id;
 /* مصروف من عُهدة: تحكمه صلاحية العُهدة، ولا يُربط بفاتورة شهرية أو مشروع، ولا يُنقل خارج العُهد المسموحة */
 if(c==='invoices'&&(obj.pettyCashId||(prev&&prev.pettyCashId))){const L=lvl('pettyCash');return L>=2&&!!obj.pettyCashId&&inScope('pettyCash',obj.pettyCashId)&&(!prev||(!!prev.pettyCashId&&inScope('pettyCash',prev.pettyCashId)))&&!obj.recurringId&&!(prev&&prev.recurringId)&&!(obj.allocations||[]).length&&(L>=3||own)}
 if(!(lvl(c)>=2&&canRead(c,obj)&&(!prev||canRead(c,prev))&&(!obj.deletedAt||lvl(c)>=3||own)))return false;
 if(c==='pettyCash'&&lvl(c)<3)return false;
 if(c==='invoices'&&(obj.recurringId||(prev&&prev.recurringId))&&lvl('recurring')<2)return false;
 return true}""" + s[b:]
rep("hhAdd:['pettyCash','invoices'],", "hhAdd:['pettyCash'],")

# القالب الجديد
rep("const PERM_TPL={family:'العائلة',viewer:'مشاهد فقط',entry:'مُدخل فواتير',full:'كاملة'};",
    "const PERM_TPL={household:'متابعة ومصروف البيت',family:'العائلة',viewer:'مشاهد فقط',entry:'مُدخل فواتير',full:'كاملة'};")
rep(" if(k==='viewer')return{tpl:'viewer',c:all,scope:{}};",
    " if(k==='household')return{tpl:'household',c:{...all,pettyCash:2},scope:{accounts:[],pettyCash:hhList().map(p=>p.id)}};\n if(k==='viewer')return{tpl:'viewer',c:all,scope:{}};")
rep("${p.tpl==='family'?'مناسب للزوجة:",
    "${p.tpl==='household'?'يتابع كل شيء دون أي إضافة أو تعديل على الفواتير، ويدير مصروف البيت: يسجّل مصروفاته ويعدّل ويحذف ما أضافه. اجعل «مصروف البيت والعُهد» «كامل» ليعبّئ العُهدة ويعدّل الميزانية ومصروفات الآخرين أيضاً.':p.tpl==='family'?'مناسب للزوجة:")
rep("{family:'العائلة: مصروف البيت والفواتير الشهرية والدراسة',viewer:'مشاهد فقط',",
    "{household:'متابعة ومصروف البيت: يشاهد فقط ويدير مصروف البيت',family:'العائلة: مصروف البيت والفواتير الشهرية والدراسة',viewer:'مشاهد فقط',")
rep("""<div class="small muted" style="margin:6px 0 10px">«مشاهدة» للاطلاع فقط دون أي إضافة أو دفع.""",
    """<div class="small muted" style="margin:6px 0 10px">مصروفات البيت تتبع صلاحية «مصروف البيت والعُهد» وحدها، لا صلاحية الفواتير. «مشاهدة» للاطلاع فقط دون أي إضافة أو دفع.""")

# صفحة مصروف البيت: من يملك «كامل» على العُهدة يعبّئ ويعدّل الإعدادات؛ وكلٌّ يعدّل ويحذف ما أضافه
rep("""${adm?`<div class="btns"><button class="btn sm" data-act="topup" data-id="${pc.id}">""",
    """${adm||lvl('pettyCash')>=3?`<div class="btns"><button class="btn sm" data-act="topup" data-id="${pc.id}">""")
rep("""${i.createdBy?' · أضافه '+esc(i.createdBy):''}${i.notes?' · '+esc(i.notes):''}</div></div><b>${M(loc(i))}</b></div>`).join('')""",
    """${i.createdBy?' · أضافه '+esc(i.createdBy):''}${i.notes?' · '+esc(i.notes):''}</div></div><b>${M(loc(i))}</b>${hhMine(i)?`<button class="btn sm ghost" data-act="hhExpEdit" data-id="${pc.id}" data-inv="${i.id}" title="تعديل" aria-label="تعديل">${I('pencil')}</button><button class="btn sm ghost" data-act="hhExpDel" data-inv="${i.id}" title="حذف" aria-label="حذف">${I('trash-2')}</button>`:''}</div>`).join('')""")
rep("function hhAddModal(pc){window._repImg=null;",
    "const hhMine=i=>!PERMS()||lvl('pettyCash')>=3||(lvl('pettyCash')>=2&&i._owner===USER.id);\nfunction hhAddModal(pc,inv){window._repImg=null;")
rep("""openModal(`<h3>مصروف جديد: ${esc(pc.name)}</h3>
 <div class="chips" id="hh_cats" style="margin-bottom:8px">${HH_CATS.map(([k,ic],i)=>`<button type="button" class="chip ${i===0?'on':''}" data-act="hhCat" data-v="${k}">${I(ic)} ${k}</button>`).join('')}</div>
 <div class="fg"><label class="f"><span>المبلغ *</span><input id="hh_amt" inputmode="decimal" autofocus></label><label class="f"><span>التاريخ</span><input type="date" id="hh_date" value="${today()}"></label>
 <label class="f"><span>المحل (اختياري)</span><input id="hh_vendor" list="dl_hhv"><datalist id="dl_hhv">${vs.map(v=>`<option value="${esc(v)}">`).join('')}</datalist></label><label class="f"><span>ملاحظة</span><input id="hh_note"></label></div>""",
    """const cat0=inv&&HH_CATS.some(x=>x[0]===inv.category)?inv.category:HH_CATS[0][0];openModal(`<h3>${inv?'تعديل مصروف':'مصروف جديد'}: ${esc(pc.name)}</h3>
 <div class="chips" id="hh_cats" style="margin-bottom:8px">${HH_CATS.map(([k,ic])=>`<button type="button" class="chip ${k===cat0?'on':''}" data-act="hhCat" data-v="${k}">${I(ic)} ${k}</button>`).join('')}</div>
 <div class="fg"><label class="f"><span>المبلغ *</span><input id="hh_amt" inputmode="decimal" value="${inv?esc(inv.totalAmount):''}" autofocus></label><label class="f"><span>التاريخ</span><input type="date" id="hh_date" value="${esc(inv?inv.date:today())}"></label>
 <label class="f"><span>المحل (اختياري)</span><input id="hh_vendor" list="dl_hhv" value="${esc(inv?inv.vendorName:'')}"><datalist id="dl_hhv">${vs.map(v=>`<option value="${esc(v)}">`).join('')}</datalist></label><label class="f"><span>ملاحظة</span><input id="hh_note" value="${esc(inv?inv.notes:'')}"></label></div>""")
rep("""<div class="btns"><button class="btn pri" data-act="hhAddSave" data-id="${pc.id}">حفظ</button><button class="btn" data-act="close">إلغاء</button></div>`);setTimeout(()=>{const e=$('#hh_amt');if(e)e.focus()},80)}""",
    """<div class="btns"><button class="btn pri" data-act="hhAddSave" data-id="${pc.id}" data-inv="${inv?inv.id:''}">حفظ</button><button class="btn" data-act="close">إلغاء</button></div>`);setTimeout(()=>{const e=$('#hh_amt');if(e)e.focus()},80)}""")
rep(""" hhAddSave:async el=>{const pc=byId('pettyCash',el.dataset.id);const amt=r3(num($('#hh_amt').value));if(!(amt>0))return toast('أدخل المبلغ');const cat=($('#hh_cats .chip.on')||{}).dataset?.v||'أخرى';""",
    """ hhExpEdit:el=>hhAddModal(byId('pettyCash',el.dataset.id),byId('invoices',el.dataset.inv)),
 hhExpDel:async el=>{if(!await ask('حذف هذا المصروف؟ يمكن استرجاعه من السلة.',{ok:'حذف',danger:true}))return;await softDelete('invoices',el.dataset.inv,'تم حذف المصروف');rerender()},
 hhAddSave:async el=>{const pc=byId('pettyCash',el.dataset.id);const amt=r3(num($('#hh_amt').value));if(!(amt>0))return toast('أدخل المبلغ');const cat=($('#hh_cats .chip.on')||{}).dataset?.v||'أخرى';
  if(el.dataset.inv){const o=clone(byId('invoices',el.dataset.inv));const vn0=$('#hh_vendor').value.trim();const v0=vn0?live('vendors').find(x=>norm(x.name)===norm(vn0)):null;Object.assign(o,{totalAmount:amt,category:cat,vendorName:vn0,vendorId:v0?v0.id:null,date:$('#hh_date').value||o.date,notes:$('#hh_note').value.trim()});
   if(window._repImg){const fn=`${o.id}_${(o.attachments||[]).length+1}.jpg`;await persistImage(fn,window._repImg);o.attachments=[...(o.attachments||[]),{id:uid('att'),type:'invoice_image',fileName:fn}]}
   await commit('invoices',o,'تم تعديل المصروف');closeModal();rerender();return}""")

# ================= (2) الألوان =================
rep(":root{--bg:#f2f5f4;--card:#fff;--ink:#1b2422;--muted:#66736f;--line:#e2e8e5;--pri:#0f766e;--pri2:#e4f2ef;",
    ":root{--pri-d:#0b4f4a;--pri-l:#14917f;--pri-c2:#5eb3a8;--bg:#f2f5f4;--card:#fff;--ink:#1b2422;--muted:#66736f;--line:#e2e8e5;--pri:#0f766e;--pri2:#e4f2ef;")
rep("background:linear-gradient(160deg,#0f766e,#0b4f4a)", "background:linear-gradient(160deg,var(--pri),var(--pri-d))")
rep("radial-gradient(120% 140% at 100% 0%,#14917f 0%,#0f766e 45%,#0b4f4a 100%)", "radial-gradient(120% 140% at 100% 0%,var(--pri-l) 0%,var(--pri) 45%,var(--pri-d) 100%)")
rep(".cbar i{display:block;height:100%;background:#0f766e;", ".cbar i{display:block;height:100%;background:var(--pri);")
rep("radial-gradient(120% 120% at 100% 0%,#14917f,#0f766e 45%,#0b4f4a)", "radial-gradient(120% 120% at 100% 0%,var(--pri-l),var(--pri) 45%,var(--pri-d))")
rep("background:linear-gradient(180deg,#0f766e,#0b4f4a)", "background:linear-gradient(180deg,var(--pri),var(--pri-d))")
rep("box-shadow:0 6px 18px rgba(15,118,110,.4)", "box-shadow:0 6px 18px color-mix(in srgb,var(--pri) 40%,transparent)")
rep("outline:3px solid rgba(15,118,110,.14)", "outline:3px solid color-mix(in srgb,var(--pri) 14%,transparent)")
rep(".hint.info{background:#f0f9f8;border-color:#cce8e3;color:#0b5f59}", ".hint.info{background:var(--pri2);border-color:color-mix(in srgb,var(--pri) 25%,transparent);color:var(--pri-h,var(--pri))}")
rep("bar:'#2aa597',bar2:'#2f6f68'}", "bar:cssv('--pri','#2aa597'),bar2:cssv('--pri-c2','#2f6f68')}")
rep("bar:'#0f766e',bar2:'#5eb3a8'}}", "bar:cssv('--pri','#0f766e'),bar2:cssv('--pri-c2','#5eb3a8')}}")
rep("const DARK_MQ=window.matchMedia?", "const ACCENTS={classic:['كلاسيكي','#0f766e'],pink:['وردي','#c2185b'],blue:['أزرق','#1d4ed8'],purple:['بنفسجي','#7c3aed'],navy:['كحلي','#1e3a8a'],graphite:['رمادي','#475569']};\nconst cssv=(k,f)=>{try{return getComputedStyle(document.documentElement).getPropertyValue(k).trim()||f}catch(_){return f}};\nconst DARK_MQ=window.matchMedia?")
rep("const h=document.documentElement;h.classList.toggle('dark',dark);", "const h=document.documentElement;h.classList.toggle('dark',dark);h.dataset.accent=ACCENTS[s.accent]?s.accent:'classic';")
rep("""<div class="f"><span>حجم الخط</span>""",
    """<div class="f"><span>لون التطبيق</span><div class="accs">${Object.entries(ACCENTS).map(([k,v])=>`<button data-act="setAccent" data-v="${k}" class="acc ${(s.accent||'classic')===k?'on':''}" aria-pressed="${(s.accent||'classic')===k}"><i style="background:${v[1]}"></i>${v[0]}</button>`).join('')}</div><div class="small muted">لكل جهاز لونه، فيختار كل عضو اللون على هاتفه.</div></div>
 <div class="f"><span>حجم الخط</span>""")
rep(" setFont:async el=>{", " setAccent:async el=>{S.settings.accent=el.dataset.v;await saveSettings();applyTheme();rerender()},\n setFont:async el=>{")
rep("'lastUpdCheck','lastUpdAt',", "'lastUpdCheck','lastUpdAt','accent',")

T = {  # light: pri, pri-h, pri2, pri-d, pri-l, c2 | dark: pri, pri-h, pri2, c2
 'pink':    ('#c2185b','#a3134c','#fdeaf2','#7a0f3a','#e0457b','#f29bbb', '#f06292','#f48fb1','#3b1626','#8c3a5b'),
 'blue':    ('#1d4ed8','#1e40af','#e8effd','#1e3a8a','#3b82f6','#93b4f5', '#60a5fa','#93c5fd','#172a46','#345e96'),
 'purple':  ('#7c3aed','#6d28d9','#f1eafd','#4c1d95','#9f67fa','#c4a8f8', '#a78bfa','#c4b5fd','#271e42','#5d4c9c'),
 'navy':    ('#1e3a8a','#172f70','#e7ecf7','#13245a','#2f55b8','#8ea3d6', '#7b97e0','#9db2ea','#1a2440','#3e5291'),
 'graphite':('#475569','#334155','#eef1f5','#1e293b','#64748b','#a8b3c2', '#94a3b8','#b6c2d1','#222a35','#4b5869'),
}
css = "\n/* ===== ألوان التطبيق ===== */\n"
for k,(p,h,p2,d,l,c2,dp,dh,dp2,dc2) in T.items():
    css += f"html[data-accent={k}]{{--pri:{p};--pri-h:{h};--pri2:{p2};--pri-d:{d};--pri-l:{l};--pri-c2:{c2}}}\n"
    css += f"html.dark[data-accent={k}]{{--pri:{dp};--pri-h:{dh};--pri2:{dp2};--pri-c2:{dc2}}}\n"
css += """.accs{display:flex;flex-wrap:wrap;gap:6px}
.acc{display:inline-flex;align-items:center;gap:6px;border:1px solid var(--line);background:var(--card);color:var(--ink);border-radius:99px;padding:5px 12px 5px 8px;font:inherit;font-size:13px;cursor:pointer}
.acc i{width:18px;height:18px;border-radius:50%;display:inline-block;box-shadow:inset 0 0 0 2px rgba(255,255,255,.35)}
.acc.on{border-color:var(--pri);box-shadow:0 0 0 2px color-mix(in srgb,var(--pri) 30%,transparent);font-weight:600}
"""
i = s.index('</style>'); s = s[:i] + css + s[i:]
rep("""<div class="bar"><i class="g" style="width:${v/cmax*100}%"></i></div><b>${fmt(v)}</b></div>`).join('')""", """<div class="bar"><i style="width:${v/cmax*100}%;background:var(--pri)"></i></div><b>${fmt(v)}</b></div>`).join('')""")
open(P, 'w', encoding='utf8').write(s)
print('ok v24')

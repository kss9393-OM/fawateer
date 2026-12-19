#!/usr/bin/env python3
# 2.3: بيانات العقار: الرقم المساحي، رقم القطعة، المربع، المساحة، الموقع ورابط الخريطة، الاستعمال، رقم سند الملكية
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
rep("""<label class="f"><span>القيمة التقديرية (${esc(cur())})</span><input id="pp_val" inputmode="decimal" value="${esc(p.value??'')}" placeholder="اختياري، لحساب العائد وصافي الثروة"></label></div>""",
    """<label class="f"><span>القيمة التقديرية (${esc(cur())})</span><input id="pp_val" inputmode="decimal" value="${esc(p.value??'')}" placeholder="اختياري، لحساب العائد وصافي الثروة"></label>
 <label class="f"><span>الاستعمال</span><select id="pp_use">${opts(Object.fromEntries(Object.entries(PROP_USE).map(([k,v])=>[k,v[0]])),p.usage||'','— غير محدد —')}</select></label></div>
 <details class="ppinfo" ${PROP_INFO.some(([k])=>p[k])?'open':''}><summary>${I('map')} بيانات الأرض والملكية</summary>
 <div class="fg"><label class="f"><span>الرقم المساحي</span><input id="pp_survey" dir="ltr" value="${esc(p.surveyNo)}" placeholder="مثال: 2-11-14-03-0045"></label>
 <label class="f"><span>رقم القطعة</span><input id="pp_plot" dir="ltr" value="${esc(p.plotNo)}"></label>
 <label class="f"><span>المربع</span><input id="pp_block" dir="ltr" value="${esc(p.blockNo)}"></label>
 <label class="f"><span>مساحة الأرض (م²)</span><input id="pp_area" inputmode="decimal" value="${esc(p.landArea??'')}"></label>
 <label class="f"><span>مساحة البناء (م²)</span><input id="pp_barea" inputmode="decimal" value="${esc(p.builtArea??'')}" placeholder="اختياري"></label>
 <label class="f"><span>رقم سند الملكية</span><input id="pp_deed" dir="ltr" value="${esc(p.deedNo)}" placeholder="اختياري"></label>
 <label class="f"><span>رابط الموقع على الخريطة</span><input id="pp_map" dir="ltr" inputmode="url" value="${esc(p.mapUrl)}" placeholder="الصقه من خرائط Google"></label></div></details>""")
rep("location:$('#pp_loc').value.trim(),value:r3(num($('#pp_val').value)),units};",
    "location:$('#pp_loc').value.trim(),value:r3(num($('#pp_val').value)),units,...propInfoRead()};")

# ---------- صفحة العقار ----------
rep("""return{title:p.name,back:true,tab:'inc',html:`<div class="card"><div class="hdr"><h2>${esc(p.name)}</h2></div>${p.location?`<div class="small muted">${I('map')} ${esc(p.location)}</div>`:''}""",
    """return{title:p.name,back:true,tab:'inc',html:`<div class="card"><div class="hdr"><h2>${esc(p.name)}</h2>${p.usage&&PROP_USE[p.usage]?`<span class="badge ${PROP_USE[p.usage][1]}">${PROP_USE[p.usage][0]}</span>`:''}</div>${p.location?`<div class="small muted">${I('map')} ${esc(p.location)}</div>`:''}""")
rep("""<button class="btn danger" data-act="propDel" data-id="${p.id}" title="حذف">${I('trash-2')}</button></div></div>""",
    """<button class="btn danger" data-act="propDel" data-id="${p.id}" title="حذف">${I('trash-2')}</button></div></div>${propInfoCard(p)}""")

# ---------- قائمة العقارات ----------
rep("""<div class="card"><div class="hdr"><h3><a href="#/property/${p.id}">${esc(p.name)}</a></h3>""",
    """<div class="card"><div class="hdr"><h3><a href="#/property/${p.id}">${esc(p.name)}</a>${p.usage&&PROP_USE[p.usage]?` <span class="badge ${PROP_USE[p.usage][1]}">${PROP_USE[p.usage][0]}</span>`:''}</h3>""")

MOD = r"""
/* ================= بيانات العقار ================= */
const PROP_USE={residential:['سكني','ok'],resCom:['سكني تجاري','vio'],commercial:['تجاري','warn'],industrial:['صناعي','gray'],tourism:['سياحي','info'],agricultural:['زراعي','ok']};
const PROP_INFO=[['surveyNo','الرقم المساحي','pp_survey',1],['plotNo','رقم القطعة','pp_plot',1],['blockNo','المربع','pp_block',1],['landArea','مساحة الأرض','pp_area',0],['builtArea','مساحة البناء','pp_barea',0],['deedNo','رقم سند الملكية','pp_deed',1],['mapUrl','رابط الخريطة','pp_map',0]];
const fi=n=>new Intl.NumberFormat('en-US',{maximumFractionDigits:0}).format(n);
const safeUrl=u=>/^https?:\/\/[^\s"'<>]+$/i.test(String(u||'').trim())?String(u).trim():'';
function propInfoRead(){const o={usage:($('#pp_use')||{}).value||''};for(const [k,,id] of PROP_INFO){const e=$('#'+id);if(!e)continue;const v=e.value.trim();o[k]=k==='landArea'||k==='builtArea'?(v===''?'':r3(num(v))):k==='mapUrl'?safeUrl(v):v}
 if(($('#pp_map')||{}).value&&!o.mapUrl)toast('رابط الخريطة غير صحيح فلم يُحفظ، الصق رابطاً يبدأ بـ https');return o}
function propInfoCard(p){const has=PROP_INFO.some(([k])=>p[k])||p.usage;const map=safeUrl(p.mapUrl)||(p.location?'https://www.google.com/maps/search/?api=1&query='+encodeURIComponent(p.location):'');
 const units=(p.units||[]).length;const ppm=num(p.landArea)&&num(p.value)?r3(num(p.value)/num(p.landArea)):0;
 const row=(l,v,copy)=>v?`<div class="pi"><span class="small muted">${l}</span><b ${copy?`dir="ltr" class="pinum"`:''}>${esc(v)}</b>${copy?`<button class="btn sm ghost" data-act="copyVal" data-v="${esc(v)}" title="نسخ" aria-label="نسخ ${l}">${I('copy')}</button>`:''}</div>`:'';
 return `<div class="card"><div class="hdr"><h3>${I('map')} بيانات العقار</h3>${map?`<a class="btn sm" href="${esc(map)}" target="_blank" rel="noopener">${I('map')} ${safeUrl(p.mapUrl)?'فتح الموقع':'البحث في الخريطة'}</a>`:''}</div>
 ${has?`<div class="pigrid">${row('الاستعمال',p.usage&&PROP_USE[p.usage]?PROP_USE[p.usage][0]:'')}${row('الموقع',p.location)}${row('الرقم المساحي',p.surveyNo,1)}${row('رقم القطعة',p.plotNo,1)}${row('المربع',p.blockNo,1)}
 ${row('مساحة الأرض',num(p.landArea)?fi(num(p.landArea))+' م²':'')}${row('مساحة البناء',num(p.builtArea)?fi(num(p.builtArea))+' م²':'')}${row('رقم سند الملكية',p.deedNo,1)}
 ${ppm?row('قيمة المتر التقديرية',mt(ppm)):''}${num(p.landArea)&&units?row('متوسط مساحة الوحدة من الأرض',fi(num(p.landArea)/units)+' م²'):''}</div>`
 :`<div class="small muted">أضف الرقم المساحي ورقم القطعة والمربع والمساحة والاستعمال، لتكون بيانات الملكية في متناولك عند البلدية أو البنك أو التقييم.</div><div class="btns"><button class="btn sm" data-act="propEdit" data-id="${p.id}">${I('pencil')} إضافة البيانات</button></div>`}</div>`}
"""
rep("\n/* ================= تقرير الإشغال ================= */", MOD + "\n/* ================= تقرير الإشغال ================= */")
rep(" propNew:()=>propModal(),", " copyVal:async el=>{try{await navigator.clipboard.writeText(el.dataset.v);toast('نُسخ: '+el.dataset.v)}catch(_){toast(el.dataset.v)}},\n propNew:()=>propModal(),")

CSS = r"""
/* ===== بيانات العقار ===== */
details.ppinfo{margin:8px 0;border:1px solid var(--line);border-radius:12px;padding:8px 10px}
details.ppinfo summary{cursor:pointer;font-weight:600;display:flex;align-items:center;gap:6px}
details.ppinfo[open] summary{margin-bottom:8px}
.pigrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:8px}
.pi{display:flex;flex-wrap:wrap;align-items:center;gap:4px 8px;border:1px solid var(--line);border-radius:10px;padding:8px 10px;min-width:0}
.pi>span{flex:0 0 auto}.pi>b{flex:1;min-width:0;overflow-wrap:anywhere;text-align:end}
.badge.info{background:color-mix(in srgb,var(--pri) 14%,transparent);color:var(--pri)}
.pinum{font-variant-numeric:tabular-nums;letter-spacing:.3px;white-space:nowrap;flex:1 0 auto!important}
"""
i = s.index('</style>'); s = s[:i] + CSS + s[i:]
open(P, 'w', encoding='utf8').write(s)
print('ok propinfo')

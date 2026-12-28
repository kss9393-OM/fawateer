#!/usr/bin/env python3
# 2.7: اللغة الإنجليزية: طبقة ترجمة لكل نصوص الواجهة (من i18n/en.json)، واتجاه من اليسار لليمين، والتبديل من الإعدادات أو شاشة الدخول
import sys
P = 'web/src.html'
s = open(P, encoding='utf8').read()

def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        sys.exit(f'expected {count} got {n}: {old[:110]!r}')
    s = s.replace(old, new)

MOD = r"""
/* ================= اللغة ================= */
/* الواجهة مكتوبة بالعربية، وفي الوضع الإنجليزي تُترجم النصوص الظاهرة عند إدراجها في الصفحة من قاموس i18n/en.json.
   بيانات المستخدم (الأسماء والملاحظات) تبقى كما كُتبت. تبديل اللغة يعيد تحميل التطبيق. */
const I18N=__I18N_EN__;
const LANG=(()=>{try{return localStorage.getItem('fw_lang')==='en'?'en':'ar'}catch(_){return 'ar'}})();
const IS_EN=LANG==='en';
Object.assign(I18N.s,{'ر.ع':'OMR','ر.س':'SAR','د.إ':'AED','د.ك':'KWD','د.ب':'BHD','ر.ق':'QAR','م²':'m²','م2':'m²','تحويلات كثيرة':'Too many redirects','انتهت مهلة الاتصال':'Connection timed out','ملف المثبّت غير صالح':'The installer file is invalid','البرنامج غير جاهز':"The app isn't ready",'انتهت المهلة':'Timed out','يدوياً':'manually','تعذّر تشغيل المثبّت تلقائياً، وفُتح مجلده: شغّل الملف':"Couldn't start the installer automatically, so its folder was opened: run the file",'حفظ الملف':'Save file','فواتيري':'Fawateeri','#وسم':'#tag','ينا':'Jan','فبر':'Feb','مار':'Mar','أبر':'Apr','ماي':'May','يون':'Jun','يول':'Jul','أغس':'Aug','سبت':'Sep','أكت':'Oct','نوف':'Nov','ديس':'Dec','من':'of'});
const AR_CH=/[\u0600-\u06FF]/;
const TRC=new Map();let TPL_RX=null;
const NUMTOK=/[-+]?\d[\d,.:\/%]*|[A-Za-z][\w.@\-]*/g;
function trPunct(t){return t.replace(/،/g,',').replace(/؛/g,';').replace(/؟/g,'?').replace(/«/g,'“').replace(/»/g,'”').replace(/ـ/g,'')}
function trTplRx(){if(TPL_RX)return TPL_RX;const esc_=x=>x.replace(/[.*+?^${}()|[\]\\]/g,'\\$&').replace(/\s+/g,'\\s*');
 TPL_RX=Object.entries(I18N.t).filter(([k])=>!/\}\s*\{/.test(k)&&(k.replace(/\{\d\}/g,'').match(/[\u0600-\u06FF]/g)||[]).length>=6).map(([k,v])=>{const parts=k.split(/(\{\d\})/);const ord=[];let rx='^';for(const p of parts){const m=p.match(/^\{(\d)\}$/);if(m){ord.push(+m[1]);rx+='(.+?)'}else rx+=esc_(p)}return{rx:new RegExp(rx+'$'),ord,v,len:k.length,lits:parts.filter(x=>!/^\{\d\}$/.test(x)).map(x=>x.trim()).filter(Boolean)}}).sort((a,b)=>b.len-a.len);return TPL_RX}
function trWords(run){const w=run.split(' ');const out=[];let i=0;while(i<w.length){let hit=0;for(let j=w.length;j>i;j--){const ph=w.slice(i,j).join(' ');const e=I18N.s[ph];if(e!=null){out.push(e);i=j;hit=1;break}}if(!hit){out.push(w[i]);i++}}return out.join(' ')}
const TR_PUN=/^([\s.:،,!؟?·\-–—()…]*)([\s\S]*?)([\s.:،,!؟?·\-–—()…]*)$/;
const AR_RUN=/[\u0600-\u06FF][\u0600-\u06FF\s«»،؛؟\u0640\u064B-\u065F]*[\u0600-\u06FF»؟]|[\u0600-\u06FF]/g;
function trPre(c){return c.replace(/ر\.ع\.?/g,'OMR').replace(/(\d{4})\s?ر([1-4])\b/g,'$1 Q$2').replace(/(\d{1,2}:\d{2}(?::\d{2})?)\s?ص/g,'$1 AM').replace(/(\d{1,2}:\d{2}(?::\d{2})?)\s?م(?![\u0600-\u06FF])/g,'$1 PM')}
function trCore(c){
 c=trPre(c);if(!AR_CH.test(c))return c;
 let r=I18N.s[c];if(r!=null)return r;
 {const m=c.match(TR_PUN);if(m&&(m[1]||m[3])&&m[2]){const e=I18N.s[m[2]];if(e!=null)return m[1]+e+m[3]}}
 /* كل مقطع عربي معروف بمفرده (مثل «مشروع › بند») */
 {const runs=c.match(AR_RUN)||[];if(runs.length>1&&runs.every(x=>{const k=x.trim();return I18N.s[k]!=null||(k.match(TR_PUN)&&I18N.s[k.match(TR_PUN)[2]]!=null)}))return c.replace(AR_RUN,run=>{const k=run.trim();const m=k.match(TR_PUN);return run.replace(k,I18N.s[k]!=null?I18N.s[k]:m[1]+I18N.s[m[2]]+m[3])})}
 /* نص مركّب بفواصل واضحة: يُترجم كل جزء على حدة */
 for(const sep of [' · ',' › ',' | ']){if(c.includes(sep))return c.split(sep).map(x=>trCore(x)).join(sep)}
 const vals=[];let n=0;const key=c.replace(NUMTOK,m=>{vals.push(m);return '{'+(n++)+'}'});
 if(n){const fill=v=>v.replace(/\{(\d)\}/g,(_,i)=>vals[+i]??'');r=I18N.t[key];if(r!=null)return fill(r);const m=key.match(TR_PUN);if(m&&m[2]&&I18N.t[m[2]]!=null)return m[1]+fill(I18N.t[m[2]])+m[3]}
 if(c.length<=160)for(const t of trTplRx()){if(!t.lits.every(l=>c.includes(l)))continue;const m=c.match(t.rx);if(m){return t.v.replace(/\{(\d)\}/g,(_,i)=>{const g=m[1+t.ord.indexOf(+i)];return g==null?'':trText(g)})}}
 if(/[،,] /.test(c)){const parts=c.split(/([،,] )/);if(parts.length>2)return parts.map((x,i)=>i%2?x:trCore(x)).join('')}
 return c.replace(AR_RUN,run=>{const k=run.trim();const e=I18N.s[k];return e!=null?run.replace(k,e):trWords(run)})}
const TRO=new Set();
function trText(t){if(!IS_EN||!t||!AR_CH.test(t)||TRO.has(t))return t;let c=TRC.get(t);if(c!==undefined)return c;
 const lead=t.match(/^\s*/)[0],trail=t.match(/\s*$/)[0],core=t.trim().replace(/\s+/g,' ');c=lead+trPunct(trCore(core))+trail;if(window.I18N_DEBUG&&AR_CH.test(c))(window.I18N_MISS=window.I18N_MISS||new Set()).add(core);if(TRC.size>20000){TRC.clear();TRO.clear()}TRC.set(t,c);TRO.add(c);return c}
const TR_ATTR=['placeholder','title','aria-label','alt'];
/* حارس: نص يُعاد تعيينه مرات متتالية (ترجمة لا تستقر) يُترك كما هو بدل حلقة لا تنتهي */
const TR_N=new WeakMap();let TR_TICK=0;setInterval(()=>{TR_TICK++},1000);
function trSet(n){const v=trText(n.nodeValue);if(v===n.nodeValue)return;const c=TR_N.get(n);if(c&&c.t===TR_TICK){if(++c.n>4){if(c.n===5)console.warn('i18n-unstable',JSON.stringify(n.nodeValue),JSON.stringify(v));return}}else TR_N.set(n,{t:TR_TICK,n:1});n.nodeValue=v}
function trNode(root){if(!IS_EN||!root)return;
 if(root.nodeType===3){if(AR_CH.test(root.nodeValue)){const p=root.parentNode;if(p&&p.closest&&p.closest('script,style,textarea,[data-noi18n]'))return;trSet(root)}return}
 if(root.nodeType!==1)return;if(root.matches&&root.matches('script,style,textarea,[data-noi18n]'))return;
 for(const a of TR_ATTR){const v=root.getAttribute&&root.getAttribute(a);if(v&&AR_CH.test(v)){const t=trText(v);if(t!==v)root.setAttribute(a,t)}}
 const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT|NodeFilter.SHOW_ELEMENT);let n;
 while((n=w.nextNode())){if(n.nodeType===3){if(AR_CH.test(n.nodeValue)){const p=n.parentNode;if(p&&p.closest('script,style,textarea,[data-noi18n]'))continue;trSet(n)}}
  else for(const a of TR_ATTR){const v=n.getAttribute(a);if(v&&AR_CH.test(v)){const t=trText(v);if(t!==v)n.setAttribute(a,t)}}}}
if(IS_EN){document.documentElement.lang='en';document.documentElement.dir='ltr';document.documentElement.classList.add('lang-en');
 const go_=()=>{const lb=document.getElementById('langBtn');if(lb)lb.textContent='العربية';trNode(document.body);new MutationObserver(ms=>{for(const m of ms){if(m.type==='characterData')trNode(m.target);else if(m.type==='attributes')trNode(m.target);else for(const a of m.addedNodes)trNode(a)}}).observe(document.body,{childList:true,subtree:true,characterData:true,attributes:true,attributeFilter:TR_ATTR})};
 document.body?go_():document.addEventListener('DOMContentLoaded',go_)}
async function setLang(l){try{localStorage.setItem('fw_lang',l)}catch(_){}if(typeof S!=='undefined'&&S.settings){S.settings.lang=l;try{await saveSettings()}catch(_){}}location.reload()}
"""
rep("\nconst COLLS=[", MOD + "\nconst COLLS=[")

# عنوان النافذة
rep("document.title=v.title+' · فواتيري';", "document.title=trText(v.title+' · فواتيري');")
# الإشعارات
rep("const LN=()=>PLAT==='mobile'?CAP('LocalNotifications'):null;",
    "const LN=()=>{const p=PLAT==='mobile'?CAP('LocalNotifications'):null;if(!p||!IS_EN)return p;return new Proxy(p,{get:(t,k)=>k==='schedule'?(o=>t.schedule({...o,notifications:(o.notifications||[]).map(n=>({...n,title:trText(n.title),body:trText(n.body)}))})):(typeof t[k]==='function'?t[k].bind(t):t[k])})};")
# البصمة
rep("await B.internalAuthenticate({reason:reason||'تحقق من هويتك لفتح فواتيري',androidTitle:'فتح فواتيري',androidSubtitle:'البصمة أو الوجه',cancelTitle:'إلغاء',",
    "await B.internalAuthenticate({reason:trText(reason||'تحقق من هويتك لفتح فواتيري'),androidTitle:trText('فتح فواتيري'),androidSubtitle:trText('البصمة أو الوجه'),cancelTitle:trText('إلغاء'),")
# Excel: العناوين وأسماء الأوراق والقيم المعروفة
rep("async function buildXlsx(sheets){const z=new JSZip(),n=sheets.length;",
    "async function buildXlsx(sheets){if(IS_EN)sheets=sheets.map(sh=>({...sh,name:trText(sh.name),rows:(sh.rows||[]).map((r,i)=>r.map(c=>typeof c!=='string'?c:i===0?trText(c):(I18N.s[c]!=null?I18N.s[c]:c)))}));const z=new JSZip(),n=sheets.length;")
# الإعدادات: اختيار اللغة
rep("""<div class="f"><span>لون التطبيق</span>""",
    """<div class="f"><span>اللغة / Language</span><div class="seg">${[['ar','العربية'],['en','English']].map(([k,t])=>`<button data-act="setLang" data-v="${k}" class="${LANG===k?'on':''}" data-noi18n>${t}</button>`).join('')}</div></div>
 <div class="f"><span>لون التطبيق</span>""")
rep(" setAccent:async el=>{", " setLang:el=>{if(el.dataset.v!==LANG)setLang(el.dataset.v)},toggleLang:()=>setLang(IS_EN?'ar':'en'),\n setAccent:async el=>{")
# زر اللغة في شاشة الدخول والترحيب
rep("""<div id="auth" class="authscr"></div><div id="welcome" class="welcomescr" role="dialog" aria-modal="true" aria-label="الترحيب"></div>""",
    """<div id="auth" class="authscr"></div><div id="welcome" class="welcomescr" role="dialog" aria-modal="true" aria-label="الترحيب"></div><button id="langBtn" class="langbtn" data-act="toggleLang" data-noi18n type="button" aria-label="Language">English</button>""")
_h='<html lang="ar" dir="rtl">';assert s.startswith('<!DOCTYPE html>\n'+_h) or s.index(_h)<200;_j=s.index(_h)+len(_h);s=s[:_j]+"<script>try{if(localStorage.getItem('fw_lang')==='en'){document.documentElement.lang='en';document.documentElement.dir='ltr'}}catch(_){}</script>"+s[_j:]

CSS = r"""
/* ===== اللغة ===== */
.langbtn{display:none;position:fixed;top:calc(10px + env(safe-area-inset-top));inset-inline-start:12px;z-index:3000;border:1px solid var(--line);background:var(--card);color:var(--ink);border-radius:99px;padding:6px 14px;font:inherit;font-size:13px;font-weight:600;cursor:pointer;box-shadow:0 1px 3px rgba(0,0,0,.08)}
#auth.open~.langbtn{display:block}#welcome.open~.langbtn{display:none!important}
html[lang=en] body{letter-spacing:0}
"""
i = s.index('</style>'); s = s[:i] + CSS + s[i:]
rep('const n=data.length,slot=pw/n,bw=Math.max(6,Math.min(30,slot*.58));', 'const n=data.length,slot=pw/n,bw=Math.max(6,Math.min(30,slot*.58));const CX=i=>IS_EN?padL+(i+.5)*slot:padL+pw-(i+.5)*slot;')
rep('data.forEach((d,i)=>{const cx=padL+pw-(i+.5)*slot,', 'data.forEach((d,i)=>{const cx=CX(i),')
rep('${esc(d.label.slice(0,narrow?3:6))}</text>', '${esc(IS_EN?trText(d.label).slice(0,3):d.label.slice(0,narrow?3:6))}</text>')
rep('const X=i=>w-pr-(n<2?0:i*(w-pr-pl)/(n-1));', 'const X=i=>IS_EN?pl+(n<2?0:i*(w-pr-pl)/(n-1)):w-pr-(n<2?0:i*(w-pr-pl)/(n-1));')
rep('<div class="f"><span>اللغة / Language</span>', '<div class="f"><span data-noi18n>${IS_EN?\'Language\':\'اللغة / Language\'}</span>')
s=s[:s.index('</style>')]+'\n/* الإنجليزية: الأسهم الاتجاهية تنقلب مع اتجاه الصفحة */\nhtml[dir=ltr] svg.i:has(use[href="#i-chevron-left"]),html[dir=ltr] svg.i:has(use[href="#i-chevron-right"]),html[dir=ltr] svg.i:has(use[href="#i-arrow-left"]),html[dir=ltr] svg.i:has(use[href="#i-arrow-right"]){transform:scaleX(-1)}\n'+s[s.index('</style>'):]
rep("الإصدار ${esc(f.version||'')} · بناء ${num(f.web)} ·", "الإصدار ${esc(f.version||'')} · ${IS_EN?'Build':'بناء'} ${num(f.web)} ·")
rep('${f.notes?`<div class="hint info" style="m', '${f.notes?`<div data-noi18n class="hint info" style="m')
rep('w.innerHTML=`<div class="in-skip"><button class="wl-link" id="inSkip">تخطي</button></div>', 'w.innerHTML=`<div class="in-skip"><button class="wl-link" data-act="toggleLang" data-noi18n type="button" style="margin-inline-end:auto">${IS_EN?\'العربية\':\'English\'}</button><button class="wl-link" id="inSkip">تخطي</button></div>')
open(P, 'w', encoding='utf8').write(s)
print('ok i18n')

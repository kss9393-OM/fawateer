#!/usr/bin/env python3
# 2.2.1: المشاهدة تعني مشاهدة فقط — إخفاء أزرار الإضافة والدفع، رفض صريح بدل نجاح وهمي، واسترجاع نسخة السحابة عند الرفض
import sys
P = 'web/src.html'
s = open(P, encoding='utf8').read()

def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        sys.exit(f'expected {count} got {n}: {old[:110]!r}')
    s = s.replace(old, new)

# 1) مطابقة قواعد السحابة
rep("function permOK(c,obj,prev){return lvl(c)>=2&&canRead(c,obj)&&(!prev||canRead(c,prev))&&(!obj.deletedAt||lvl(c)>=3||!prev||prev._owner===USER.id)}",
    """function permOK(c,obj,prev){if(!(lvl(c)>=2&&canRead(c,obj)&&(!prev||canRead(c,prev))&&(!obj.deletedAt||lvl(c)>=3||!prev||prev._owner===USER.id)))return false;
 if(c==='pettyCash'&&lvl(c)<3)return false;
 if(c==='invoices'){if((obj.recurringId||(prev&&prev.recurringId))&&lvl('recurring')<2)return false;if((obj.pettyCashId||(prev&&prev.pettyCashId))&&lvl('pettyCash')<2)return false}
 return true}""")
rep("c:{invoices:2,recurring:2,tuition:2,pettyCash:1,vendors:1,accounts:1}", "c:{invoices:2,recurring:2,tuition:2,pettyCash:2,vendors:1,accounts:1}")
rep("['pettyCash','العُهد ومصروف البيت']", "['pettyCash','مصروف البيت والعُهد']")

# 2) الرفض أثناء إجراء المستخدم يوقف العملية برسالة واضحة، ولا يُبلَّغ كخطأ برمجي
rep("if(!permOK(coll,obj,pv)){PERM_DENY=true;return pv||obj}}",
    "if(!permOK(coll,obj,pv)){PERM_DENY=true;if(Date.now()-(window._lastClick||0)<15000){const er=new Error(obj.deletedAt&&lvl(coll)>=2?'لا تملك صلاحية حذف هذا السجل. يحذفه من أضافه أو مدير الحساب':'لا تملك صلاحية هذا الإجراء. صلاحيتك في هذا القسم «'+(PERM_LV[lvl(coll)]||'مخفي')+'»');er.perm=true;throw er}return pv||obj}}")
rep("const f=ACT[el.dataset.act];if(f){e.preventDefault();", "const f=ACT[el.dataset.act];if(f){e.preventDefault();window._lastClick=Date.now();")
rep("reportErr(err,'act:'+el.dataset.act);", "(err&&err.perm)||reportErr(err,'act:'+el.dataset.act);", 2)

# 3) تحقق أسرع من الصلاحيات، واسترجاع نسخة السحابة إذا رُفض شيء
rep("if(Date.now()-(window._meAt||0)>5*60000){", "if(Date.now()-(window._meAt||0)>(PERMS()?50000:5*60000)){")
rep("let pushed=0;for(let i=0;i<rows.length;i+=300){setSyncUI(`رفع التغييرات ${Math.min(i+300,rows.length)}/${rows.length}`);pushed+=(await rpc('fw_push',{p_token:tok,p_rows:rows.slice(i,i+300)},{timeout:90000})).applied||0}\n  S.settings.cloudPushedAt=mark;await saveSettings();",
    "let pushed=0,denied=0;for(let i=0;i<rows.length;i+=300){setSyncUI(`رفع التغييرات ${Math.min(i+300,rows.length)}/${rows.length}`);const pr=await rpc('fw_push',{p_token:tok,p_rows:rows.slice(i,i+300)},{timeout:90000});pushed+=pr.applied||0;denied+=pr.denied||0}\n  S.settings.cloudPushedAt=mark;await saveSettings();\n  if(denied&&PERMS()){await wipeLocal();S.settings.cloudPushedAt=mark;await saveSettings();await addLog('sync','السحابة',`رُفض ${denied} تعديل خارج الصلاحيات، وأُعيدت البيانات كما في السحابة`);toast('لم تُحفظ بعض التعديلات لأنها خارج صلاحياتك، وأُعيدت البيانات كما في السحابة')}")

# 4) إخفاء أزرار الكتابة في الأقسام المقروءة فقط
MOD = r"""
/* أزرار تكتب في قسم: تُزال إذا كانت صلاحية العضو عليه «مشاهدة» أو «مخفي» */
const WACT={billPay:['recurring','invoices'],billUnpay:['recurring','invoices'],newRec:['recurring'],editRec:['recurring'],delRec:['recurring'],toggleRec:['recurring'],
 stPay:['tuition'],stNew:['tuition'],stEdit:['tuition'],stRenew:['tuition'],stDel:['tuition'],stPayDel:['tuition'],
 hhAdd:['pettyCash','invoices'],hhNew:['pettyCash+'],hhEdit:['pettyCash+'],topup:['pettyCash+'],newPC:['pettyCash+'],editPC:['pettyCash+'],delPC:['pettyCash+'],
 delInv:['invoices'],markPaid:['invoices'],markReviewed:['invoices'],recFromInv:['recurring'],voice:['invoices'],voiceTop:['invoices'],
 newProject:['projects'],editProject:['projects'],repay:['receivables'],editRep:['receivables'],delRep:['receivables'],delDebt:['receivables'],writeOff:['receivables'],
 rentPay:['rentals'],chqNew:['cheques'],txNew:['accounts'],accNew:['accounts'],mpNew:['wealth'],mpEdit:['wealth'],propNew:['wealth'],unitRent:['rentals']};
const W_ROUTE={invform:['invoices'],debtform:['receivables']};
function canW(list){return list.every(c=>c.endsWith('+')?lvl(c.slice(0,-1))>=3:lvl(c)>=2)}
function roHide(root){if(!PERMS()||!root)return;for(const el of root.querySelectorAll('[data-act]')){const a=el.dataset.act;let need=WACT[a];
  if(!need&&a==='open'){const m=(el.dataset.h||'').match(/^#\/([a-z]+)/);need=m&&W_ROUTE[m[1]]}
  if(need&&!canW(need)){if(el.id){el.hidden=true;el.style.display='none'}else el.remove()}}
 const fab=$('#fab');if(fab&&!canW(['invoices']))fab.hidden=true}
new MutationObserver(()=>{if(PERMS())roHide(document.body)}).observe(document.body,{childList:true,subtree:true});
"""
rep("\n/* القوالب */\nconst PERM_SECS=", MOD + "\n/* القوالب */\nconst PERM_SECS=")
rep("""<div class="small muted" style="margin:6px 0 10px">«مشاهدة وإضافة» تسمح بالإضافة وتسجيل الدفعات وتعديل ما يراه، والحذف لما أضافه بنفسه فقط.</div>""",
    """<div class="small muted" style="margin:6px 0 10px">«مشاهدة» للاطلاع فقط دون أي إضافة أو دفع. «مشاهدة وإضافة» تسمح بالإضافة وتسجيل الدفعات وتعديل ما يراه، والحذف لما أضافه بنفسه فقط. دفع الفواتير الشهرية يتطلب «مشاهدة وإضافة» على الفواتير الشهرية والفواتير معاً، ومصروفات البيت كذلك.</div>""")

open(P, 'w', encoding='utf8').write(s)
print('ok ro')

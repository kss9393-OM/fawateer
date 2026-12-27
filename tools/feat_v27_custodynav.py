#!/usr/bin/env python3
# 2.6.1: صاحب «إدارة عُهدة فقط» لا يرى في القائمة سوى لوحته والمزامنة والتحديثات والإعدادات
import sys
P = 'web/src.html'
s = open(P, encoding='utf8').read()

def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        sys.exit(f'expected {count} got {n}: {old[:110]!r}')
    s = s.replace(old, new)

# من صلاحيته على العُهد وحدها
rep("const tileOK=t=>", """const custodyOnly=()=>{const p=PERMS();if(!p)return false;const on=Object.entries(p.c||{}).filter(([,v])=>num(v)>0).map(([k])=>k);return on.length>0&&on.every(k=>k==='pettyCash')};
const CUSTODY_ROUTES=['','home','household','devices','diag','settings','updates','more'];
const tileOK=t=>""")
rep("function routeOK(r){if(!PERMS())return true;", "function routeOK(r){if(!PERMS())return true;if(custodyOnly())return CUSTODY_ROUTES.includes(r||'');")
rep("function navList(){return NAV.map(", "function navList(){if(custodyOnly())return[['home','home,household','wallet-cards','لوحة العُهدة'],'النظام',['devices','devices,diag','cloud','المزامنة والأجهزة'],['updates','updates','refresh-cw','التحديثات'],['settings','settings,more','settings','الإعدادات']];return NAV.map(")
# صفحة التحديثات
rep("case 'household':v=vHousehold(q);break;", "case 'household':v=vHousehold(q);break;case 'updates':v={title:'التحديثات',back:true,html:updatesCard()};break;")
# الهاتف: الرئيسية والمزيد فقط
rep("document.body.classList.toggle('lim-noinc',", "document.body.classList.toggle('lim-custody',custodyOnly());document.body.classList.toggle('lim-noinc',")
rep("function vMore(){", """function vMore(){if(custodyOnly())return{title:'المزيد',tab:'more',html:`<div class="card">${[['#/devices','cloud','المزامنة والأجهزة','حالة المزامنة وإضافة جهاز'],['#/updates','refresh-cw','التحديثات','البحث عن إصدار جديد'],['#/settings','settings','الإعدادات','المظهر واللون والبصمة وكلمة المرور']].map(([h,ic,t,d])=>`<div class="li" data-act="open" data-h="${h}"><div class="thumb">${I(ic)}</div><div class="grow"><div class="t">${t}</div><div class="small muted">${d}</div></div></div>`).join('')}</div>
 <div class="btns"><button class="btn danger" data-act="logout">${I('log-out')} تسجيل الخروج</button></div>`};""")
# صفوف المصروفات: لا تفتح صفحة الفاتورة لمن لا يرى الفواتير (يعدّلها من زر التعديل)
rep("""<div class="li" data-act="open" data-h="#/inv/${i.id}"><div class="thumb" ${(i.attachments||[])[0]?""",
    """<div class="li" ${routeOK('inv')?`data-act="open" data-h="#/inv/${i.id}"`:'style="cursor:default"'}><div class="thumb" ${(i.attachments||[])[0]?""")

CSS = "\n.lim-custody a[data-tab=exp],.lim-custody a[data-tab=inc],.lim-custody a[data-tab=money]{display:none!important}\n"
i = s.index('</style>'); s = s[:i] + CSS + s[i:]
open(P, 'w', encoding='utf8').write(s)
print('ok custody nav')

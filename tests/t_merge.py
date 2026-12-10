import os
HERE=os.path.dirname(os.path.abspath(__file__))
import asyncio
from playwright.async_api import async_playwright
from mockcloud import M,route
URL='file://'+os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','web','dist','index.html'))
async def dev(b,errs,tag):
  ctx=await b.new_context(viewport={'width':1280,'height':800});pg=await ctx.new_page();await pg.route('https://tcwurdqdgqjohelgpvtp.supabase.co/**',route)
  pg.on('pageerror',lambda e:errs.append(tag+': '+str(e)));await pg.goto(URL);await pg.wait_for_timeout(500);await pg.evaluate("$('#inSkip')&&$('#inSkip').click()");await pg.wait_for_timeout(400);return pg
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();errs=[]
    A=await dev(b,errs,'A')
    await A.click('[data-act=authMode][data-m=signup]');await A.fill('#au_name','خالد');await A.fill('#au_ws','ع');await A.fill('#au_user','merge1');await A.fill('#au_pw','secret1');await A.fill('#au_pw2','secret1');await A.click('[data-act=authCreate]');await A.wait_for_timeout(1200);await A.evaluate('closeModal()')
    await A.evaluate("(async()=>{await save('rentals',{id:'rent_m',propertyName:'ب',unitName:'1',tenantName:'أحمد',rentAmount:300,frequency:'monthly',startDate:today(),payments:[],attachments:[]});await save('receivables',{id:'rec_m',debtorName:'سالم',principalAmount:1000,repayments:[],installments:[],attachments:[],status:'active'})})()")
    await A.evaluate("syncNow({silent:true})");await A.wait_for_timeout(1500)
    B=await dev(b,errs,'B');await B.fill('#au_user','merge1');await B.fill('#au_pw','secret1');await B.click('[data-act=authLogin]');await B.wait_for_timeout(2500);await B.evaluate('closeModal()')
    print('B has rental',await B.evaluate("!!byId('rentals','rent_m')"))
    # إيقاف المزامنة التلقائية: لا رمز مؤقتاً
    for d in (A,B): await d.evaluate("window._tok=S.settings.cloud.token;S.settings.cloud.token=null")
    await A.evaluate("(async()=>{const r=clone(byId('rentals','rent_m'));r.payments.push({id:'P1',date:today(),amount:100});await save('rentals',r);const d=clone(byId('receivables','rec_m'));d.repayments.push({id:'R1',date:today(),amount:50});await save('receivables',d)})()")
    await A.wait_for_timeout(50)
    await B.evaluate("(async()=>{const r=clone(byId('rentals','rent_m'));r.payments.push({id:'P2',date:today(),amount:200});await save('rentals',r);const d=clone(byId('receivables','rec_m'));d.repayments.push({id:'R2',date:today(),amount:70});await save('receivables',d)})()")
    for d in (A,B): await d.evaluate("S.settings.cloud.token=window._tok")
    # B (الأحدث) يزامن أولاً، ثم A، ثم B مرة أخرى
    await B.evaluate("syncNow({silent:true})");await B.wait_for_timeout(1500)
    await A.evaluate("syncNow({silent:true})");await A.wait_for_timeout(4000)
    await B.evaluate("syncNow({silent:true})");await B.wait_for_timeout(2000)
    q="[byId('rentals','rent_m').payments.map(p=>p.id).sort().join(','),byId('receivables','rec_m').repayments.map(p=>p.id).sort().join(',')]"
    print('A',await A.evaluate(q),'B',await B.evaluate(q))
    srv=[v for k,v in M.recs.items() if k[2]=='rent_m'][0]; print('server',sorted(x['id'] for x in srv['data']['payments']))
    # حذف P1 في A ثم مزامنة الاثنين
    await A.evaluate("(async()=>{const r=clone(byId('rentals','rent_m'));r.payments=r.payments.filter(p=>p.id!=='P1');await save('rentals',r)})()")
    await A.evaluate("syncNow({silent:true})");await A.wait_for_timeout(2000);await B.evaluate("syncNow({silent:true})");await B.wait_for_timeout(2000)
    print('after delete A',await A.evaluate(q),'B',await B.evaluate(q),'del',await B.evaluate("byId('rentals','rent_m')._del"))
    # العكس: A الأقدم يعدّل بعد أن عدّل B (A أحدث)
    for d in (A,B): await d.evaluate("window._tok=S.settings.cloud.token;S.settings.cloud.token=null")
    await B.evaluate("(async()=>{const r=clone(byId('rentals','rent_m'));r.payments.push({id:'P3',date:today(),amount:10});await save('rentals',r)})()");await B.wait_for_timeout(50)
    await A.evaluate("(async()=>{const r=clone(byId('rentals','rent_m'));r.payments.push({id:'P4',date:today(),amount:20});r.notes='x';await save('rentals',r)})()")
    for d in (A,B): await d.evaluate("S.settings.cloud.token=window._tok")
    await B.evaluate("syncNow({silent:true})");await B.wait_for_timeout(1500);await A.evaluate("syncNow({silent:true})");await A.wait_for_timeout(3500);await B.evaluate("syncNow({silent:true})");await B.wait_for_timeout(2500)
    await B.wait_for_timeout(3500);await B.evaluate("syncNow({silent:true})");await B.wait_for_timeout(1500);await A.evaluate("syncNow({silent:true})");await A.wait_for_timeout(2500)
    print('reverse A',await A.evaluate(q),'B',await B.evaluate(q))
    print('ERR',errs);await b.close()
asyncio.run(main())

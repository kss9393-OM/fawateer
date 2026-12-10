import os
HERE=os.path.dirname(os.path.abspath(__file__))
import asyncio,json
from playwright.async_api import async_playwright
from mockcloud import M,route
URL='file://'+os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','web','dist','index.html'))
async def setup(p,mobile,tag,dark=False):
  b=await p.chromium.launch(); errs=[]
  ctx=await b.new_context(viewport={'width':390,'height':844} if mobile else {'width':1366,'height':800},device_scale_factor=2 if mobile else 1,color_scheme='dark' if dark else 'light')
  pg=await ctx.new_page(); await pg.route('https://tcwurdqdgqjohelgpvtp.supabase.co/**',route)
  if mobile: await pg.add_init_script("window.Capacitor={isNativePlatform:()=>true,Plugins:{}}")
  else: await pg.add_init_script("window.BK=[];window.fawateerDesktop={netInfo:async()=>({hostname:'PC',ips:[],version:'1.5.0'}),onApi:()=>{},appReady:()=>{},updCheck:async()=>({web:0,desktop:{version:'1.5.0'}}),bkSave:async o=>{BK.push({name:o.name,len:o.b64.length,keep:o.keep});return{dir:'C:/Docs/Fawateer Backups',path:'x'}},bkOpen:async()=>''}")
  pg.on('pageerror',lambda e:errs.append(str(e)))
  await pg.goto(URL); await pg.wait_for_timeout(500); await pg.evaluate("$('#inSkip')&&$('#inSkip').click()"); await pg.wait_for_timeout(600)
  await pg.click('[data-act=authMode][data-m=signup]'); await pg.fill('#au_name','خالد'); await pg.fill('#au_ws','مشاريع'); await pg.fill('#au_user','kv15'+tag); await pg.fill('#au_pw','secret1'); await pg.fill('#au_pw2','secret1')
  await pg.click('[data-act=authCreate]'); await pg.wait_for_function("(typeof USER!=='undefined'&&USER)&&!$('#auth').classList.contains('open')",timeout=20000); await pg.wait_for_timeout(300); await pg.evaluate("closeModal()")
  await pg.wait_for_selector('[data-act=demo]',timeout=20000); await pg.click('[data-act=demo]'); await pg.wait_for_function("live('invoices').length>0",timeout=20000); await pg.wait_for_timeout(800); await pg.evaluate("closeModal()")
  return b,pg,errs
async def go(pg,h,shot=None,full=False):
  await pg.evaluate(f"location.hash={json.dumps(h)}"); await pg.wait_for_timeout(500)
  if shot: await pg.screenshot(path=shot,full_page=full)
async def main():
  async with async_playwright() as p:
    b,pg,errs=await setup(p,False,'d')
    # فاتورة ببنود
    for k,(nm,q,u,pr,vend) in enumerate([('أسمنت',50,'كيس',1.8,'مؤسسة الأفق لمواد البناء'),('أسمنت',40,'كيس',1.95,'مورد ب')]):
      await go(pg,'#/invform/new')
      await pg.fill('[data-f=vendorName]',vend); await pg.dispatch_event('[data-f=vendorName]','change')
      await pg.click('[data-act=addItem]'); await pg.fill('[data-it="0"][data-k=name]',nm); await pg.fill('[data-it="0"][data-k=qty]',str(q)); await pg.fill('[data-it="0"][data-k=unit]',u); await pg.fill('[data-it="0"][data-k=price]',str(pr))
      await pg.click('[data-act=addItem]'); await pg.fill('[data-it="1"][data-k=name]','حديد'); await pg.fill('[data-it="1"][data-k=qty]','2'); await pg.fill('[data-it="1"][data-k=price]','250')
      if k==1: await pg.screenshot(path='v15_form_items.png',full_page=True); print('hint:',await pg.inner_text('#it_h_0'))
      await pg.click('#itSum [data-act=itemsToTotal]'); print('total',await pg.input_value('[data-f=totalAmount]'))
      await pg.click('[data-act=saveInv]'); await pg.wait_for_timeout(400)
      if await pg.evaluate("$('#modal').classList.contains('open')"): await pg.click('#modal .btn.pri'); await pg.wait_for_timeout(400)
    print('inv hash',await pg.evaluate('location.hash'))
    await pg.screenshot(path='v15_inv_items.png',full_page=True)
    await go(pg,'#/prices','v15_prices.png'); await go(pg,'#/prices?m='+'أسمنت','v15_price_detail.png')
    await go(pg,'#/prices'); await pg.fill('#mtq','حد'); print('visible rows',await pg.evaluate("$$('#ptTbl tr[data-n]').filter(r=>!r.hidden).length"))
    # متكرر
    await go(pg,'#/recurring','v15_rec_empty.png')
    await pg.click('[data-act=newRec]'); await pg.fill('#rc_name','إيجار المكتب'); await pg.fill('#rc_amt','350')
    two=await pg.evaluate("addMonths(today(),-2)"); await pg.fill('#rc_next',two)
    pid=await pg.evaluate("live('projects')[0].id"); await pg.select_option('#rc_p',pid); await pg.wait_for_timeout(100)
    print('items enabled',await pg.evaluate("!$('#rc_i').disabled"))
    await pg.click('[data-act=saveRec]'); await pg.wait_for_timeout(800)
    print('generated',await pg.evaluate("live('invoices').filter(i=>i.recurringId).map(i=>i.date+':'+i.status)"),'next',await pg.evaluate("live('recurring')[0].nextDate"))
    print('rerun',await pg.evaluate("runRecurring()"))
    await pg.screenshot(path='v15_rec.png')
    await go(pg,'#/','v15_home.png')
    iid=await pg.evaluate("live('invoices').find(i=>i.recurringId).id"); await go(pg,'#/inv/'+iid); await pg.click('[data-act=markPaid]'); await pg.wait_for_timeout(300)
    print('paid',await pg.evaluate(f"byId('invoices','{iid}').status"))
    # جهات وديون
    await pg.evaluate("(async()=>{const v={...live('vendors')[0],phone:'99112233'};await save('vendors',v)})()"); await go(pg,'#/vendors','v15_vendors.png')
    print('vendor links',await pg.evaluate("$$('#view a.btn').map(a=>a.getAttribute('href').slice(0,40))[0:2]".replace('[0:2]','.slice(0,2)')))
    rid=await pg.evaluate("live('receivables').find(r=>r.debtorPhone).id"); await go(pg,f'#/debt/{rid}','v15_debt.png')
    print('debt wa',await pg.evaluate("decodeURIComponent($$('#view a.btn').find(a=>a.href.includes('wa.me')).href).slice(0,140)"))
    # نسخ تلقائي
    await pg.wait_for_timeout(5000); print('auto backups',await pg.evaluate("BK"),await pg.evaluate("S.settings.autoBackupInfo"))
    await go(pg,'#/settings','v15_settings.png',True)
    await pg.select_option('#st_ab','daily'); await pg.wait_for_timeout(200); print('ab',await pg.evaluate("S.settings.autoBackup"))
    await pg.click('[data-act=bkNow]'); await pg.wait_for_timeout(1500); print('BK n',await pg.evaluate("BK.length"))
    # الوضع الداكن
    await pg.click('[data-act=setTheme][data-v=dark]'); await pg.wait_for_timeout(300)
    for h,n in [('#/','home'),('#/archive','archive'),('#/inv/'+iid,'inv'),('#/settings','settings'),('#/debts','debts')]:
      await go(pg,h,f'v15_dark_d_{n}.png')
    await pg.click('[data-act=setFont][data-v="1.1"]') if False else None
    # المزامنة: هل رُفع المتكرر؟
    await pg.evaluate("syncNow()"); await pg.wait_for_timeout(1500)
    print('cloud recurring rows',sum(1 for k in M.recs if k[1]=='recurring'))
    print('ERR d',errs); await b.close()
    b,pg,errs=await setup(p,True,'m',dark=True)
    await pg.wait_for_timeout(500)
    for h,n in [('#/','home'),('#/more','more'),('#/recurring','rec')]:
      await go(pg,h,f'v15_dark_m_{n}.png')
    await pg.evaluate("S.settings.theme='light';applyTheme()")
    await go(pg,'#/invform/new'); print('MODAL',await pg.evaluate("$('#modal').classList.contains('open')?$('#modalBody').innerText.slice(0,300):''")); await pg.evaluate('closeModal()'); await pg.click('[data-act=addItem]'); await pg.click('[data-act=addItem]'); await pg.fill('[data-it="0"][data-k=name]','بلاط'); await pg.screenshot(path='v15_m_items.png',full_page=True)
    print('ERR m',errs); await b.close()
asyncio.run(main())

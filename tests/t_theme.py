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
    b,pg,errs=await setup(p,False,'a')
    E=lambda js: pg.evaluate(js)
    await E("(async()=>{await save('wealth',{id:'wl_k',kind:'asset',type:'property',name:'بناية كرشا',value:180000,units:[{id:'u1',name:'محل 1',utype:'shop',rent:250}]});await save('pettyCash',{id:'pc_h',name:'مصروف البيت',household:true,monthlyBudget:300,topups:[{id:'t1',date:today(),amount:300}]});for(const [v,c,a] of [['لولو','مقاضي وبقالة',62],['سوق الخضار','خضار وفواكه',14.5],['ملحمة','لحوم وأسماك',23]])await save('invoices',{id:uid('inv'),vendorName:v,category:c,date:today(),totalAmount:a,currency:S.settings.currency,exchangeRate:1,status:'paid',pettyCashId:'pc_h',allocations:[],attachments:[],tags:[]})})()")
    await go(pg,'#/settings'); await pg.evaluate('closeModal()')
    print('accents', await E("$$('[data-act=setAccent]').map(b=>b.innerText.trim()).join(',')"), 'default', await E("document.documentElement.dataset.accent"))
    await pg.click('[data-act=setAccent][data-v=pink]'); await pg.wait_for_timeout(300)
    print('pink', await E("[document.documentElement.dataset.accent,cssv('--pri'),S.settings.accent,getComputedStyle($('.btn.pri')).backgroundColor]"))
    el=await pg.query_selector('.accs'); card=await el.evaluate_handle("e=>e.closest('.card')"); await card.as_element().screenshot(path='th_settings.png')
    await go(pg,'#/','th_home_pink.png')
    print('sidebar', await E("getComputedStyle($('.sidenav')||$('#sidenav')).backgroundImage.slice(0,60)"))
    await go(pg,'#/household','th_hh_pink.png')
    await E("S.settings.theme='dark';applyTheme();rerender()"); await pg.wait_for_timeout(400)
    print('pink dark', await E("cssv('--pri')"))
    await go(pg,'#/household','th_hh_pink_dark.png')
    # الرجوع للكلاسيكي
    await E("S.settings.theme='light';applyTheme()"); await go(pg,'#/settings'); await pg.click('[data-act=setAccent][data-v=classic]'); await pg.wait_for_timeout(300)
    print('classic', await E("[document.documentElement.dataset.accent,cssv('--pri')]"))
    # كل الألوان بعد إعادة التحميل تبقى محفوظة
    await pg.click('[data-act=setAccent][data-v=navy]'); await pg.wait_for_timeout(300); await pg.reload(); await pg.wait_for_timeout(1500)
    print('persist', await E("document.documentElement.dataset.accent"))
    await pg.set_viewport_size({'width':400,'height':860}); await E("S.settings.accent='pink';applyTheme()"); await go(pg,'#/household','th_hh_pink_m.png')
    print('ERR',errs); await b.close()
asyncio.run(main())

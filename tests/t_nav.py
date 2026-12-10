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
    b,pg,errs=await setup(p,False,'n')
    E=lambda js: pg.evaluate(js)
    print('groups',await E("$$('#sidenav .sn-g').map(x=>x.innerText).join('|')"),'links',await E("$$('#sidenav .sn a').length"))
    await pg.screenshot(path='n_desk_home.png')
    await pg.click('#sidenav a[data-r^=accounts]'); await pg.wait_for_timeout(300); print('side->',await E('location.hash'),await E("$('#sidenav a.on')?.innerText"))
    # سجل التعديلات
    iid=await E("live('invoices').find(i=>!i.recurringId).id"); await go(pg,'#/invform/'+iid); await pg.fill('[data-f=totalAmount]','999'); await pg.click('[data-act=saveInv]'); await pg.wait_for_timeout(500)
    if await E("$('#ask').classList.contains('open')"): await pg.click('#askOk'); await pg.wait_for_timeout(500)
    print('log',await E(f"byId('invoices','{iid}')._log.map(e=>e.by+':'+e.ch.map(c=>c.join('>')).join(','))"))
    await go(pg,'#/inv/'+iid); await pg.click('details.audit summary'); await pg.wait_for_timeout(200); await pg.locator('details.audit').scroll_into_view_if_needed(); await pg.screenshot(path='n_audit.png')
    print('audit text',await E("$('details.audit').innerText.replace(/\\s+/g,' ').slice(0,160)"))
    # الدمج لا يُسجَّل كتعديل
    await E(f"(async()=>{{const r=clone(byId('invoices','{iid}'));r.updatedAt='2099-01-01T00:00:00.000Z';r.notes='remote';await mergeData(normalizeData({{invoices:[r]}}))}})()")
    print('log after merge',len(await E(f"byId('invoices','{iid}')._log")))
    print('ERR',errs); await b.close()
    b,pg,errs=await setup(p,True,'nm'); E=lambda js: pg.evaluate(js); await pg.evaluate('closeModal()')
    print('tabs',await E("$$('.tabs a').map(a=>a.dataset.tab).join(',')"))
    for h,exp in [('#/hub/exp','exp'),('#/hub/inc','inc'),('#/hub/money','money'),('#/rents','inc'),('#/project/'+await E("live('projects')[0].id"),'exp'),('#/accounts','money'),('#/analytics','more'),('#/settings','more'),('#/','home')]:
      await go(pg,h); print(h,'->',await E("$('.tabs a.on')?.dataset.tab"),'OK' if await E("$('.tabs a.on')?.dataset.tab")==exp else 'BAD')
      if h.startswith('#/hub/'): await pg.screenshot(path='n_'+h.split('/')[-1]+'.png',full_page=True)
    await go(pg,'#/more','n_more.png',True); print('more items',await E("$$('#view .li[data-h]').map(x=>x.dataset.h).join(' ')"))
    print('ERR m',errs); await b.close()
asyncio.run(main())

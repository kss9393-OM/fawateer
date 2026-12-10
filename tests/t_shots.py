import os
HERE=os.path.dirname(os.path.abspath(__file__))
import asyncio,sys
from playwright.async_api import async_playwright
from mockcloud import M,route
URL='file://'+os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','web','dist','index.html'))
async def run(p,mobile,tag):
  b=await p.chromium.launch(); errs=[]
  ctx=await b.new_context(viewport={'width':390,'height':844} if mobile else {'width':1366,'height':800},device_scale_factor=2 if mobile else 1)
  pg=await ctx.new_page(); await pg.route('https://tcwurdqdgqjohelgpvtp.supabase.co/**',route)
  if mobile: await pg.add_init_script("window.Capacitor={isNativePlatform:()=>true,Plugins:{}}")
  else: await pg.add_init_script("window.fawateerDesktop={netInfo:async()=>({hostname:'PC',ips:[],version:'1.4.0'}),onApi:()=>{},appReady:()=>{},updCheck:async()=>({web:0,desktop:{version:'1.4.0'}})}")
  pg.on('pageerror',lambda e:errs.append(str(e)))
  await pg.goto(URL); await pg.wait_for_timeout(500); await pg.evaluate("$('#inSkip')&&$('#inSkip').click()"); await pg.wait_for_timeout(600); await pg.screenshot(path=f's_{tag}_login.png')
  await pg.click('[data-act=authMode][data-m=signup]'); await pg.fill('#au_name','خالد السالمي'); await pg.fill('#au_ws','مشاريع العائلة'); await pg.fill('#au_user','kuser'+tag); await pg.fill('#au_pw','secret1'); await pg.fill('#au_pw2','secret1')
  await pg.click('[data-act=authCreate]'); await pg.wait_for_function("(typeof USER!=='undefined'&&USER)&&!$('#auth').classList.contains('open')",timeout=20000); await pg.wait_for_timeout(300); await pg.evaluate("closeModal()")
  await pg.screenshot(path=f's_{tag}_empty.png')
  await pg.wait_for_selector('[data-act=demo]',timeout=20000); await pg.click('[data-act=demo]'); await pg.wait_for_function("live('invoices').length>0",timeout=20000); await pg.wait_for_timeout(800); await pg.evaluate("closeModal()")
  for h,n in [('#/','home'),('#/projects','projects'),(None,'project'),('#/archive','archive'),('#/invform/new','form'),('#/debts','debts'),('#/more','more'),('#/settings','settings')]:
    if h is None:
      pid=await pg.evaluate("live('projects')[0].id"); h='#/project/'+pid
    await pg.evaluate(f"location.hash='{h}'"); await pg.wait_for_timeout(500); await pg.evaluate('closeModal()')
    await pg.screenshot(path=f's_{tag}_{n}.png',full_page=(n in('home',) and mobile))
    if '${I(' in await pg.evaluate('document.body.innerText+[...document.querySelectorAll("[title]")].map(e=>e.title).join()'): print('LITERAL ICON CODE on',n)
  print(tag,'ERR',errs); await b.close()
async def main():
  async with async_playwright() as p:
    await run(p,True,'m'); await run(p,False,'d')
asyncio.run(main())

import os
HERE=os.path.dirname(os.path.abspath(__file__))
import asyncio
from playwright.async_api import async_playwright
from mockcloud import M,route
URL='file://'+os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','web','dist','index.html'))
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); errs=[]
    ctx=await b.new_context(viewport={'width':1280,'height':800},device_scale_factor=1.5); pg=await ctx.new_page()
    await pg.route('https://tcwurdqdgqjohelgpvtp.supabase.co/**',route); await pg.add_init_script("window.fawateerDesktop={netInfo:async()=>({hostname:'MY-PC',ips:[],version:'1.4.0'}),onApi:()=>{},appReady:()=>{},updCheck:async()=>({web:0,desktop:{version:'1.4.0'}})}")
    pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.goto(URL); await pg.wait_for_timeout(600)
    await pg.click('[data-act=authMode][data-m=signup]'); await pg.fill('#au_name','خالد السالمي'); await pg.fill('#au_user','khaled2'); await pg.fill('#au_pw','secret1'); await pg.fill('#au_pw2','secret1')
    await pg.click('[data-act=authCreate]'); await pg.wait_for_timeout(1200); await pg.click('[data-act=demo]'); await pg.wait_for_timeout(3000)
    print('desk:', await pg.evaluate("document.body.className"), '| tabs hidden:', not await pg.is_visible('.tabs'), '| fab hidden:', not await pg.is_visible('#fab'))
    await pg.screenshot(path='d1_home.png')
    await pg.keyboard.press('Alt+3'); await pg.wait_for_timeout(500); print('Alt+3 ->', await pg.evaluate('location.hash'), '| table rows:', await pg.locator('table.dt tbody tr').count())
    await pg.click('table.dt th[data-k=amt]'); await pg.wait_for_timeout(200)
    amts=await pg.evaluate("[...document.querySelectorAll('table.dt tbody tr td.num b')].slice(0,3).map(e=>e.innerText)"); print('sorted by amount desc:', amts)
    await pg.screenshot(path='d2_archive.png')
    await pg.click('table.dt tbody tr >> nth=1', button='right'); await pg.wait_for_timeout(200); print('context menu:', (await pg.inner_text('#ctxMenu')).replace('\n',' | '))
    await pg.screenshot(path='d3_ctx.png'); await pg.keyboard.press('Escape')
    await pg.keyboard.press('Control+n'); await pg.wait_for_timeout(300); print('Ctrl+N ->', await pg.evaluate('location.hash'))
    await pg.fill('[data-f=totalAmount]','12.5'); await pg.keyboard.press('Control+s'); await pg.wait_for_timeout(1200); print('Ctrl+S saved ->', (await pg.evaluate('location.hash'))[:8])
    await pg.keyboard.press('Control+f'); await pg.wait_for_timeout(300); print('Ctrl+F focus:', await pg.evaluate("document.activeElement.dataset.af"))
    await pg.keyboard.press('F1'); await pg.wait_for_timeout(200); print('F1 modal:', (await pg.inner_text('#modalBody'))[:30]); await pg.keyboard.press('Escape')
    await pg.keyboard.press('Control+b'); await pg.wait_for_timeout(200); print('collapsed:', await pg.evaluate("document.body.classList.contains('navc')")); await pg.screenshot(path='d4_collapsed.png'); await pg.keyboard.press('Control+b')
    await pg.set_viewport_size({'width':900,'height':800}); await pg.wait_for_timeout(300); print('900px desk(app PLAT desktop keeps):', await pg.evaluate("document.body.className"))
    await pg.keyboard.press('Alt+1'); await pg.wait_for_timeout(400); await pg.screenshot(path='d5_narrow.png')
    print('ERR',errs)
asyncio.run(main())

import os
HERE=os.path.dirname(os.path.abspath(__file__))
import asyncio
from playwright.async_api import async_playwright
from mockcloud import M,route
URL='file://'+os.path.abspath(os.path.join(HERE,'..','web','dist','index.html'))
PLUG="""window.FS={};window.Capacitor={isNativePlatform:()=>true,Plugins:{App:{getInfo:async()=>({version:'1.7.0',build:'170'}),addListener:()=>{}},
 Filesystem:{writeFile:async o=>{FS[o.path]=o.data;return{}},readFile:async o=>({data:FS[o.path]})},
 BiometricAuthNative:{checkBiometry:async()=>({isAvailable:true,deviceIsSecure:true}),internalAuthenticate:async()=>{}},
 LocalNotifications:{checkPermissions:async()=>({display:'granted'}),requestPermissions:async()=>({display:'granted'}),getPending:async()=>({notifications:[{id:1},{id:2}]}),cancel:async()=>{},schedule:async()=>({}),addListener:()=>{}},
 SpeechRecognition:{available:async()=>({available:true}),checkPermissions:async()=>({speechRecognition:'granted'})}}}"""
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();errs=[]
    ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2);pg=await ctx.new_page();await pg.route('https://tcwurdqdgqjohelgpvtp.supabase.co/**',route)
    await pg.add_init_script(PLUG);pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.goto(URL);await pg.wait_for_timeout(500);await pg.evaluate("$('#inSkip')&&$('#inSkip').click()");await pg.wait_for_timeout(400)
    await pg.click('[data-act=authMode][data-m=signup]');await pg.fill('#au_name','خالد');await pg.fill('#au_ws','م');await pg.fill('#au_user','diag1');await pg.fill('#au_pw','secret1');await pg.fill('#au_pw2','secret1');await pg.click('[data-act=authCreate]');await pg.wait_for_timeout(1500)
    await pg.evaluate("closeModal();$('#ask').classList.contains('open')&&$('#askNo').click()")
    await pg.evaluate("location.hash='#/diag'");await pg.wait_for_timeout(1500)
    print('diag rows',await pg.evaluate("(window._diag||[]).map(x=>x.st[0]+':'+x.name).join(' | ')"))
    await pg.screenshot(path='d_diag.png',full_page=True)
    # عطل متعمَّد داخل أمر
    await pg.evaluate("ACT.boom=()=>{throw new Error('عطل تجريبي')};const b=document.createElement('button');b.dataset.act='boom';b.id='boom';document.body.appendChild(b)")
    await pg.click('#boom');await pg.wait_for_timeout(5000)
    print('reported',[ (e['msg'],e['plat'],e['build']) for e in getattr(M,'errors',[])])
    print('ERR',[e for e in errs if 'عطل تجريبي' not in e]);await b.close()
asyncio.run(main())

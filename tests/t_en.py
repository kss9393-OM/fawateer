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


PAGES=['#/','#/projects','#/archive','#/bills','#/study','#/household','#/debts','#/rents','#/properties','#/occupancy','#/cheques','#/contracts','#/vendors','#/accounts','#/forecast','#/wealth','#/analytics','#/props','#/aging','#/vat','#/devices','#/backup','#/settings','#/more','#/hub/exp','#/hub/inc','#/hub/money','#/invform/new','#/approvals','#/trash','#/diag']
import json
async def main():
  async with async_playwright() as p:
    b,pg,errs=await setup(p,False,'a')
    E=lambda js: pg.evaluate(js)
    await E("localStorage.setItem('fw_lang','en')"); await pg.add_init_script("window.I18N_DEBUG=1"); await pg.reload(); await pg.wait_for_timeout(2500)
    print('lang', await E("[document.documentElement.lang,document.documentElement.dir,IS_EN]"))
    await E("(async()=>{await save('pettyCash',{id:'pc_h',name:'مصروف البيت',household:true,monthlyBudget:300,topups:[{id:'t1',date:today(),amount:300}]});await save('tuition',{id:'tu1',who:'child',person:'سارة',stage:'school',level:'الصف الخامس',institution:'مدرسة الرواد',year:'2026/2027',total:1200,installments:[{id:'i1',dueDate:addMonths(today(),1),amount:600}],payments:[]})})()")
    left={}
    import time,sys
    for h in PAGES:
      t0=time.time(); await E(f"closeModal();location.hash='{h}'"); await pg.wait_for_timeout(700); print('page',h,round(time.time()-t0,1),flush=True)
      ar=await E("(()=>{const o=new Set();const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n;while((n=w.nextNode())){const t=n.nodeValue.trim();if(/[\u0600-\u06FF]/.test(t)&&n.parentNode.offsetParent!==null&&!n.parentNode.closest('[data-noi18n],script,style'))o.add(t.slice(0,80))}for(const e of document.querySelectorAll('[placeholder],[title],[aria-label]'))for(const a of ['placeholder','title','aria-label']){const v=e.getAttribute(a);if(v&&/[\u0600-\u06FF]/.test(v))o.add('@'+a+':'+v.slice(0,60))}return [...o]})()")
      if ar: left[h]=ar
      if h in ('#/','#/projects','#/settings','#/household','#/invform/new','#/forecast'): await pg.screenshot(path='en_'+(h.strip('#/').replace('/','_') or 'home')+'.png')
    miss=await E("[...(window.I18N_MISS||[])]"); open('en_miss.json','w').write(json.dumps(sorted(miss),ensure_ascii=False,indent=0)); print('miss',len(miss))
    open('en_left.json','w').write(json.dumps(left,ensure_ascii=False,indent=1))
    USERDATA=('مشاريع','سارة','مدرسة الرواد','School الرواد')
    tot=sorted(set(x for v in left.values() for x in v if not any(u in x for u in USERDATA))); print('arabic left', len(tot)); print(tot[:80])
    print('chart ltr', await E("(async()=>{location.hash='#/';await new Promise(r=>setTimeout(r,600));const t=[...document.querySelectorAll('#view svg text')].map(x=>[x.textContent,+x.getAttribute('x')]).filter(x=>/^[A-Z][a-z]{2}$/.test(x[0]));return t.length>=6&&t[0][1]<t[t.length-1][1]&&t[0][0]!=='Dec'})()"))
    print('back arrow flipped', await E("(async()=>{location.hash='#/settings';await new Promise(r=>setTimeout(r,500));const u=document.querySelector('#backBtn svg');return u?getComputedStyle(u).transform!=='none':null})()"))
    # الهاتف
    await pg.set_viewport_size({'width':400,'height':860}); await E("location.hash='#/'"); await pg.wait_for_timeout(700); await pg.screenshot(path='en_m_home.png')
    await E("location.hash='#/household'"); await pg.wait_for_timeout(600); await pg.screenshot(path='en_m_household.png')
    await E("location.hash='#/invform/new'"); await pg.wait_for_timeout(600); await pg.screenshot(path='en_m_invform.png')
    # الرجوع للعربية من الإعدادات
    await pg.set_viewport_size({'width':1366,'height':800}); await E("location.hash='#/settings'"); await pg.wait_for_timeout(600)
    await pg.click('[data-act=setLang][data-v=ar]'); await pg.wait_for_timeout(2500)
    print('back to arabic', await E("[document.documentElement.lang,document.documentElement.dir,IS_EN,$('#title').textContent]"))
    print('ERR',errs[:5]); await b.close()
asyncio.run(main())

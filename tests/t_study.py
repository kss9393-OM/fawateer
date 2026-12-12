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
    async def okask():
      await pg.wait_for_timeout(300)
      if await E("$('#ask').classList.contains('open')"): await pg.click('#askOk'); await pg.wait_for_timeout(400)
    await E("save('accounts',{id:'acc1',name:'بنك مسقط',type:'bank',openingBalance:5000,openingDate:'2026-01-01'})")
    await go(pg,'#/study'); await pg.evaluate('closeModal()')
    print('nav item',await E("!!$('#sidenav a[data-r^=study]')"))
    await pg.click('[data-act=stNew]'); await pg.wait_for_timeout(300)
    await pg.select_option('#st_who','child'); await pg.fill('#st_person','سارة'); await pg.select_option('#st_stage','university'); await pg.wait_for_timeout(200)
    print('uni levels',await E("$$('#dl_stlv option').map(o=>o.value).slice(-3).join(',')"))
    await pg.select_option('#st_stage','school'); await pg.wait_for_timeout(200)
    print('school levels',await E("$$('#dl_stlv option').length"))
    await pg.fill('#st_level','الصف الخامس'); await pg.fill('#st_inst','مدرسة الرواد'); await pg.fill('#st_total','1200')
    await pg.select_option('#st_n','3'); await pg.fill('#st_first',await E("addMonths(today(),-2)")); await pg.select_option('#st_every','2')
    await pg.click('[data-act=stGen]'); print('rows',await E("$$('#st_rows .sti_a').map(i=>i.value).join('+')"))
    await pg.click('[data-act=stSave]'); await pg.wait_for_timeout(600)
    print('hash',await E("location.hash.startsWith('#/studyone/')"))
    tid=await E("live('tuition')[0].id")
    print('calc',await E(f"(c=>[c.total,c.paid,c.overdue,c.lateN,c.status])(stCalc(byId('tuition','{tid}')))"))
    print('alert',await E("smartAlerts().filter(a=>a.ic==='graduation-cap').map(a=>a.t.replace(/<[^>]+>/g,'')+' | '+a.chip)"))
    await pg.click('[data-act=stPay]'); await pg.wait_for_timeout(300); print('pay default',await pg.input_value('#rp_amt'))
    await pg.fill('#rp_amt','500'); await pg.click('[data-act=stPaySave]'); await okask()
    print('after pay',await E(f"(c=>[c.paid,c.remaining,c.overdue,c.status,c.sched.map(x=>x.left).join('/')])(stCalc(byId('tuition','{tid}')))"))
    print('balance',await E("accBalances()['acc1']"))
    # زوجة وشخصي
    await E("save('tuition',{id:'tu_w',who:'wife',person:'مريم',stage:'college',level:'دبلوم',institution:'كلية التقنية',year:'2026/2027',total:800,installments:[],dueDate:addMonths(today(),1),payments:[]})")
    await E("save('tuition',{id:'tu_s',who:'self',person:'خالد',stage:'university',level:'ماجستير',institution:'جامعة السلطان قابوس',year:'2026/2027',total:3000,installments:[{id:'a',dueDate:addMonths(today(),3),amount:1500},{id:'b',dueDate:addMonths(today(),9),amount:1500}],payments:[{id:'p1',date:today(),amount:1500}]})")
    await go(pg,'#/study','st_list.png',True)
    print('kpis',await E("$$('#view .stat .v').map(x=>x.innerText).join(' | ')"))
    await pg.click('[data-act=stFilter][data-v=wife]'); await pg.wait_for_timeout(300); print('wife filter',await E("$$('#view .card .li').length"),await E("$$('#view .stat .v')[0].innerText"))
    await pg.click('[data-act=stFilter][data-v=all]')
    print('fc',await E("forecast(null).rows.slice(0,4).map(r=>r3(r.outC)).join(',')"))
    await go(pg,'#/studyone/'+tid,'st_one.png',True)
    # العام التالي
    await pg.click('[data-act=stRenew]'); await pg.wait_for_timeout(900)
    print('renew',await E("(t=>[t.level,t.year,t.installments.length,t.payments.length])(live('tuition').find(x=>x.person==='سارة'&&x.id!=='"+tid+"'))"))
    await E("closeModal()")
    # الإخفاء من الإعدادات
    await go(pg,'#/settings'); await pg.uncheck('#st_study'); await pg.click('[data-act=saveSettings]'); await pg.wait_for_timeout(400)
    print('hidden',await E("[!!$('#sidenav a[data-r^=study]'),S.settings.hideStudy,smartAlerts().some(a=>a.ic==='graduation-cap')]"))
    await go(pg,'#/'); await E("location.hash='#/hub/exp'"); await pg.wait_for_timeout(400); print('hub tile hidden',await E("!$('#view [href=\"#/study\"],#view [data-h=\"#/study\"]')"))
    await go(pg,'#/settings'); await pg.check('#st_study'); await pg.click('[data-act=saveSettings]'); await pg.wait_for_timeout(400); print('shown again',await E("!!$('#sidenav a[data-r^=study]')"))
    print('ERR',errs); await b.close()
asyncio.run(main())

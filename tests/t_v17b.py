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
    b,pg,errs=await setup(p,False,'s')
    E=lambda js: pg.evaluate(js)
    # بيانات: كهرباء بثلاث دفعات سابقة ثم قفزة
    await E("""(async()=>{const r={id:'rcr_e',name:'كهرباء البيت',billType:'electricity',variable:true,amount:20,frequency:'monthly',nextDate:addMonths(today(),1),active:true};await save('recurring',r);
     const vals=[20,22,21,35];for(let k=0;k<4;k++){const d=addMonths(today(),k-3);await save('invoices',{id:'inv_r_rcr_e_'+d.replace(/-/g,''),recurringId:'rcr_e',vendorName:'نماء',date:d,paidAt:d,totalAmount:vals[k],currency:S.settings.currency,exchangeRate:1,status:'paid',allocations:[],attachments:[],tags:[],notes:'كهرباء البيت'})}
     await save('invoices',{id:'d1',vendorName:'محل السعادة',date:today(),totalAmount:47.5,currency:S.settings.currency,exchangeRate:1,status:'paid',allocations:[],attachments:[],tags:[]});
     await save('invoices',{id:'d2',vendorName:'محل السعادة',date:addDays0(today(),-2),totalAmount:47.5,currency:S.settings.currency,exchangeRate:1,status:'paid',allocations:[],attachments:[],tags:[]});
     await save('rentals',{id:'rent_f',propertyName:'بناية',unitName:'شقة 2',tenantName:'أحمد',rentAmount:300,frequency:'monthly',startDate:addMonths(today(),-1),endDate:addMonths(today(),11),deposit:300,payments:[{id:'p0',date:today(),amount:300,paymentMethod:'cash'}],attachments:[]});
     await save('cheques',{id:'chq_b',dir:'in',status:'bounced',party:'خميس',amount:150,number:'55',dueDate:today(),history:[{st:'bounced'}]});
     await save('cheques',{id:'chq_o',dir:'out',status:'held',party:'مورد الحديد',amount:900,number:'88',dueDate:addDays0(today(),2)});
    })()""".replace('addDays0(today(),-2)','new Date(Date.now()-2*864e5).toISOString().slice(0,10)').replace('addDays0(today(),2)','new Date(Date.now()+2*864e5).toISOString().slice(0,10)'))
    await go(pg,'#/'); await pg.evaluate('closeModal()')
    print('alerts',await E("smartAlerts().map(a=>a.t.replace(/<[^>]+>/g,'')+' | '+a.chip)"))
    await pg.screenshot(path='s_home.png',full_page=True)
    k=await E("smartAlerts().find(a=>a.k&&a.k.startsWith('dup_')).k"); await pg.click(f'[data-act=dismissAlert][data-k="{k}"]'); await pg.wait_for_timeout(300)
    print('after dismiss',len(await E("smartAlerts()")))
    # الثروة
    await go(pg,'#/forecast','s_fc_nocash.png',True)
    await pg.fill('#fc_cash','5000'); await pg.click('[data-act=fcCash]'); await pg.wait_for_timeout(500)
    fc=await E("(f=>({start:f.start,inn:f.inn,out:f.out,min:f.minB,end:f.end,r0:f.rows[0]}))(forecast(null))"); print('fc',fc)
    await pg.fill('#wf_rent','10'); await pg.dispatch_event('#wf_rent','change'); await pg.select_option('#wf_vac','rent_f'); await pg.fill('#wf_xo','8000'); await pg.dispatch_event('#wf_xo','change'); await pg.wait_for_timeout(400)
    print('scenario',await E("(f=>[f.end,f.minB,f.neg])(forecast(WIF))"),await E("$('#fcOut .hint')?.innerText"))
    await pg.screenshot(path='s_forecast.png',full_page=True)
    await go(pg,'#/wealth'); await pg.click('[data-act=wNew][data-k=asset]'); await pg.fill('#w_name','بناية الخوض'); await pg.select_option('#w_type','property'); await pg.fill('#w_val','180000'); await pg.click('[data-act=wSave]'); await pg.wait_for_timeout(400)
    await pg.click('[data-act=wNew][data-k=liability]'); await pg.fill('#w_name','تمويل البناية'); await pg.fill('#w_val','60000'); await pg.fill('#w_mon','850'); await pg.click('[data-act=wSave]'); await pg.wait_for_timeout(500)
    print('wealth',await E("(c=>[c.assets,c.liabs,c.net,c.cash])(wealthCalc())"),await E("live('wealth').filter(w=>w.kind==='snap').map(s=>s.id+':'+s.net)"))
    # لقطة شهر سابق لرؤية الرسم
    await E("save('wealth',{id:'snap_'+addMonths(today(),-1).slice(0,7),kind:'snap',month:addMonths(today(),-1).slice(0,7),assets:150000,liabs:62000,net:88000})"); await go(pg,'#/wealth'); await pg.wait_for_timeout(300); await pg.screenshot(path='s_wealth.png',full_page=True)
    print('loan in fc',await E("forecast(null).rows[0].outL"))
    await pg.evaluate("S.settings.theme='dark';applyTheme()"); await go(pg,'#/forecast','s_fc_dark.png')
    print('ERR',errs); await b.close()
asyncio.run(main())

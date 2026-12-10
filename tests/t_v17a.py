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
    b,pg,errs=await setup(p,False,'k')
    E=lambda js: pg.evaluate(js)
    await E("""(async()=>{await save('rentals',{id:'rent_t',propertyName:'بناية الخوض',unitName:'شقة 1',tenantName:'سالم',tenantPhone:'',rentAmount:300,frequency:'monthly',startDate:addMonths(today(),-1),payments:[],attachments:[]})})()""")
    await go(pg,'#/rent/rent_t'); await pg.evaluate('closeModal()')
    await pg.click('[data-act=chqBulk]'); await pg.fill('#cb_no','000451'); await pg.fill('#cb_bank','بنك مسقط'); await pg.fill('#cb_n','4'); await pg.click('[data-act=chqBulkSave]'); await pg.wait_for_timeout(500)
    print('cheques',await E("live('cheques').map(c=>c.number+':'+c.dueDate+':'+c.status)"))
    await pg.screenshot(path='k_rent_chq.png',full_page=True)
    cid=await E("live('cheques').sort((a,b)=>a.dueDate.localeCompare(b.dueDate))[0].id")
    await go(pg,'#/cheques','k_cheques.png')
    await pg.click(f'[data-act=chqSet][data-id="{cid}"][data-v=deposited]'); await pg.wait_for_timeout(300)
    await pg.click(f'[data-act=chqSet][data-id="{cid}"][data-v=cleared]'); await pg.wait_for_timeout(400)
    print('rent after clear',await E("rentCalc(byId('rentals','rent_t')).paid"),await E("byId('rentals','rent_t').payments.map(p=>p.id+':'+p.notes)"))
    await pg.click('[data-act=chqFilter][data-v=all]'); await pg.wait_for_timeout(200)
    print('status',await E(f"byId('cheques','{cid}').status"))
    # ارتداد بعد التحصيل
    await E(f"(async()=>{{const c=clone(byId('cheques','{cid}'));c.status='bounced';await save('cheques',c);await chqApply(c)}})()"); await pg.wait_for_timeout(300)
    print('rent after bounce',await E("rentCalc(byId('rentals','rent_t')).paid"))
    # عقد مقاول
    pid=await E("live('projects')[0].id"); await go(pg,'#/project/'+pid); await pg.evaluate('closeModal()')
    await pg.click('[data-act=kNew]'); await pg.fill('#k_name','مقاولات الريامي'); await pg.fill('#k_val','40000'); await pg.click('[data-act=kSave]'); await pg.wait_for_timeout(500)
    kid=await E("live('contracts')[0].id"); print('k',await E("location.hash"))
    await pg.fill('[data-mp="0"]','100'); await pg.fill('[data-mp="1"]','50'); await pg.click('[data-act=kSaveProg]'); await pg.wait_for_timeout(300)
    print('kcalc',await E(f"(c=>[c.prog,c.earned,c.payable,c.allowed])(kCalc(byId('contracts','{kid}')))"))
    await pg.click('a.btn, button.btn >> text=تسجيل دفعة للمقاول') if False else await go(pg,f'#/invform/new?contract={kid}')
    print('prefill',await pg.input_value('[data-f=totalAmount]'),await pg.input_value('[data-f=vendorName]'))
    await pg.click('[data-act=saveInv]'); await pg.wait_for_timeout(500)
    await go(pg,f'#/invform/new?contract={kid}&amt=5000'); await pg.click('[data-act=saveInv]'); await pg.wait_for_timeout(400)
    print('warn shown',await E("$('#ask').classList.contains('open')"),await E("$('#askBody').innerText.slice(0,160)"))
    await pg.click('#askOk'); await pg.wait_for_timeout(500)
    await go(pg,f'#/contract/{kid}','k_contract.png',True)
    print('over',await E(f"kCalc(byId('contracts','{kid}')).over"))
    # شيك صادر للمقاول
    await go(pg,'#/cheques'); await pg.click('[data-act=chqDir][data-v=out]'); await pg.click('[data-act=chqNew]'); await pg.fill('#cq_party','مقاولات الريامي'); await pg.fill('#cq_amt','1000'); await pg.fill('#cq_no','777'); await pg.select_option('#cq_link','k:'+kid); await pg.click('[data-act=chqSave]'); await pg.wait_for_timeout(400)
    oid=await E("live('cheques').find(c=>c.dir==='out').id"); await pg.click(f'[data-act=chqSet][data-id="{oid}"][data-v=cleared]'); await pg.wait_for_timeout(400)
    print('k paid after out cheque',await E(f"kCalc(byId('contracts','{kid}')).paid"))
    await pg.evaluate("location.hash='#/invform/'+'inv_chq_"+"'+"+"''") if False else None
    await go(pg,'#/project/'+pid,'k_project.png',True)
    print('ERR',errs); await b.close()
asyncio.run(main())

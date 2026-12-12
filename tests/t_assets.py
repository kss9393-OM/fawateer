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
    await E("""(async()=>{const D=n=>new Date(Date.now()+n*864e5).toISOString().slice(0,10);
     await save('wealth',{id:'wl_k',kind:'asset',type:'property',name:'بناية كرشا',propertyName:'بناية كرشا',value:200000,createdAt:D(-200)+'T00:00:00.000Z',units:[{id:'u1',name:'محل 1',utype:'shop',rent:250},{id:'u2',name:'محل 2',utype:'shop',rent:250},{id:'u3',name:'شقة 1',utype:'apartment',rent:180},{id:'u4',name:'شقة 2',utype:'apartment',rent:180}]});
     await save('rentals',{id:'r1',propertyId:'wl_k',unitId:'u1',propertyName:'بناية كرشا',unitName:'محل 1',tenantName:'النور',rentAmount:250,frequency:'monthly',startDate:D(-100),endDate:D(40),payments:[],attachments:[]});
     await save('rentals',{id:'r2',propertyId:'wl_k',unitId:'u2',propertyName:'بناية كرشا',unitName:'محل 2',tenantName:'السابق',rentAmount:240,frequency:'monthly',startDate:D(-300),endedAt:D(-45),payments:[],attachments:[]});
     await save('rentals',{id:'r3',propertyId:'wl_k',unitId:'u3',propertyName:'بناية كرشا',unitName:'شقة 1',tenantName:'سالم',rentAmount:180,frequency:'monthly',startDate:D(-20),payments:[],attachments:[]})})()""")
    # صيانة على وحدة من صفحة العقار
    await go(pg,'#/property/wl_k'); await pg.evaluate('closeModal()')
    await pg.click('[data-act=open][data-h="#/invform/new?prop=wl_k&kind=maintenance"]'); await pg.wait_for_timeout(300)
    print('prefill',await pg.evaluate("[$('[data-f=propertyName]').value,$('[data-f=assetKind]').value,$('[data-f=category]').value,!!$('[data-f=unitId]')]"))
    await pg.select_option('[data-f=unitId]','u1'); await pg.fill('[data-f=vendorName]','ورشة التبريد'); await pg.fill('[data-f=totalAmount]','45'); await pg.click('[data-act=saveInv]'); await pg.wait_for_timeout(500)
    if await E("$('#ask').classList.contains('open')"): await pg.click('#askOk'); await pg.wait_for_timeout(400)
    print('saved',await E("(i=>[i.propertyName,i.unitId,i.assetKind])(live('invoices').find(i=>i.vendorName==='ورشة التبريد'))"))
    # تغيير العقار في فاتورة عادية يُظهر الوحدات
    await go(pg,'#/invform/new'); await pg.select_option('[data-f=propertyName]','بناية كرشا'); await pg.wait_for_timeout(300); print('unit select appears',await E("!!$('[data-f=unitId]')&&!!$('[data-f=assetKind]')"))
    # خطة صيانة متأخرة ثم «تمّت»
    await go(pg,'#/property/wl_k'); await pg.click('[data-act=mpNew]'); await pg.click('[data-act=mpTpl][data-n="صيانة المكيفات"]'); await pg.fill('#mp_next',await E("new Date(Date.now()-3*864e5).toISOString().slice(0,10)")); await pg.fill('#mp_cost','120'); await pg.click('[data-act=mpSave]'); await pg.wait_for_timeout(400)
    print('alert',await E("smartAlerts().filter(a=>a.ic==='wrench'||a.ic==='door-open').map(a=>a.t.replace(/<[^>]+>/g,'')+' | '+a.chip)"))
    print('fc has plan',await E("forecast(null).rows[0].outC>=120"))
    await go(pg,'#/property/wl_k'); await pg.click('[data-act=open]:has-text("تمّت")'); await pg.wait_for_timeout(300)
    print('plan prefill',await pg.evaluate("[$('[data-f=totalAmount]').value,$('[data-f=notes]')?.value]")); await pg.fill('[data-f=vendorName]','ورشة التبريد'); await pg.click('[data-act=saveInv]'); await pg.wait_for_timeout(500)
    if await E("$('#ask').classList.contains('open')"): await pg.click('#askOk'); await pg.wait_for_timeout(400)
    print('plan advanced',await E("(m=>[m.lastDate===today(),m.nextDate===addMonths(today(),6)])(byId('wealth','wl_k').maint[0])"))
    # مشروع تطوير مرتبط
    await go(pg,'#/property/wl_k'); await pg.click('[data-act=propProjNew]'); await pg.fill('#pm_name','تجديد الشقق'); print('preset',await pg.input_value('#pm_prop')); await pg.click('[data-act=pmSave]'); await pg.wait_for_timeout(500)
    pj=await E("live('projects').find(x=>x.name==='تجديد الشقق').id")
    await E(f"save('invoices',{{id:'inv_dev',vendorName:'مقاول الدهان',date:today(),totalAmount:900,currency:S.settings.currency,exchangeRate:1,status:'paid',allocations:[{{projectId:'{pj}',budgetItemId:null,amount:900}}],attachments:[],tags:[]}})")
    print('asset totals',await E("(a=>['maintenance','development'].map(k=>k+':'+a.filter(x=>x.kind===k).reduce((t,x)=>t+x.amt,0)))(assetInvs(byId('wealth','wl_k')))"))
    await go(pg,'#/property/wl_k','a_property.png',True)
    await go(pg,'#/props'); print('props row',await E("$('#view table tr:nth-child(2)').innerText.replace(/\\s+/g,' ')"))
    await go(pg,'#/occupancy','a_occ.png',True)
    print('occ',await E("(d=>[d.U.length,d.U.filter(x=>x.r).length,d.U.filter(x=>!x.r).map(x=>x.u.name+':'+x.days+':'+x.lost).join(',')])(occData())"))
    print('occ stats',await E("$$('#view .stat .v').slice(0,4).map(x=>x.innerText).join(' | ')"),'expiring',await E("$$('#view .card')[3]?.innerText.includes('النور')"))
    await pg.click('[data-act=occXlsx]'); await pg.wait_for_timeout(500); print('xlsx',await E("S.syncLog.at(-1)?.fileName||''")); await pg.evaluate('closeModal()')
    print('ERR',errs); await b.close()
asyncio.run(main())

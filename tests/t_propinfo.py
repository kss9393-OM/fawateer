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
    await go(pg,'#/properties'); await pg.evaluate('closeModal()')
    await pg.click('[data-act=propNew]'); await pg.wait_for_timeout(300)
    print('info closed for new', await E("!$('details.ppinfo').open"))
    await pg.fill('#pp_name','بناية كرشا'); await pg.fill('#pp_loc','الخوض السادسة، السيب'); await pg.fill('#pp_val','180000'); await pg.select_option('#pp_use','resCom')
    await pg.click('details.ppinfo summary')
    await pg.fill('#pp_survey','2-11-14-03-0045'); await pg.fill('#pp_plot','312'); await pg.fill('#pp_block','14'); await pg.fill('#pp_area','600'); await pg.fill('#pp_barea','1450'); await pg.fill('#pp_deed','2019/55812')
    await pg.fill('#pp_map','https://maps.app.goo.gl/abc123XYZ')
    await pg.fill('#ug_n','2'); await pg.click('[data-act=ugAdd]'); await pg.wait_for_timeout(200)
    await pg.click('[data-act=propSave]'); await pg.wait_for_timeout(600)
    p=await E("(p=>({usage:p.usage,surveyNo:p.surveyNo,plotNo:p.plotNo,blockNo:p.blockNo,landArea:p.landArea,builtArea:p.builtArea,deedNo:p.deedNo,mapUrl:p.mapUrl,units:p.units.length}))(propsReg()[0])")
    print('saved',p)
    pid=await E("propsReg()[0].id")
    await go(pg,'#/property/'+pid,'pi_prop.png',True)
    print('card', await E("[...$$('.pigrid .pi')].map(x=>x.innerText.replace(/\\s+/g,' ')).join(' | ')"))
    print('badge', await E("$('#view .hdr .badge').innerText"), 'map', await E("$('#view a[target=_blank]').href"))
    await pg.context.grant_permissions(['clipboard-read','clipboard-write'])
    await pg.click('[data-act=copyVal][data-v="2-11-14-03-0045"]'); await pg.wait_for_timeout(200); print('copied', await E("navigator.clipboard.readText()"))
    # رابط غير آمن يُرفض، وإعادة الفتح تُبقي الحقول
    await pg.click('[data-act=propEdit]'); await pg.wait_for_timeout(300); print('info open on edit', await E("$('details.ppinfo').open"), await pg.input_value('#pp_plot'))
    await pg.fill('#pp_map','javascript:alert(1)'); await pg.click('[data-act=propSave]'); await pg.wait_for_timeout(500)
    print('bad url', repr(await E("propsReg()[0].mapUrl")), 'fallback', await E("(async()=>{closeModal();render();await new Promise(r=>setTimeout(r,300));return $('#view a[target=_blank]').href.startsWith('https://www.google.com/maps/search/')})()"))
    await go(pg,'#/properties'); print('list badge', await E("$('#view .card .badge').innerText"))
    # عقار بلا بيانات يعرض الدعوة للإضافة
    await E("save('wealth',{id:'wl_x',kind:'asset',type:'property',name:'أرض العامرات',units:[]})")
    await go(pg,'#/property/wl_x'); print('empty prompt', await E("$('#view').innerText.includes('أضف الرقم المساحي')"))
    await pg.set_viewport_size({'width':400,'height':860}); await go(pg,'#/property/'+pid,'pi_prop_m.png',True)
    print('ERR',errs); await b.close()
asyncio.run(main())

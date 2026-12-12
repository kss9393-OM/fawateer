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
    b,pg,errs=await setup(p,False,'p')
    E=lambda js: pg.evaluate(js)
    await go(pg,'#/properties','p_empty.png'); await pg.evaluate('closeModal()')
    await pg.click('[data-act=propNew]'); await pg.fill('#pp_name','بناية كرشا'); await pg.fill('#pp_loc','الخوض'); await pg.fill('#pp_val','220000')
    await pg.fill('#ug_n','2'); await pg.select_option('#ug_t','shop'); await pg.fill('#ug_r','250'); await pg.click('[data-act=ugAdd]')
    await pg.fill('#ug_n','3'); await pg.select_option('#ug_t','apartment'); await pg.fill('#ug_r','180'); await pg.click('[data-act=ugAdd]')
    await pg.screenshot(path='p_modal.png'); await pg.click('[data-act=propSave]'); await pg.wait_for_timeout(500)
    pid=await E("propsReg()[0].id"); print('units',await E("propsReg()[0].units.map(u=>u.name+':'+u.utype+':'+u.rent).join(' | ')"))
    await go(pg,'#/rents'); await pg.click('[data-act=newRent]'); await pg.wait_for_timeout(200)
    print('default',await pg.evaluate("[$('#rn_psel').selectedOptions[0].text,$('#rn_usel').selectedOptions[0].text,$('#rn_amt').value]"))
    await pg.fill('#rn_ten','أحمد'); await pg.fill('#rn_start',await E("today()")); await pg.click('[data-act=saveRent]'); await pg.wait_for_timeout(500)
    print('linked',await E("(r=>[r.propertyName,r.unitName,!!r.propertyId,!!r.unitId,r.rentAmount])(live('rentals')[0])"))
    await go(pg,'#/rents'); await pg.click('[data-act=newRent]'); await pg.wait_for_timeout(200)
    print('second default',await pg.evaluate("[$('#rn_usel').selectedOptions[0].text,[...$('#rn_usel').options].map(o=>o.text).join(' / ')]"))
    await pg.screenshot(path='p_rentform.png')
    u1=await E(f"byId('wealth','{pid}').units[0].id"); await pg.select_option('#rn_usel',u1); await pg.fill('#rn_ten','سالم'); await pg.fill('#rn_amt','260'); await pg.click('[data-act=saveRent]'); await pg.wait_for_timeout(300)
    print('double warn',await E("$('#ask').classList.contains('open')&&$('#askBody').innerText.slice(0,60)")); await pg.click('#askNo') if await E("!!$('#askNo')") else None
    await pg.evaluate('closeModal()')
    # تأجير من صفحة العقار
    await go(pg,f'#/property/{pid}','p_property.png',True); u4=await E(f"byId('wealth','{pid}').units[3].id")
    await pg.click(f'[data-act=unitRent][data-u="{u4}"]'); await pg.wait_for_timeout(200); print('prefill',await pg.evaluate("[$('#rn_usel').selectedOptions[0].text,$('#rn_amt').value]"))
    await pg.fill('#rn_ten','خميس'); await pg.click('[data-act=saveRent]'); await pg.wait_for_timeout(400)
    # إعادة التسمية
    await go(pg,f'#/property/{pid}'); await pg.click('[data-act=propEdit]'); await pg.fill('#pp_name','بناية كرشا الجديدة'); await pg.fill('[data-un="0"]','محل الزاوية'); await pg.click('[data-act=propSave]'); await pg.wait_for_timeout(500)
    print('renamed',await E("live('rentals').map(r=>r.propertyName+'/'+r.unitName).sort().join(' | ')"))
    # استيراد عقد قديم غير مرتبط
    await E("save('rentals',{id:'rent_old',propertyName:'بناية الخوض',unitName:'شقة 7',tenantName:'ناصر',rentAmount:200,frequency:'monthly',startDate:today(),payments:[],attachments:[]})")
    await go(pg,'#/properties'); print('import hint',await E("!!$('[data-act=propsImport]')")); await pg.click('[data-act=propsImport]'); await pg.wait_for_timeout(500)
    print('imported',await E("propsReg().map(p=>p.name+':'+p.units.map(u=>u.name).join(',')).join(' | ')"),await E("!!byId('rentals','rent_old').propertyId"))
    await go(pg,'#/properties','p_list.png',True); await go(pg,'#/rents','p_rents.png',True)
    print('vacline',await E("$$('.vacline').map(x=>x.innerText).join(' | ')"))
    print('props occupancy units',await E("propsReg().map(p=>propStats(p)).map(s=>s.us.length+'/'+s.rented).join(',')"))
    print('ERR',errs); await b.close()
    b,pg,errs=await setup(p,True,'pm'); await pg.evaluate('closeModal()')
    await pg.evaluate("(async()=>{await save('wealth',{id:'wl_k',kind:'asset',type:'property',name:'بناية كرشا',propertyName:'بناية كرشا',value:0,units:[{id:'u1',name:'محل 1',utype:'shop',rent:250},{id:'u2',name:'محل 2',utype:'shop',rent:250},{id:'u3',name:'شقة 1',utype:'apartment',rent:180},{id:'u4',name:'شقة 2',utype:'apartment',rent:180}]});await save('rentals',{id:'r1',propertyId:'wl_k',unitId:'u1',propertyName:'بناية كرشا',unitName:'محل 1',tenantName:'مؤسسة النور',rentAmount:250,frequency:'monthly',startDate:addMonths(today(),-2),payments:[{id:'p',date:today(),amount:250}],attachments:[]})})()")
    await go(pg,'#/properties','p_m_list.png',True); await go(pg,'#/hub/inc','p_m_hub.png')
    print('ERR m',errs); await b.close()
asyncio.run(main())

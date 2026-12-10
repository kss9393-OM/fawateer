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


SENT=['دفعت ٤٥ ريال كهرباء البيت','دفعت خمسة وأربعين ريال كهرباء البيت نقداً','فاتورة الماء ١٢ ريال و ٥٠٠ بيسة','دفعت ثلاثمية وخمسين ريال للإنترنت',
 'استلمت إيجار أحمد ٣٠٠','قبضت من أحمد الحارثي ثلاث مية ريال إيجار شقة 3','اشتريت أسمنت بـ 90 ريال من مؤسسة الأفق لمواد البناء لمشروع بناء المنزل',
 'بنزين عشرين ريال','دفعت ألفين وخمسمية ريال للمقاول','دفعت ريال ونص قهوة','غداء العمال ستطعش ريال بالبطاقة','حولت ميتين ريال مؤسسة الأفق','دفعت ٤٥.٢٥٠ ريال كهرباء']
async def main():
  async with async_playwright() as p:
    b,pg,errs=await setup(p,False,'v')
    E=lambda js: pg.evaluate(js)
    await E("""(async()=>{await save('recurring',{id:'rcr_e',name:'كهرباء البيت',billType:'electricity',variable:true,amount:20,frequency:'monthly',nextDate:today(),active:true});
     await save('recurring',{id:'rcr_w',name:'ماء البيت',billType:'water',variable:true,amount:8,frequency:'monthly',nextDate:today(),active:true});
     await save('recurring',{id:'rcr_n',name:'إنترنت',billType:'internet',variable:false,amount:28,frequency:'monthly',nextDate:today(),active:true});
     await save('rentals',{id:'rent_a',propertyName:'بناية الخوض',unitName:'شقة 3',tenantName:'أحمد الحارثي',rentAmount:300,frequency:'monthly',startDate:today(),payments:[],attachments:[]});await runRecurring()})()""")
    for t in SENT:
      r=await E(f"(r=>[r.amount,r.kind,r.bill&&r.bill.name,r.rental&&r.rental.tenantName,r.vendor&&r.vendor.name||r.vendorName,r.project&&r.project.name,r.item,r.method,r.category])(parseSentence({t!r}))")
      print(t,'=>',r)
    # واجهة سطح المكتب: Ctrl+J
    await go(pg,'#/'); await pg.evaluate('closeModal()'); await pg.keyboard.press('Control+j'); await pg.wait_for_timeout(300)
    await pg.fill('#vcTxt','دفعت خمسة وأربعين ريال كهرباء البيت نقداً'); await pg.wait_for_timeout(400); await pg.screenshot(path='v_modal.png')
    await pg.click('[data-act=vcDo]'); await pg.wait_for_timeout(500)
    print('bill paid',await E("live('invoices').filter(i=>i.recurringId==='rcr_e').map(i=>i.status+':'+i.totalAmount+':'+i.paymentMethod)"))
    await pg.keyboard.press('Control+j'); await pg.fill('#vcTxt','اشتريت أسمنت بـ 90 ريال من مؤسسة الأفق لمواد البناء لمشروع بناء المنزل'); await pg.wait_for_timeout(400); await pg.click('[data-act=vcDo]'); await pg.wait_for_timeout(500)
    print('expense',await E("(i=>[i.vendorName,i.totalAmount,i.allocations.map(a=>projName(a.projectId)),i.items.map(x=>x.name),i.tags])(byId('invoices',location.hash.split('/')[2]))"))
    await pg.keyboard.press('Control+j'); await pg.fill('#vcTxt','استلمت إيجار أحمد ٣٠٠'); await pg.wait_for_timeout(400); await pg.click('[data-act=vcDo]'); await pg.wait_for_timeout(500)
    print('rent',await E("rentCalc(byId('rentals','rent_a')).paid"),await E("$('#modal').classList.contains('open')&&$('#modalBody h3').innerText"))
    await pg.evaluate('closeModal()'); await pg.keyboard.press('Control+j'); await pg.fill('#vcTxt','بنزين عشرين ريال'); await pg.wait_for_timeout(300); await pg.click('[data-act=vcForm]'); await pg.wait_for_timeout(500)
    print('form prefill',await pg.input_value('[data-f=totalAmount]'),await pg.input_value('[data-f=category]'))
    print('ERR',errs); await b.close()
    # هاتف مع إضافات محاكاة
    b=await p.chromium.launch(); errs=[]; ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2); pg=await ctx.new_page(); await pg.route('https://tcwurdqdgqjohelgpvtp.supabase.co/**',route)
    await pg.add_init_script("""window.SCHED=[];window.Capacitor={isNativePlatform:()=>true,Plugins:{
      LocalNotifications:{checkPermissions:async()=>({display:window.PERM||'prompt'}),requestPermissions:async()=>{window.PERM='granted';return{display:'granted'}},getPending:async()=>({notifications:SCHED.map(n=>({id:n.id}))}),cancel:async o=>{SCHED=[]},schedule:async o=>{SCHED.push(...o.notifications);return{notifications:o.notifications.map(n=>({id:n.id}))}},addListener:(e,f)=>{window.NLIS=f}},
      SpeechRecognition:{available:async()=>({available:true}),checkPermissions:async()=>({speechRecognition:'granted'}),requestPermissions:async()=>({speechRecognition:'granted'}),start:async o=>{window.SRO=o;return{matches:['دفعت ٢٨ ريال انترنت','دفعت 28 ريال إنترنت']}}}}}""")
    pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.goto(URL); await pg.wait_for_timeout(500); await pg.evaluate("$('#inSkip')&&$('#inSkip').click()"); await pg.wait_for_timeout(400)
    await pg.click('[data-act=authMode][data-m=signup]'); await pg.fill('#au_name','خالد'); await pg.fill('#au_ws','م'); await pg.fill('#au_user','kvm1'); await pg.fill('#au_pw','secret1'); await pg.fill('#au_pw2','secret1'); await pg.click('[data-act=authCreate]'); await pg.wait_for_timeout(1200)
    await pg.evaluate('closeModal()')
    await pg.evaluate("""(async()=>{await save('recurring',{id:'rcr_n',name:'إنترنت',billType:'internet',amount:28,frequency:'monthly',nextDate:new Date(Date.now()+3*864e5).toISOString().slice(0,10),active:true});
      await save('rentals',{id:'rent_a',propertyName:'بناية',unitName:'شقة 3',tenantName:'أحمد',rentAmount:300,frequency:'monthly',startDate:new Date(Date.now()+5*864e5).toISOString().slice(0,10),payments:[],attachments:[]});
      await save('cheques',{id:'c1',dir:'in',status:'held',party:'سالم',amount:300,number:'12',dueDate:new Date(Date.now()+6*864e5).toISOString().slice(0,10)})})()""")
    await pg.wait_for_timeout(3000); print('ask shown',await pg.evaluate("$('#ask').classList.contains('open')&&$('#askBody').innerText.slice(0,40)"))
    await pg.click('#askOk'); await pg.wait_for_timeout(800)
    print('notifs',await pg.evaluate("[S.settings.notifs,SCHED.length,SCHED.slice(0,5).map(n=>n.title+' | '+n.body+' | '+new Date(n.schedule.at).toISOString().slice(0,16))]"))
    print('mic visible',await pg.evaluate("!$('#micBtn').hidden"))
    await pg.evaluate('closeModal()'); await pg.click('#micBtn'); await pg.wait_for_timeout(800); print('heard',await pg.input_value('#vcTxt'),await pg.evaluate("SRO.language"))
    await pg.screenshot(path='v_m_modal.png')
    await pg.evaluate("NLIS({notification:{extra:{h:'#/bills'}}})"); await pg.wait_for_timeout(500); print('tap->',await pg.evaluate("location.hash"))
    await pg.evaluate('closeModal()'); await pg.evaluate("location.hash='#/settings'"); await pg.wait_for_timeout(500); await pg.locator('text=تذكيرات الهاتف').scroll_into_view_if_needed(); await pg.screenshot(path='v_m_settings.png')
    print('ERR m',errs); await b.close()
asyncio.run(main())

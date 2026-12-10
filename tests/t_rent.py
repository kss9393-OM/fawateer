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
    b,pg,errs=await setup(p,False,'r')
    await pg.evaluate("location.hash='#/rents'"); await pg.wait_for_timeout(400); print('rents',await pg.evaluate('location.hash'))
    await pg.screenshot(path='r_empty.png')
    await pg.click('[data-act=newRent]'); await pg.fill('#rn_prop','بناية الخوض'); await pg.fill('#rn_unit','شقة 3'); await pg.fill('#rn_ten','أحمد الحارثي'); await pg.fill('#rn_ph','99123456'); await pg.fill('#rn_amt','300')
    st=await pg.evaluate("addMonths(today(),-3)"); await pg.fill('#rn_start',st); await pg.fill('#rn_end',await pg.evaluate("addMonths(today(),1)"))
    await pg.click('[data-act=saveRent]'); await pg.wait_for_timeout(500)
    rid=await pg.evaluate("live('rentals')[0].id"); print('hash',await pg.evaluate('location.hash'))
    c=await pg.evaluate(f"(c=>({{due:c.dueTotal,ar:c.arrears,st:c.status,late:c.lateDays,next:c.next}}))(rentCalc(byId('rentals','{rid}')))"); print('calc0',c)
    await pg.click('[data-act=rentPay]'); await pg.fill('#rtp_amt','600'); await pg.click('[data-act=rentPaySave]'); await pg.wait_for_timeout(500)
    print('receipt:',(await pg.input_value('#stTxt')).replace('\n',' | '))
    await pg.evaluate('closeModal()')
    c=await pg.evaluate(f"(c=>({{ar:c.arrears,st:c.status,first:c.firstUnpaid&&c.firstUnpaid.d}}))(rentCalc(byId('rentals','{rid}')))"); print('calc1',c)
    await go(pg,'#/','r_home.png')
    print('att rent',await pg.evaluate("$$('.att .ai').map(a=>a.innerText.replace(/\\n/g,' ')).filter(t=>t.includes('أحمد'))"))
    await go(pg,'#/rent/'+rid,'r_detail_late.png',True)
    print('wa',await pg.evaluate("decodeURIComponent(($$('#view a.btn').find(a=>a.href.includes('wa.me'))||{}).href||'').slice(0,120)"))
    await pg.click('[data-act=rentPay]'); await pg.fill('#rtp_amt','700'); await pg.click('[data-act=rentPaySave]'); await pg.wait_for_timeout(500); await pg.evaluate('closeModal()')
    c=await pg.evaluate(f"(c=>({{ar:c.arrears,adv:c.advance,st:c.status,thru:c.paidThrough}}))(rentCalc(byId('rentals','{rid}')))"); print('calc2',c)
    await go(pg,'#/rent/'+rid,'r_detail_ok.png',True)
    pid=await pg.evaluate(f"byId('rentals','{rid}').payments[1].id")
    await pg.click(f'[data-act=rentReceipt][data-pid="{pid}"]'); await pg.wait_for_timeout(200); await pg.click('[data-act=rentReceiptPdf]'); await pg.wait_for_timeout(600); await pg.screenshot(path='r_receipt_pdf.png'); await pg.evaluate("ACT.closeReport()")
    await pg.click('[data-act=rentStmt]'); await pg.wait_for_timeout(600); await pg.screenshot(path='r_stmt.png'); await pg.evaluate("ACT.closeReport()")
    # عقد ثانٍ سنوي بنفس العقار
    await go(pg,'#/rents'); await pg.click('[data-act=newRent]'); await pg.fill('#rn_prop','بناية الخوض'); await pg.fill('#rn_unit','محل 1'); await pg.fill('#rn_ten','مؤسسة النور'); await pg.fill('#rn_amt','2400'); await pg.select_option('#rn_freq','yearly'); await pg.fill('#rn_start',await pg.evaluate("addMonths(today(),-1)")); await pg.click('[data-act=saveRent]'); await pg.wait_for_timeout(400)
    await go(pg,'#/rents','r_list.png',True)
    await pg.click('[data-act=rentsXlsx]'); await pg.wait_for_timeout(800); print('xlsx',await pg.evaluate("S.syncLog.at(-1).fileName")); await pg.evaluate('closeModal()')
    await pg.click('[data-act=rentsPdf]'); await pg.wait_for_timeout(500); await pg.screenshot(path='r_report.png'); await pg.evaluate("ACT.closeReport()")
    # إنهاء العقد
    await go(pg,'#/rent/'+rid); await pg.click('[data-act=rentEnd][data-v="1"]'); await pg.wait_for_timeout(200); await pg.click('#ask .btn.pri'); await pg.wait_for_timeout(300)
    print('ended',await pg.evaluate(f"[byId('rentals','{rid}').endedAt,rentCalc(byId('rentals','{rid}')).status]"))
    await pg.evaluate("syncNow()"); await pg.wait_for_timeout(1500); print('cloud rentals',sum(1 for k in M.recs if k[1]=='rentals'))
    await pg.click('[data-act=setTheme][data-v=dark]') if False else None
    await pg.evaluate("S.settings.theme='dark';applyTheme()"); await go(pg,'#/rents','r_dark.png')
    print('ERR',errs); await b.close()
    b,pg,errs=await setup(p,True,'rm')
    await pg.evaluate("closeModal()")
    await pg.evaluate("""(async()=>{await save('rentals',{id:'rent_x',propertyName:'فيلا العذيبة',unitName:'الدور الأرضي',tenantName:'سالم',tenantPhone:'91234567',rentAmount:450,frequency:'monthly',startDate:addMonths(today(),-2),payments:[{id:'p1',date:today(),amount:450,paymentMethod:'cash'}],attachments:[]})})()""")
    await go(pg,'#/rents','r_m_list.png'); await go(pg,'#/rent/rent_x','r_m_detail.png',True)
    print('ERR m',errs); await b.close()
asyncio.run(main())

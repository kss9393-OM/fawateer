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
    b,pg,errs=await setup(p,False,'b')
    await go(pg,'#/bills','b_empty.png')
    # كهرباء متغيرة بدأت قبل شهرين، وإنترنت ثابت يستحق بعد 5 أيام، وقسط فات موعده
    async def add(tp,name,amt,next_expr,var=None,acc=''):
      await go(pg,'#/bills'); await pg.click('[data-act=newRec]'); await pg.click(f'#rc_types [data-v={tp}]')
      if name: await pg.fill('#rc_name',name)
      await pg.fill('#rc_amt',amt); await pg.fill('#rc_next',await pg.evaluate(next_expr))
      if acc: await pg.fill('#rc_acc',acc)
      if var is not None: await pg.set_checked('#rc_var',var)
      await pg.click('[data-act=saveRec]'); await pg.wait_for_timeout(600); print('after save',await pg.evaluate("[location.hash,$('#modal').classList.contains('open'),$('#modalBody').innerText.slice(0,80),$$('[data-act=newRec]').length]"),errs)
    await add('electricity','','25',"addMonths(today(),-2)",acc='1002-3344')
    await add('internet','','28',"new Date(Date.now()+5*864e5).toISOString().slice(0,10)")
    await add('loan','قسط السيارة','180',"addMonths(today(),-1)",var=False)
    print('recs',await pg.evaluate("live('recurring').map(r=>[r.name,r.billType,r.variable,r.nextDate])"))
    print('gen',await pg.evaluate("live('invoices').filter(i=>i.recurringId).map(i=>i.notes+':'+i.date+':'+i.status+':'+i.totalAmount+(i.estimated?'~':''))"))
    await pg.screenshot(path='b_month.png',full_page=True)
    # دفع الكهرباء لهذا الشهر بمبلغ فعلي
    btn=pg.locator('.li.bill',has_text='كهرباء').locator('[data-act=billPay]'); await btn.click(); await pg.wait_for_timeout(200)
    print('placeholder',await pg.get_attribute('#bp_amt','placeholder'),'val',await pg.input_value('#bp_amt'))
    await pg.fill('#bp_amt','31.450'); await pg.click('[data-act=billPaySave]'); await pg.wait_for_timeout(400)
    # الشهر السابق: ادفع الكهرباء والقسط
    await pg.click('[data-act=billMonth][data-v="-1"]'); await pg.wait_for_timeout(300)
    for nm in ['كهرباء','قسط']:
      await pg.locator('.li.bill',has_text=nm).locator('[data-act=billPay]').click(); await pg.wait_for_timeout(200)
      if not await pg.input_value('#bp_amt'): await pg.fill('#bp_amt','27')
      await pg.click('[data-act=billPaySave]'); await pg.wait_for_timeout(400)
    await pg.click('[data-act=billMonth][data-v="0"]'); await pg.wait_for_timeout(300)
    await pg.screenshot(path='b_after.png',full_page=True)
    print('estimate now',await pg.evaluate("billEstimate(live('recurring').find(r=>r.billType==='electricity'))"))
    # دفع مبكر للإنترنت الشهر القادم
    await pg.click('[data-act=billMonth][data-v="1"]'); await pg.wait_for_timeout(300)
    await pg.locator('.li.bill',has_text='إنترنت').locator('[data-act=billPay]').click(); await pg.wait_for_timeout(200); await pg.click('[data-act=billPaySave]'); await pg.wait_for_timeout(400)
    print('internet next',await pg.evaluate("live('recurring').find(r=>r.billType==='internet').nextDate"), 'rerun',await pg.evaluate("runRecurring()"))
    print('inv count',await pg.evaluate("live('invoices').filter(i=>i.recurringId).length"))
    await pg.click('[data-act=billMonth][data-v="0"]'); await pg.wait_for_timeout(300)
    # إلغاء الدفع
    await pg.locator('.li.bill',has_text='كهرباء').locator('[data-act=billUnpay]').click(); await pg.click('#ask .btn.pri'); await pg.wait_for_timeout(300)
    print('unpaid',await pg.evaluate("billMonthStats(today().slice(0,7)).open.length"))
    await go(pg,'#/','b_home.png')
    print('strip',await pg.evaluate("($('.billstrip')||{}).innerText"))
    await pg.keyboard.press('Alt+5'); await pg.wait_for_timeout(300); print('alt5',await pg.evaluate('location.hash'))
    await pg.keyboard.press('Alt+0'); await pg.wait_for_timeout(300); print('alt0',await pg.evaluate('location.hash'))
    await go(pg,'#/recurring'); print('alias',await pg.evaluate("$('#view h2')?.innerText"))
    await pg.evaluate("S.settings.theme='dark';applyTheme()"); await go(pg,'#/bills','b_dark.png',True)
    print('ERR',errs); await b.close()
    b,pg,errs=await setup(p,True,'bm'); await pg.evaluate('closeModal()')
    await pg.evaluate("""(async()=>{await save('recurring',{id:'rcr_a',name:'كهرباء البيت',billType:'electricity',variable:true,amount:22,frequency:'monthly',nextDate:addMonths(today(),-1),active:true});await save('recurring',{id:'rcr_b',name:'ماء',billType:'water',variable:true,amount:8,frequency:'monthly',nextDate:today(),active:true});await runRecurring()})()""")
    await pg.wait_for_timeout(500); await pg.evaluate('closeModal()')
    await go(pg,'#/bills','b_m.png',True); await go(pg,'#/','b_m_home.png')
    await go(pg,'#/bills'); await pg.evaluate('closeModal()'); await pg.locator('[data-act=billPay]').first.click(); await pg.wait_for_timeout(200); await pg.screenshot(path='b_m_pay.png')
    print('ERR m',errs); await b.close()
asyncio.run(main())

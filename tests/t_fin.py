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
  import openpyxl,datetime
  async with async_playwright() as p:
    b,pg,errs=await setup(p,False,'f')
    E=lambda js: pg.evaluate(js)
    await go(pg,'#/accounts'); await pg.evaluate('closeModal()')
    await pg.click('[data-act=accNew][data-t=bank]'); await pg.fill('#ac_name','بنك مسقط'); await pg.fill('#ac_open','1000'); await pg.click('[data-act=accSave]'); await pg.wait_for_timeout(400)
    await go(pg,'#/accounts'); await pg.click('[data-act=accNew]'); await pg.select_option('#ac_type','cash'); await pg.fill('#ac_name','النقد'); await pg.fill('#ac_open','200'); await pg.check('[data-acdef=cash]'); await pg.click('[data-act=accSave]'); await pg.wait_for_timeout(400)
    ids=await E("Object.fromEntries(accs().map(a=>[a.name,a.id]))"); bank,cash=ids['بنك مسقط'],ids['النقد']
    # فاتورة نقدية عبر النموذج
    await go(pg,'#/invform/new'); await pg.fill('[data-f=vendorName]','محل الخليج'); await pg.fill('[data-f=totalAmount]','30'); print('form acc default',await pg.input_value('[data-f=accountId]')==cash)
    await pg.select_option('[data-f=paymentMethod]','bank_transfer'); await pg.wait_for_timeout(100); print('acc follows method',await pg.input_value('[data-f=accountId]')==bank)
    await pg.select_option('[data-f=paymentMethod]','cash'); await pg.click('[data-act=saveInv]'); await pg.wait_for_timeout(500)
    if await E("$('#ask').classList.contains('open')"): await pg.click('#askOk'); await pg.wait_for_timeout(400)
    # إيجار ودفعة إلى البنك
    await E("""(async()=>{await save('rentals',{id:'rent_v',propertyName:'بناية الخوض',unitName:'محل 1',tenantName:'مؤسسة النور',rentAmount:525,frequency:'monthly',startDate:addMonths(today(),-3),vatRate:5,deposit:500,payments:[],attachments:[]})})()""")
    await go(pg,'#/rent/rent_v'); await pg.click('[data-act=rentPay]'); await pg.fill('#rtp_amt','525'); print('rent acc default',await pg.input_value('#rtp_acc')==bank); await pg.click('[data-act=rentPaySave]'); await pg.wait_for_timeout(400); await pg.evaluate('closeModal()')
    # تحويل
    await go(pg,'#/accounts'); await pg.click('[data-act=txNew][data-k=transfer]'); await pg.select_option('#tx_from',bank); await pg.select_option('#tx_to',cash); await pg.fill('#tx_amt','100'); await pg.click('[data-act=txSave]'); await pg.wait_for_timeout(300)
    print('balances',await E(f"(b=>[b['{bank}'],b['{cash}']])(accBalances())"))
    # عملية بلا حساب
    await E("save('invoices',{id:'inv_un',vendorName:'بلا حساب',date:today(),totalAmount:12,currency:S.settings.currency,exchangeRate:1,paymentMethod:'card',status:'paid',allocations:[],attachments:[],tags:[]})")
    print('unassigned',await E("unassignedMoves().map(m=>m.key)"))
    await go(pg,'#/accounts?assign=1','f_assign.png'); await pg.click('[data-act=asgAuto]'); await pg.wait_for_timeout(400); print('after auto',await E("unassignedMoves().length"),await E("byId('invoices','inv_un').accountId")==bank)
    # كشف CSV
    t=await E("today()"); y=await E("addMonths(today(),0)")
    d=datetime.date.fromisoformat(t); f=lambda x:x.strftime('%d/%m/%Y')
    csv='التاريخ,البيان,مدين,دائن,الرصيد\n'+f(d)+',TRANSFER FROM AL NOOR,,525.000,1525.000\n'+f(d)+',CARD PURCHASE,12.000,,1513.000\n'+f(d)+',TRANSFER TO CASH,100.000,,1413.000\n'+f(d)+',BANK CHARGES,"1,500",,1411.500\n'
    open('stmt.csv','w',encoding='utf-8').write(csv)
    await go(pg,f'#/account/{bank}'); await pg.set_input_files(f'[data-recon="{bank}"]','stmt.csv'); await pg.wait_for_timeout(800)
    print('recon',await E("(R=>[R.rows.length,R.rows.filter(r=>r.m).length,R.rows.filter(r=>!r.m).map(r=>r.desc+':'+r.amt),R.missing.length,R.lastBal&&R.lastBal.bal,R.calc])(window._recon)"))
    await pg.screenshot(path='f_recon.png',full_page=True)
    await pg.click('[data-act=reconAdd]'); await pg.wait_for_timeout(400); print('after add bal',await E(f"accBalances()['{bank}']"))
    # كشف XLSX بتواريخ Excel وأعمدة إنجليزية
    wb=openpyxl.Workbook(); ws=wb.active; ws.append(['Bank Muscat statement']); ws.append(['Value Date','Narration','Withdrawal','Deposit','Balance']); ws.append([d,'SALARY',None,800,2211.5]); ws.append([d,'TRANSFER FROM AL NOOR',None,525,0]); wb.save('stmt.xlsx')
    await go(pg,f'#/account/{bank}'); await pg.set_input_files(f'[data-recon="{bank}"]','stmt.xlsx'); await pg.wait_for_timeout(1000)
    print('xlsx recon',await E("(R=>[R.rows.length,R.rows.map(r=>r.date+':'+r.amt+':'+(!!r.m))])(window._recon)"))
    # الربحية والأعمار والضريبة
    await E("""(async()=>{await save('invoices',{id:'inv_p',vendorName:'صيانة',date:today(),totalAmount:105,taxAmount:5,subtotalAmount:100,currency:S.settings.currency,exchangeRate:1,paymentMethod:'cash',status:'paid',propertyName:'بناية الخوض',allocations:[],attachments:[],tags:[]});
      await save('wealth',{id:'w_p',kind:'asset',type:'property',name:'بناية الخوض',value:150000,propertyName:'بناية الخوض',valuedAt:today()})})()""")
    await go(pg,'#/props','f_props.png'); print('props',await E("$('#view table')?.innerText.replace(/\\s+/g,' ').slice(0,300)"))
    await go(pg,'#/aging','f_aging.png'); print('aging',await E("agingData().map(r=>r.name+':'+r.b.join('/')+':'+r.max)"))
    await go(pg,'#/vat','f_vat.png'); print('vat',await E("(d=>[d.outV,d.inV,d.net])(vatData(today().slice(0,4)+'-Q'+Math.ceil(+today().slice(5,7)/3)))"))
    print('wealth uses accounts',await E("(c=>[c.fromAccounts,c.cash])(wealthCalc())"),'fc start',await E("forecast(null).start"))
    await go(pg,'#/accounts','f_accounts.png'); await go(pg,f'#/account/{bank}','f_account.png',True)
    print('ERR',errs); await b.close()
asyncio.run(main())

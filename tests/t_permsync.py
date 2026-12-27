import os,sys
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import asyncio,json
from playwright.async_api import async_playwright
from mockcloud import M,route
URL='file://'+os.path.abspath(os.path.join(HERE,'..','web','dist','index.html'))
FAMILY={'tpl':'family','c':{'invoices':2,'recurring':2,'tuition':2,'pettyCash':2,'vendors':1,'accounts':1},'scope':{'tuitionWho':['child','wife'],'accounts':[],'inv':['pettyCash','bills']}}
VIEW={"c":{"txns":1,"wealth":1,"cheques":1,"rentals":1,"tuition":1,"vendors":1,"accounts":1,"invoices":1,"projects":1,"contracts":1,"pettyCash":1,"recurring":1,"budgetItems":1,"receivables":1},"tpl":"viewer","scope":{"accounts":[]},"custom":True}
# أزرار مسموحة للمشاهد: تنقّل وعرض وتقارير فقط
SAFE={'open','close','view','stFilter','billMonth','print','printLog','statement','share','copyVal','toggleMask','filter','tab','sort','more','back','ctx','reportDebts','debtReport','chip','setTab','pmonth','month','seg','zoom','exportX','exportXlsx','occXlsx','csv','xlsx','search','clearSearch','page','toggle','hubTab','go','menu','sync','syncNow','cloudSync','fab0','hideCtx','unlock','gate','showAll','nav','sideToggle','expand','collapse','dl','download','waStmt','wa','call','sms','repStmt','stmt','rentStmt','imgView','viewImg','zoomImg','prev','next','yr','year','period','range','dash','kpi','card','lockNow','reportProject','reportItem','reportInv','toggleFilters','exListXlsx','exListCsv','exListPdf','debtFilter','chqDir','chqFilter','rentFilter','rentsPdf','rentsXlsx','agingXlsx','vatXlsx','pdfStmt','copyStmt','rentReceipt','rentReceiptPdf','sortArch','dismissAlert','doPrint','dlFile','shareFile','closeReport','closeViewer'}
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); errs=[]
    async def mk(mobile,w=400):
      ctx=await b.new_context(viewport={'width':w,'height':860}); pg=await ctx.new_page()
      await pg.route('https://tcwurdqdgqjohelgpvtp.supabase.co/**',route); await pg.route('https://raw.githubusercontent.com/**',lambda r:r.abort())
      if mobile: await pg.add_init_script("window.Capacitor={isNativePlatform:()=>true,Plugins:{}}")
      pg.on('pageerror',lambda e:errs.append(str(e)))
      await pg.goto(URL); await pg.wait_for_timeout(500); await pg.evaluate("$('#inSkip')&&$('#inSkip').click()"); await pg.wait_for_timeout(600); return ctx,pg
    _,pc=await mk(False,1300)
    await pc.click('[data-act=authMode][data-m=signup]'); await pc.fill('#au_name','خالد'); await pc.fill('#au_ws','x'); await pc.fill('#au_user','khaled'); await pc.fill('#au_pw','secret1'); await pc.fill('#au_pw2','secret1'); await pc.click('[data-act=authCreate]'); await pc.wait_for_timeout(1500)
    await pc.click('[data-act=demo]'); await pc.wait_for_timeout(5000); await pc.evaluate("syncNow({silent:true})"); await pc.wait_for_timeout(2500)
    await pc.evaluate("rpc('fw_add_member',{p_token:cloudTok(),p_username:'shatha',p_password:'secret2',p_display:'شذى',p_role:'user',p_perms:%s})"%json.dumps(FAMILY)); await pc.wait_for_timeout(500)
    w=next(u for u in M.users.values() if u['username']=='shatha')
    ctx,ph=await mk(True); P=ph.evaluate
    await ph.fill('#au_user','shatha'); await ph.fill('#au_pw','secret2'); await ph.click('[data-act=authLogin]'); await ph.wait_for_timeout(3500)
    print('family projects', await P("live('projects').length"))
    # 1) تُغيَّر الصلاحية والتطبيق مغلق، ثم يُفتح من جديد
    w['perms']=VIEW
    await ph.reload(); await ph.wait_for_timeout(8000)
    print('after reopen', await P("[USER.perms.tpl,live('projects').length,live('receivables').length,live('budgetItems').length]"))
    # 2) جهاز متضرر سابقاً: الصلاحيات محفوظة جديدة لكن البيانات ناقصة
    await P("(async()=>{S.projects=[];await clearStore('projects');S.settings.permsPulledFor=undefined;await saveSettings()})()")
    await P("window._meAt=0;syncNow({silent:true})"); await ph.wait_for_timeout(4000)
    print('self-heal', await P("live('projects').length"))
    # 3) لا أزرار كتابة في أي صفحة
    pid=await P("live('projects')[0].id"); did=await P("live('receivables')[0].id"); iid=await P("live('invoices')[0].id")
    rid=await P("(live('rentals')[0]||{}).id||''"); prop=await P("(propsReg()[0]||{}).id||''")
    bad={}
    for h in ['#/','#/projects','#/project/'+pid,'#/archive','#/inv/'+iid,'#/bills','#/study','#/household','#/debts','#/debt/'+did,'#/cheques','#/contracts','#/properties']+(['#/rent/'+rid] if rid else [])+(['#/property/'+prop] if prop else [])+['#/rents','#/hub/exp','#/hub/inc']:
      await P(f"closeModal();location.hash='{h}'"); await ph.wait_for_timeout(700)
      acts=await P("[...new Set($$('#view [data-act]').filter(e=>e.offsetParent!==null).map(e=>e.dataset.act+(e.dataset.act==='open'?(':'+(e.dataset.h||'').split('/')[1]):'')))]")
      odd=[a for a in acts if a.split(':')[0] not in SAFE or a in ('open:invform','open:debtform')]
      if odd: bad[h]=odd
    print('write buttons', json.dumps(bad,ensure_ascii=False))
    print('fab', await P("!$('#fab')||$('#fab').hidden||getComputedStyle($('#fab')).display==='none'"))
    print('ERR',errs); await b.close()
asyncio.run(main())

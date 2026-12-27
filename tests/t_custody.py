import os,sys
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import asyncio,json
from playwright.async_api import async_playwright
from mockcloud import M,route
URL='file://'+os.path.abspath(os.path.join(HERE,'..','web','dist','index.html'))
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); errs=[]
    async def mk(mobile,w=400):
      ctx=await b.new_context(viewport={'width':w,'height':860}); pg=await ctx.new_page()
      await pg.route('https://tcwurdqdgqjohelgpvtp.supabase.co/**',route); await pg.route('https://raw.githubusercontent.com/**',lambda r:r.abort())
      if mobile: await pg.add_init_script("window.Capacitor={isNativePlatform:()=>true,Plugins:{}}")
      pg.on('pageerror',lambda e:errs.append(('PH ' if mobile else 'PC ')+str(e)))
      await pg.goto(URL); await pg.wait_for_timeout(500); await pg.evaluate("$('#inSkip')&&$('#inSkip').click()"); await pg.wait_for_timeout(600); return pg
    async def sync(pg): await pg.evaluate("closeModal();window._meAt=0;syncNow({silent:true})"); await pg.wait_for_timeout(3000)
    pc=await mk(False,1300); E=pc.evaluate
    await pc.click('[data-act=authMode][data-m=signup]'); await pc.fill('#au_name','خالد'); await pc.fill('#au_ws','x'); await pc.fill('#au_user','khaled'); await pc.fill('#au_pw','secret1'); await pc.fill('#au_pw2','secret1'); await pc.click('[data-act=authCreate]'); await pc.wait_for_timeout(1500)
    await pc.click('[data-act=demo]'); await pc.wait_for_timeout(5000)
    proj=await E("live('projects')[0].id"); item=await E("live('budgetItems').find(b=>b.projectId===live('projects')[0].id).id")
    await E(f"save('pettyCash',{{id:'pc_bro',name:'عُهدة سالم - البناء',holderName:'سالم',projectId:'{proj}',topups:[{{id:'t1',date:today(),amount:500}}]}})")
    await E("save('pettyCash',{id:'pc_site',name:'عُهدة الموقع',topups:[{id:'t2',date:today(),amount:200}]})")
    await sync(pc)
    # إضافة الأخ بقالب «إدارة عُهدة فقط»
    await E("location.hash='#/settings'"); await pc.wait_for_timeout(1200); await pc.click('[data-act=newUser]'); await pc.wait_for_timeout(200)
    await pc.select_option('#um_role','custody'); await pc.fill('#um_name','سالم'); await pc.fill('#um_user','salem'); await pc.fill('#um_pw','secret3'); await pc.fill('#um_pw2','secret3'); await pc.click('[data-act=userSave]'); await pc.wait_for_timeout(1200)
    s_=next(u for u in M.users.values() if u['username']=='salem'); print('created', s_['perms'])
    await pc.click('[data-act=permEdit]'); await pc.wait_for_timeout(300)
    print('tpl selected', await E("$('[data-act=permTpl].on').dataset.v"))
    await pc.click('[data-act=permSave]'); await pc.wait_for_timeout(400); print('needs custody', s_['perms']['scope'].get('pettyCash'))
    await pc.check('#pm_pettyCash_pc_bro'); await pc.screenshot(path='cu_perm.png'); await pc.click('[data-act=permSave]'); await pc.wait_for_timeout(800)
    print('saved perms', s_['perms']['c'], s_['perms']['scope'])
    # هاتف الأخ
    ph=await mk(True); P=ph.evaluate
    await ph.fill('#au_user','salem'); await ph.fill('#au_pw','secret3'); await ph.click('[data-act=authLogin]'); await ph.wait_for_timeout(3500)
    print('bro data', await P("({pc:live('pettyCash').map(p=>p.name).join(','),inv:live('invoices').length,projects:live('projects').length,debts:live('receivables').length,vendors:live('vendors').length,rentals:live('rentals').length,acc:live('accounts').length})"))
    print('bro nav', await P("navList().filter(Array.isArray).map(x=>x[0]+(x[0]==='household'?':'+x[3]:'')).join(',')"))
    await P("closeModal();location.hash='#/'"); await ph.wait_for_timeout(500)
    print('bro home', await P("$('#view').innerText.includes('عُهدة سالم')"))
    await ph.click('#view [data-act=hhAdd]'); await ph.wait_for_timeout(300)
    print('custody cats', await P("$$('#hh_cats .chip').map(c=>c.dataset.v).slice(0,3).join(',')"))
    await ph.fill('#hh_amt','120'); await ph.fill('#hh_vendor','مؤسسة الإسمنت'); await ph.click('[data-act=hhAddSave]'); await ph.wait_for_timeout(500)
    await ph.click('#view [data-act=hhAdd]'); await ph.wait_for_timeout(300); await ph.click('[data-act=hhCat][data-v="وقود السيارة"]'); await ph.fill('#hh_amt','15'); await ph.fill('#hh_vendor','محطة شل'); await ph.click('[data-act=hhAddSave]'); await ph.wait_for_timeout(500)
    print('pending local', await P("live('invoices').filter(i=>i.approval==='pending').map(i=>i.vendorName).join(',')"))
    print('self approve', await P("(async()=>{window._lastClick=0;const i=live('invoices').find(i=>i.vendorName==='محطة شل');await save('invoices',{...i,approval:'approved'});return byId('invoices',i.id).approval})()"))
    print('general inv', await P("(async()=>{window._lastClick=Date.now();try{await save('invoices',{id:'gx',vendorName:'x',totalAmount:5,date:today(),allocations:[]});return 'saved'}catch(e){return 'denied'}})()"))
    print('other custody', await P("(async()=>{window._lastClick=Date.now();try{await save('invoices',{id:'gy',vendorName:'x',totalAmount:5,date:today(),pettyCashId:'pc_site',allocations:[]});return 'saved'}catch(e){return 'denied'}})()"))
    await sync(ph)
    srv=[v['data'] for v in M.recs.values() if v['coll']=='invoices' and v['data'].get('pettyCashId')=='pc_bro']
    print('server', sorted((d['vendorName'],d.get('approval')) for d in srv))
    await P("location.hash='#/household'"); await ph.wait_for_timeout(500); await ph.screenshot(path='cu_bro.png')
    # المدير يعتمد ويرفض
    await sync(pc)
    print('admin alert', await E("smartAlerts().filter(a=>a.ic==='clipboard-list').map(a=>a.t).join('')"))
    await E("location.hash='#/approvals'"); await pc.wait_for_timeout(600); print('approvals list', await E("$$('#view .li').length"))
    await pc.screenshot(path='cu_approvals.png')
    cem=await E("live('invoices').find(i=>i.vendorName==='مؤسسة الإسمنت').id"); fuel=await E("live('invoices').find(i=>i.vendorName==='محطة شل').id")
    await pc.click(f'[data-act=apOpen][data-inv="{cem}"]'); await pc.wait_for_timeout(400)
    print('default project', await E("$('#ap_proj').value")==proj, await E("!!$('#ap_item')"))
    await pc.select_option('#ap_item',item); await pc.screenshot(path='cu_apmodal.png'); await pc.click('[data-act=apSave]'); await pc.wait_for_timeout(500)
    await pc.click(f'[data-act=apOpen][data-inv="{fuel}"]'); await pc.wait_for_timeout(300); await pc.click('[data-act=apReject]'); await pc.wait_for_timeout(300)
    await pc.fill('#askIn','الصورة غير واضحة'); await pc.click('#askOk'); await pc.wait_for_timeout(500)
    print('admin state', await E(f"[byId('invoices','{cem}').approval,JSON.stringify(byId('invoices','{cem}').allocations.map(a=>[a.projectId===\'{proj}\',a.budgetItemId===\'{item}\',a.amount])),byId('invoices','{fuel}').approval,byId('invoices','{fuel}').rejectReason]"))
    await sync(pc); await sync(ph)
    await P("location.hash='#/household'"); await ph.wait_for_timeout(600)
    print('bro sees', await P(f"[byId('invoices','{cem}').approval,byId('invoices','{fuel}').approval,$('#view').innerText.includes('الصورة غير واضحة'),!$('#view [data-act=hhExpEdit][data-inv=\"{cem}\"]'),!!$('#view [data-act=hhExpEdit][data-inv=\"{fuel}\"]')]"))
    print('edit approved', await P(f"(async()=>{{window._lastClick=Date.now();try{{await save('invoices',{{...byId('invoices','{cem}'),totalAmount:1}});return 'saved'}}catch(e){{return 'denied'}}}})()"))
    await ph.click(f'#view [data-act=hhExpEdit][data-inv="{fuel}"]'); await ph.wait_for_timeout(300); await ph.fill('#hh_note','صورة جديدة'); await ph.click('[data-act=hhAddSave]'); await ph.wait_for_timeout(500)
    print('resubmitted', await P(f"byId('invoices','{fuel}').approval"))
    await ph.screenshot(path='cu_bro2.png')
    await sync(ph); await sync(pc)
    print('admin after', await E(f"[byId('invoices','{fuel}').approval,pcPending().length,projStats(byId('projects','{proj}')).spent>=120]"))
    print('ERR',errs); await b.close()
asyncio.run(main())

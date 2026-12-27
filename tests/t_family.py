import os
HERE=os.path.dirname(os.path.abspath(__file__))
import asyncio,json
from playwright.async_api import async_playwright
from mockcloud import M,route
URL='file://'+os.path.abspath(os.path.join(HERE,'..','web','dist','index.html'))
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); errs=[]
    async def mk(mobile):
      ctx=await b.new_context(viewport={'width':400 if mobile else 1300,'height':860}); pg=await ctx.new_page()
      await pg.route('https://tcwurdqdgqjohelgpvtp.supabase.co/**',route)
      await pg.route('https://raw.githubusercontent.com/**',lambda r:r.abort())
      await pg.route('https://github.com/**',lambda r:r.abort())
      if mobile: await pg.add_init_script("window.Capacitor={isNativePlatform:()=>true,Plugins:{}}")
      pg.on('pageerror',lambda e:errs.append(('PH' if mobile else 'PC')+' '+str(e)))
      await pg.goto(URL); await pg.wait_for_timeout(500); await pg.evaluate("$('#inSkip')&&$('#inSkip').click()"); await pg.wait_for_timeout(600); return pg
    async def sync(pg): await pg.evaluate("window._meAt=0;syncNow({silent:true})"); await pg.wait_for_timeout(2500)
    pc=await mk(False); E=pc.evaluate
    await pc.click('[data-act=authMode][data-m=signup]'); await pc.wait_for_timeout(200)
    await pc.fill('#au_name','خالد'); await pc.fill('#au_ws','العائلة'); await pc.fill('#au_user','khaled'); await pc.fill('#au_pw','secret1'); await pc.fill('#au_pw2','secret1')
    await pc.click('[data-act=authCreate]'); await pc.wait_for_timeout(1500)
    await pc.click('[data-act=demo]'); await pc.wait_for_timeout(5000)
    await E("""(async()=>{await save('accounts',{id:'acc_b',name:'بنك مسقط',type:'bank',openingBalance:5000,openingDate:'2026-01-01'});
      await save('tuition',{id:'tu_k',who:'child',person:'سارة',stage:'school',level:'الصف الخامس',institution:'مدرسة الرواد',year:'2026/2027',total:1200,installments:[{id:'i1',dueDate:addMonths(today(),1),amount:600},{id:'i2',dueDate:addMonths(today(),4),amount:600}],payments:[]});
      await save('recurring',{id:'rcr_e',name:'كهرباء البيت',billType:'electricity',variable:false,amount:22,frequency:'monthly',nextDate:today(),active:true});
      await save('tuition',{id:'tu_me',who:'self',person:'خالد',stage:'university',level:'ماجستير',institution:'الجامعة',year:'2026/2027',total:3000,installments:[],payments:[]})})()""")
    # إنشاء مصروف البيت من الواجهة
    await E("location.hash='#/household'"); await pc.wait_for_timeout(300); await pc.click('[data-act=hhNew]'); await pc.wait_for_timeout(200)
    await pc.fill('#hh_bud','300'); await pc.fill('#hh_holder','مريم'); await pc.fill('#hh_amt','300'); await pc.select_option('#hh_acc','acc_b'); await pc.click('[data-act=hhSave]'); await pc.wait_for_timeout(500)
    hh=await E("hhList()[0].id"); print('hh created', await E("(p=>[p.monthlyBudget,pcCalc(p).funded])(hhList()[0])"), 'bank', await E("accBalances()['acc_b']"))
    await E("closeModal();save('invoices',{id:'inv_admin_hh',vendorName:'لولو',category:'مقاضي وبقالة',date:today(),totalAmount:40,currency:S.settings.currency,exchangeRate:1,status:'paid',pettyCashId:hhList()[0].id,allocations:[],attachments:[],tags:[]})"); await sync(pc)
    print('admin cloud recs', len(M.recs)>20)
    # إضافة الزوجة بصلاحية العائلة
    await E("location.hash='#/settings'"); await pc.wait_for_timeout(1200); await pc.click('[data-act=newUser]'); await pc.wait_for_timeout(200)
    print('default role', await pc.input_value('#um_role'))
    await pc.fill('#um_name','مريم'); await pc.fill('#um_user','maryam'); await pc.fill('#um_pw','secret2'); await pc.fill('#um_pw2','secret2'); await pc.click('[data-act=userSave]'); await pc.wait_for_timeout(1200)
    w=next(u for u in M.users.values() if u['username']=='maryam'); print('wife perms', w['perms']['tpl'], w['perms']['scope'])
    print('member label', await E("$('#membersCard').innerText.includes('العائلة')"))
    await pc.click('[data-act=permEdit]'); await pc.wait_for_timeout(300); await pc.screenshot(path='f_perm.png'); await E("closeModal()")
    # هاتف الزوجة
    ph=await mk(True); P=ph.evaluate
    await ph.fill('#au_user','maryam'); await ph.fill('#au_pw','secret2'); await ph.click('[data-act=authLogin]'); await ph.wait_for_timeout(3500)
    print('wife data', await P("({inv:live('invoices').length,inv_ok:live('invoices').every(i=>i.pettyCashId||i.recurringId),projects:live('projects').length,debts:live('receivables').length,acc:live('accounts').length,tu:live('tuition').map(t=>t.person).join(','),pc:live('pettyCash').map(p=>p.name).join(','),rec:live('recurring').length})"))
    print('wife nav', await P("navList().filter(Array.isArray).map(x=>x[0]).join(',')"))
    await P("location.hash='#/debts'"); await ph.wait_for_timeout(300); print('debts route', await P("$('#view').innerText.includes('غير متاح')"))
    await P("location.hash='#/'"); await ph.wait_for_timeout(400)
    print('wife home', await P("$('#view').innerText.includes('مصروف البيت')"), 'tabs', await P("[getComputedStyle($('a[data-tab=inc]')).display,getComputedStyle($('a[data-tab=exp]')).display]"))
    await P("closeModal()"); await ph.wait_for_timeout(200)
    await ph.click('#view [data-act=hhAdd]'); await ph.wait_for_timeout(300); await ph.click('[data-act=hhCat][data-v="خضار وفواكه"]'); await ph.fill('#hh_amt','12.5'); await ph.fill('#hh_vendor','سوق الخضار'); await ph.click('[data-act=hhAddSave]'); await ph.wait_for_timeout(500)
    await ph.screenshot(path='f_wife_home.png')
    mine=await P("live('invoices').find(i=>i.vendorName==='سوق الخضار')"); print('wife expense', mine['_owner']==w['id'], mine['category'], mine['pettyCashId']==hh)
    # محاولات غير مسموحة من الواجهة
    print('wife delete admin', await P("(async()=>{const i=byId('invoices','inv_admin_hh');if(!i)return 'none';let m='';try{await softDelete('invoices',i.id,'x')}catch(e){m=e.message}return !!byId('invoices',i.id)&&m.includes('حذف')})()"))
    print('wife self tuition opts', await P("(()=>{studyModal(null);const o=$$('#st_who option').map(x=>x.value).join(',');closeModal();return o})()"))
    await P("location.hash='#/studyone/tu_k'"); await ph.wait_for_timeout(300); await P("closeModal()"); await ph.click('[data-act=stPay]'); await ph.wait_for_timeout(300); await ph.fill('#rp_amt','600'); await ph.click('[data-act=stPaySave]'); await ph.wait_for_timeout(500)
    await sync(ph); print('wife push denied?', 'none')
    await sync(pc)
    print('admin sees', await E("[!!live('invoices').find(i=>i.vendorName==='سوق الخضار'),stCalc(byId('tuition','tu_k')).paid,hhMonth(hhList()[0],today().slice(0,7)).spent]"), 'log', await E("S.syncLog.some(l=>l.type==='sync'&&(l.msg||l.detail||JSON.stringify(l)).includes('مصروف جديد'))"))
    await E("location.hash='#/household'"); await pc.wait_for_timeout(500); await pc.screenshot(path='f_household.png', full_page=True)
    # تغيير الصلاحية إلى «مشاهد فقط» ثم إعادتها
    await E("location.hash='#/settings'"); await pc.wait_for_timeout(1200); await pc.click('[data-act=permEdit]'); await pc.wait_for_timeout(200); await pc.click('[data-act=permTpl][data-v=viewer]'); await pc.wait_for_timeout(200); await pc.click('[data-act=permSave]'); await pc.wait_for_timeout(800)
    print('server perms', w['perms']['tpl'])
    await P("window._meAt=0;syncNow({silent:true})"); await ph.wait_for_timeout(5000)
    print('viewer data', await P("[USER.perms.tpl,live('receivables').length>0,live('projects').length>0]"), 'viewer write', await P("(async()=>{let m='';try{await commit('projects',{...live('projects')[0],name:'x'},'x')}catch(e){m=e.message}return live('projects')[0].name!=='x'&&m.includes('مشاهدة')})()"))
    await E("location.hash='#/settings'"); await pc.wait_for_timeout(1200); await pc.click('[data-act=permEdit]'); await pc.wait_for_timeout(200); await pc.click('[data-act=permTpl][data-v=family]'); await pc.wait_for_timeout(200); await pc.click('[data-act=permSave]'); await pc.wait_for_timeout(800)
    await P("window._meAt=0;syncNow({silent:true})"); await ph.wait_for_timeout(5000)
    print('back to family', await P("[USER.perms.tpl,live('receivables').length,live('projects').length,live('invoices').some(i=>i.vendorName==='سوق الخضار')]"))

    # ===== حالة المستخدم: كل الأقسام «مشاهدة» =====
    # أولاً: دفعة سُجّلت بصلاحية قديمة ثم قُلِّصت الصلاحية قبل رفعها
    await P("location.hash='#/bills'"); await ph.wait_for_timeout(800); await P("closeModal()")
    print('family can pay bill', await P("$$('#view [data-act=billPay]').length>0"))
    await P("S.settings.cloud.user=USER;window._lastClick=0"); await P("(async()=>{CS=true})()")
    await ph.click('#view [data-act=billPay]'); await ph.wait_for_timeout(500); await ph.click('[data-act=billPaySave]'); await ph.wait_for_timeout(500)
    print('paid locally', await P("live('invoices').some(i=>i.recurringId==='rcr_e'&&i.status==='paid')"))
    allview={'tpl':'family','custom':True,'c':{'txns':1,'rentals':1,'tuition':1,'vendors':1,'accounts':1,'invoices':1,'pettyCash':1,'recurring':1,'receivables':1},'scope':{'inv':['pettyCash','bills'],'accounts':[],'pettyCash':[hh]}}
    w['perms']=allview
    await P("CS=false;window._meAt=0;syncNow({silent:true})"); await ph.wait_for_timeout(5000)
    print('after reduce', await P("[USER.perms.c.recurring,live('invoices').some(i=>i.recurringId==='rcr_e'&&i.status==='paid')]"), 'server unpaid', not any(v['data'].get('recurringId')=='rcr_e' and v['data'].get('status')=='paid' for v in M.recs.values()))
    # ثانياً: الأزرار مخفية في كل الأقسام
    for h in ['#/bills','#/studyone/tu_k','#/household','#/']:
      await P(f"location.hash='{h}'"); await ph.wait_for_timeout(600)
    print('buttons hidden', await P("(async()=>{const o={};for(const h of ['#/bills','#/studyone/tu_k','#/household','#/','#/archive']){location.hash=h;await new Promise(r=>setTimeout(r,500));o[h]=$$('#view [data-act=billPay],#view [data-act=stPay],#view [data-act=hhAdd],#view [data-act=open][data-h^=\"#/invform\"]').length}o.fab=$('#fab').hidden;o.mic=!$('#micBtn')||getComputedStyle($('#micBtn')).display==='none';return JSON.stringify(o)})()"))
    await P("location.hash='#/bills'"); await ph.wait_for_timeout(600); await ph.screenshot(path='f_view_bills.png')
    # ثالثاً: محاولة مباشرة تُرفض برسالة واضحة دون نجاح وهمي
    print('direct attempt', await P("(async()=>{window._lastClick=Date.now();try{const inv=live('invoices').find(i=>i.recurringId==='rcr_e');await save('invoices',{...inv,status:'paid'});return 'saved'}catch(e){return e.message}})()"))
    print('invform route', await P("(async()=>{location.hash='#/invform/new';await new Promise(r=>setTimeout(r,500));return $('#view').innerText.includes('غير متاح')})()"))

    # ===== «متابعة ومصروف البيت»: مشاهدة فقط + إدارة مصروف البيت =====
    await E("location.hash='#/settings'"); await pc.wait_for_timeout(1200); await pc.click('[data-act=permEdit]'); await pc.wait_for_timeout(200)
    await pc.click('[data-act=permTpl][data-v=household]'); await pc.wait_for_timeout(200)
    print('hh tpl levels', await E("[$('#pm_c_invoices').value,$('#pm_c_recurring').value,$('#pm_c_tuition').value,$('#pm_c_pettyCash').value]"))
    await pc.screenshot(path='f_perm_hh.png'); await pc.click('[data-act=permSave]'); await pc.wait_for_timeout(800)
    print('server tpl', w['perms']['tpl'], w['perms']['c'].get('invoices'), w['perms']['c'].get('pettyCash'))
    await P("closeModal();window._meAt=0;syncNow({silent:true})"); await ph.wait_for_timeout(5000)
    await P("location.hash='#/household'"); await ph.wait_for_timeout(700); await P("closeModal()")
    print('hh page', await P("[$$('#view [data-act=hhAdd]').length>0,$$('#view [data-act=topup]').length,!!$('#fab')&&getComputedStyle($('#fab')).display!=='none'&&!$('#fab').hidden]"))
    await ph.click('#view [data-act=hhAdd]'); await ph.wait_for_timeout(300); await ph.click('[data-act=hhCat][data-v="لحوم وأسماك"]'); await ph.fill('#hh_amt','18'); await ph.fill('#hh_vendor','ملحمة الخير'); await ph.click('[data-act=hhAddSave]'); await ph.wait_for_timeout(600)
    print('added hh', await P("!!live('invoices').find(i=>i.vendorName==='ملحمة الخير')"))
    print('edit buttons', await P("[!!$('#view [data-act=hhExpEdit]'),$$('#view [data-act=hhExpEdit]').length]"))
    mid=await P("live('invoices').find(i=>i.vendorName==='ملحمة الخير').id")
    await ph.click(f'#view [data-act=hhExpEdit][data-inv="{mid}"]'); await ph.wait_for_timeout(300); await ph.fill('#hh_amt','19.5'); await ph.click('[data-act=hhAddSave]'); await ph.wait_for_timeout(600)
    print('edited own', await P(f"byId('invoices','{mid}').totalAmount"))
    print('no edit on admin', await P("!$('#view [data-act=hhExpEdit][data-inv=inv_admin_hh]')"))
    print('direct edit admin', await P("(async()=>{window._lastClick=Date.now();try{await save('invoices',{...byId('invoices','inv_admin_hh'),totalAmount:1});return 'saved'}catch(e){return e.message.slice(0,22)}})()"))
    print('general invoice', await P("(async()=>{window._lastClick=Date.now();try{await save('invoices',{id:'gx',vendorName:'x',totalAmount:5,date:today(),allocations:[]});return 'saved'}catch(e){return e.message.slice(0,22)}})()"))
    print('invform', await P("(async()=>{location.hash='#/invform/new';await new Promise(r=>setTimeout(r,500));return $('#view').innerText.includes('غير متاح')})()"))
    print('bill pay', await P("(async()=>{location.hash='#/bills';await new Promise(r=>setTimeout(r,600));return $$('#view [data-act=billPay]').length})()"))
    await P("location.hash='#/household'"); await ph.wait_for_timeout(500)
    await ph.click(f'#view [data-act=hhExpDel][data-inv="{mid}"]'); await ph.wait_for_timeout(300); await ph.click('#askOk'); await ph.wait_for_timeout(500)
    print('deleted own', await P(f"!byId('invoices','{mid}')"))
    await ph.click('#view [data-act=hhAdd]'); await ph.wait_for_timeout(300); await ph.fill('#hh_amt','7'); await ph.fill('#hh_vendor','مخبز'); await ph.click('[data-act=hhAddSave]'); await ph.wait_for_timeout(500)
    await sync(ph); await sync(pc)
    print('admin got', await E("[!!live('invoices').find(i=>i.vendorName==='مخبز'),!live('invoices').some(i=>i.vendorName==='ملحمة الخير'),byId('invoices','inv_admin_hh').totalAmount]"))
    await ph.screenshot(path='f_hh_wife.png')
    print('ERR',errs); await b.close()
asyncio.run(main())

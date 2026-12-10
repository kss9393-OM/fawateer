import os
HERE=os.path.dirname(os.path.abspath(__file__))
import asyncio,json
from playwright.async_api import async_playwright
from mockcloud import M,route
URL='file://'+os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','web','dist','index.html'))
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); errs=[]
    async def mk(mobile):
      ctx=await b.new_context(viewport={'width':400 if mobile else 1200,'height':860}); pg=await ctx.new_page()
      await pg.route('https://tcwurdqdgqjohelgpvtp.supabase.co/**',route)
      if mobile: await pg.add_init_script("window.Capacitor={isNativePlatform:()=>true,Plugins:{}}")
      pg.on('pageerror',lambda e:errs.append(('PH' if mobile else 'PC')+' '+str(e)))
      await pg.goto(URL); await pg.wait_for_timeout(500); await pg.evaluate("$('#inSkip')&&$('#inSkip').click()"); await pg.wait_for_timeout(600); return pg
    pc=await mk(False)
    await pc.screenshot(path='c_login.png')
    await pc.click('[data-act=authMode][data-m=signup]'); await pc.wait_for_timeout(200)
    await pc.fill('#au_name','خالد السالمي'); await pc.fill('#au_ws','مشاريع العائلة'); await pc.fill('#au_user','Khaled'); await pc.fill('#au_pw','secret1'); await pc.fill('#au_pw2','secret1')
    await pc.click('[data-act=authCreate]'); await pc.wait_for_timeout(1500)
    print('PC user:', await pc.evaluate('USER&&USER.username+" / "+USER.wsName'))
    await pc.click('[data-act=demo]'); await pc.wait_for_timeout(6000)
    print('cloud records after PC sync:', len(M.recs), '| PC dirty:', await pc.evaluate('dirtyCount()'))
    # PC adds invoice with image
    await pc.evaluate("location.hash='#/invform/new'"); await pc.wait_for_timeout(300)
    await pc.set_input_files('input[data-imgin][multiple]',os.path.join(HERE,'receipt.jpg')); await pc.wait_for_timeout(1200)
    await pc.fill('[data-f=totalAmount]','55'); await pc.fill('[data-f=vendorName]','مكتبة الصفا'); await pc.click('[data-act=saveInv]'); await pc.wait_for_function("location.hash.startsWith('#/inv/')"); await pc.wait_for_timeout(4500)
    print('cloud images:', len(M.imgs))
    # phone: grant QR from PC
    await pc.evaluate("location.hash='#/devices'"); await pc.wait_for_timeout(300); await pc.screenshot(path='c_devices.png')
    await pc.click('[data-act=grantQR]'); await pc.wait_for_timeout(800)
    gq=[ (k,v) for k,v in M.qr.items() if v['kind']=='grant'][-1]
    ph=await mk(True); await ph.screenshot(path='c_ph_login.png')
    # simulate scan result
    await ph.evaluate("window.scanQR=async()=>"+json.dumps(json.dumps({'a':'fw','t':'cgrant','i':gq[0],'s':gq[1]['sec']})))
    await ph.click('[data-act=authScan]'); await ph.wait_for_timeout(6000)
    print('PHONE user:', await ph.evaluate('USER&&USER.username'), '| phone invoices:', await ph.evaluate("live('invoices').length"), '| phone has image:', await ph.evaluate("(async()=>{const i=live('invoices').find(x=>x.vendorName==='مكتبة الصفا');return !!(i&&await getImage(i.attachments[0].fileName))})()"))
    # phone edits & deletes -> PC
    await ph.evaluate("(async()=>{const i=live('invoices').find(x=>x.vendorName==='مكتبة الصفا');await save('invoices',{...i,notes:'من الهاتف'});await softDelete('invoices',live('invoices').find(x=>x.vendorName==='بقالة الموقع').id,'x')})()")
    await ph.wait_for_timeout(5000); await pc.evaluate("syncNow({silent:true}).then(()=>0)"); await pc.wait_for_timeout(3000)
    print('PC sees phone edit:', await pc.evaluate("live('invoices').find(x=>x.vendorName==='مكتبة الصفا').notes"), '| delete propagated:', not await pc.evaluate("live('invoices').some(x=>x.vendorName==='بقالة الموقع')"))
    # PC login via phone approve (creq)
    await pc.evaluate("closeModal();(async()=>{S.settings.cloud=null;await saveSettings();USER=null;ensureLogin().then(()=>render())})();0"); await pc.wait_for_timeout(500)
    await pc.click('[data-act=authQR]'); await pc.wait_for_timeout(1200); await pc.screenshot(path='c_pc_qr.png')
    lq=[k for k,v in M.qr.items() if v['kind']=='login'][-1]
    await ph.evaluate("window.scanQR=async()=>"+json.dumps(json.dumps({'a':'fw','t':'creq','i':lq})))
    await ph.evaluate("closeModal();location.hash='#/devices'"); await ph.wait_for_timeout(500); print('PH DBG', await ph.locator('[data-act=scanQR]').count(), await ph.evaluate("PLAT+' '+[...document.querySelectorAll('[data-act=scanQR]')].map(e=>e.getBoundingClientRect().top+','+getComputedStyle(e).display).join(';')+' modal:'+$('#modal').className+' toast:'+$('#toast').className")); await ph.click('[data-act=scanQR]'); await ph.wait_for_timeout(500); await ph.click('#askOk'); await ph.wait_for_timeout(4000)
    print('PC re-logged via phone:', await pc.evaluate('USER&&USER.username'), '| auth hidden:', not await pc.is_visible('#auth'))
    # offline behavior: phone offline edit queued
    await ph.context.set_offline(True); await ph.evaluate("(async()=>{const i=live('invoices')[0];await save('invoices',{...i,notes:'أوفلاين'})})()"); await ph.wait_for_timeout(3500)
    await ph.evaluate("location.hash='#/'"); await ph.wait_for_timeout(400); print('offline pill:', await ph.inner_text('.statusline'))
    await ph.context.set_offline(False); await ph.evaluate("window.dispatchEvent(new Event('online'))"); await ph.wait_for_timeout(4000)
    print('after online dirty:', await ph.evaluate('dirtyCount()'))
    # members
    await pc.evaluate("location.hash='#/settings'"); await pc.wait_for_timeout(1500); print('members card:', (await pc.inner_text('#membersCard'))[:80].replace('\n',' | '))
    # bad login
    await ph.evaluate("(async()=>{S.settings.cloud=null;await saveSettings();USER=null;ensureLogin().then(()=>render())})();0"); await ph.wait_for_timeout(400)
    await ph.fill('#au_user','khaled'); await ph.fill('#au_pw','nope'); await ph.click('[data-act=authLogin]'); await ph.wait_for_timeout(800); print('bad login msg:', await ph.inner_text('#au_err'))
    await ph.fill('#au_pw','secret1'); await ph.click('[data-act=authLogin]'); await ph.wait_for_timeout(1500); print('phone pw login:', await ph.evaluate('USER&&USER.username'))
    print('ERR', errs)
asyncio.run(main())

import os
HERE=os.path.dirname(os.path.abspath(__file__))
import asyncio
from playwright.async_api import async_playwright
from mockcloud import route
URL='file://'+os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','web','dist','index.html'))
BIO="""window.BIOCALLS=0;window.BIOFAIL=false;window.Capacitor={isNativePlatform:()=>true,Plugins:{BiometricAuthNative:{checkBiometry:async()=>({isAvailable:true,deviceIsSecure:true,biometryType:3}),internalAuthenticate:async o=>{BIOCALLS++;window.LASTOPT=o;await new Promise(r=>setTimeout(r,150));if(BIOFAIL)throw {code:'userCancel',message:'x'}}}}}"""
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); errs=[]
    ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2)
    pg=await ctx.new_page(); await pg.route('https://tcwurdqdgqjohelgpvtp.supabase.co/**',route); await pg.add_init_script(BIO); pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.goto(URL); await pg.wait_for_timeout(700)
    print('intro open',await pg.evaluate("$('#welcome').className"))
    await pg.screenshot(path='bio_intro1.png')
    for k in range(2): await pg.click('#inNext'); await pg.wait_for_timeout(400)
    await pg.screenshot(path='bio_intro3.png')
    # سحب للانتقال
    await pg.evaluate("""(()=>{const v=$('.in-view');const t=(x)=>[{clientX:x}];v.dispatchEvent(Object.assign(new Event('touchstart'),{touches:t(100)}));v.dispatchEvent(Object.assign(new Event('touchend'),{changedTouches:t(220)}))})()""")
    await pg.wait_for_timeout(450); await pg.screenshot(path='bio_intro4.png')
    await pg.click('#inBio'); await pg.wait_for_timeout(600)
    print('after enable',await pg.evaluate("[S.settings.bioLock,S.settings.welcomeSeen,$('#auth').classList.contains('open'),BIOCALLS]"),await pg.evaluate("LASTOPT"))
    await pg.click('[data-act=authMode][data-m=signup]'); await pg.fill('#au_name','خالد البلوشي'); await pg.fill('#au_ws','مشاريع'); await pg.fill('#au_user','kbio1'); await pg.fill('#au_pw','secret1'); await pg.fill('#au_pw2','secret1')
    await pg.click('[data-act=authCreate]'); await pg.wait_for_timeout(1500)
    print('logged in, welcome open?',await pg.evaluate("$('#welcome').classList.contains('open')"),'calls',await pg.evaluate("BIOCALLS"))
    await pg.evaluate("closeModal()")
    # إعادة التشغيل
    await pg.reload(); await pg.wait_for_timeout(250); await pg.screenshot(path='bio_lock.png')
    print('lock shown',await pg.evaluate("[$('#welcome').className,$('.wl-hi')&&$('.wl-hi').innerText]"))
    await pg.wait_for_timeout(900); print('after auto bio',await pg.evaluate("[$('#welcome').classList.contains('open'),BIOCALLS,!!$('#view').innerText.length]"))
    await pg.evaluate("closeModal()")
    # فشل ثم نجاح، عبر الخروج من التطبيق أكثر من دقيقة
    await pg.evaluate("BIOFAIL=true;BIO_OK_AT=0;hiddenAt=Date.now()-70000;Object.defineProperty(document,'hidden',{configurable:true,get:()=>false});document.dispatchEvent(new Event('visibilitychange'))")
    await pg.wait_for_timeout(900); print('fail hint',await pg.evaluate("[$('#welcome').classList.contains('open'),$('#wlHint').innerText]")); await pg.screenshot(path='bio_fail.png')
    await pg.evaluate("BIOFAIL=false"); await pg.click('#wlBio'); await pg.wait_for_timeout(500)
    print('unlocked',await pg.evaluate("$('#welcome').classList.contains('open')"))
    # الإعدادات
    await pg.evaluate("location.hash='#/settings'"); await pg.wait_for_timeout(500)
    await pg.locator('text=الدخول بالبصمة أو الوجه').scroll_into_view_if_needed(); await pg.screenshot(path='bio_settings.png')
    await pg.evaluate('closeModal()');  await pg.click('[data-act=bioToggle]'); await pg.wait_for_timeout(300); await pg.click('#askOk'); await pg.wait_for_timeout(300); print('off',await pg.evaluate("S.settings.bioLock"))
    await pg.click('[data-act=bioToggle]'); await pg.wait_for_timeout(500); print('on',await pg.evaluate("S.settings.bioLock"))
    # جولة تعريفية من المزيد
    await pg.evaluate("location.hash='#/more'"); await pg.wait_for_timeout(400); await pg.evaluate('closeModal()'); await pg.click('[data-act=showIntro]'); await pg.wait_for_timeout(300); print('intro again',await pg.evaluate("$('#welcome').className")); await pg.click('#inSkip')
    await pg.evaluate("S.settings.theme='dark';applyTheme()"); await pg.reload(); await pg.wait_for_timeout(250); await pg.screenshot(path='bio_lock_dark.png')
    print('ERR',errs); await b.close()
    # هاتف بالتطبيق القديم (بلا إضافة البصمة)
    b=await p.chromium.launch(); errs=[]; ctx=await b.new_context(viewport={'width':390,'height':844}); pg=await ctx.new_page(); await pg.route('https://tcwurdqdgqjohelgpvtp.supabase.co/**',route)
    await pg.add_init_script("window.Capacitor={isNativePlatform:()=>true,Plugins:{}}"); pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.goto(URL); await pg.wait_for_timeout(600); await pg.click('#inNext'); await pg.click('#inNext'); await pg.click('#inNext'); await pg.wait_for_timeout(400)
    print('old apk last',await pg.evaluate("$('#inAct').innerText")); await pg.click('#inDone'); await pg.wait_for_timeout(300); print('auth',await pg.evaluate("$('#auth').classList.contains('open')"))
    print('ERR old',errs); await b.close()
    # وندوز: لا شرائح
    b=await p.chromium.launch(); errs=[]; ctx=await b.new_context(viewport={'width':1366,'height':800}); pg=await ctx.new_page(); await pg.route('https://tcwurdqdgqjohelgpvtp.supabase.co/**',route)
    await pg.add_init_script("window.fawateerDesktop={netInfo:async()=>({}),onApi:()=>{},appReady:()=>{},updCheck:async()=>({})}"); pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.goto(URL); await pg.wait_for_timeout(600); print('desk welcome',await pg.evaluate("$('#welcome').className"),'auth',await pg.evaluate("$('#auth').classList.contains('open')")); print('ERR desk',errs); await b.close()
asyncio.run(main())

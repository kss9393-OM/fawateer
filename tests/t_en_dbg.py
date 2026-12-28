import sys,os;HERE0='/home/claude/fawateer/tests';sys.path.insert(0,HERE0);__file__=os.path.join(HERE0,'t_v17a.py')
exec(open(os.path.join(HERE0,'t_v17a.py'),encoding='utf8').read().split('async def main():')[0])
async def main():
  async with async_playwright() as p:
    b,pg,errs=await setup(p,False,'a')
    E=lambda js: pg.evaluate(js)
    print('before', await E("[IS_EN,live('projects').length]"))
    await E("localStorage.setItem('fw_lang','en')"); await pg.reload(); await pg.wait_for_timeout(3000)
    print('lang', await E("[document.documentElement.lang,IS_EN,TRC.size]"))
    pg.on('console',lambda m: print('CONSOLE',m.text[:300],flush=True) if 'i18n' in m.text else None)
    cdp=await pg.context.new_cdp_session(pg); await cdp.send('Debugger.enable')
    frames=[]
    cdp.on('Debugger.paused',lambda ev: frames.append([(f['functionName'],f['location']['lineNumber'],f['location']['columnNumber']) for f in ev['callFrames'][:12]]))
    await pg.evaluate("setTimeout(()=>{location.hash='#/analytics'},50)")
    await pg.wait_for_timeout(3000)
    await cdp.send('Debugger.pause'); await pg.wait_for_timeout(1000)
    print('STACK',frames[:1],flush=True)
    for _ in range(3):
      await cdp.send('Debugger.resume'); await pg.wait_for_timeout(300); await cdp.send('Debugger.pause'); await pg.wait_for_timeout(500)
    for f in frames[1:4]: print('STACK',f,flush=True)
    await cdp.send('Debugger.resume')
    pass
    print(errs[:3]); await b.close()
asyncio.run(main())

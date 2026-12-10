import os
HERE=os.path.dirname(os.path.abspath(__file__))
import asyncio
from playwright.async_api import async_playwright
from mockcloud import route
URL='file://'+os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','web','dist','index.html'))
async def m():
  async with async_playwright() as p:
    b=await p.chromium.launch();ctx=await b.new_context();pg=await ctx.new_page();await pg.route('https://tcwurdqdgqjohelgpvtp.supabase.co/**',route)
    await pg.goto('file://'+os.path.join(HERE,os.path.join(HERE,'receipt.jpg')))
    await pg.goto(URL);await pg.wait_for_timeout(300)
    # إنشاء قاعدة v3 بالمخازن القديمة قبل تشغيل الإصدار الجديد: نحذف ونعيد بناءها
    await pg.evaluate("""new Promise(r=>{db&&db.close();const d=indexedDB.deleteDatabase('fawateer_db');d.onsuccess=d.onerror=d.onblocked=()=>{const o=indexedDB.open('fawateer_db',3);o.onupgradeneeded=()=>{const x=o.result;for(const s of ['projects','budgetItems','vendors','invoices','receivables','pettyCash','users','images','tombstones','syncLog','meta'])x.createObjectStore(s,{keyPath:s==='images'?'fileName':s==='meta'?'key':'id'});x.transaction?0:0};o.onsuccess=()=>{const x=o.result;const t=x.transaction('invoices','readwrite');t.objectStore('invoices').put({id:'inv_old',vendorName:'قديم',totalAmount:5,date:'2026-01-01',deletedAt:null,updatedAt:'2026-01-01T00:00:00Z',allocations:[]});t.oncomplete=()=>{x.close();r(1)}}}})""")
    await pg.reload();await pg.wait_for_timeout(1000)
    print(await pg.evaluate("[db&&db.version,[...db.objectStoreNames].includes('recurring'),S.invoices.map(i=>i.id)]"))
    await b.close()
asyncio.run(m())

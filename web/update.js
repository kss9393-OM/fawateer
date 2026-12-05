/* ================= التحديثات داخل التطبيق ================= */
const APP_BUILD=Number('__BUILD__')||0;
const UPD_FEED='https://raw.githubusercontent.com/kss9393-OM/fawateer-updates/main/';
let UPD=null;
function cmpVer(a,b){const x=String(a||'0').split('.').map(Number),y=String(b||'0').split('.').map(Number);for(let i=0;i<3;i++){if((x[i]||0)!==(y[i]||0))return(x[i]||0)-(y[i]||0)}return 0}
async function shellInfo(){if(PLAT==='desktop')return{version:NET?.version||'0',label:'برنامج وندوز '+(NET?.version||'')};
 if(PLAT==='mobile'){try{const i=await CAP('App').getInfo();return{version:i.version,build:+i.build,label:'تطبيق أندرويد '+i.version}}catch(_){return{version:'0',build:0,label:'تطبيق أندرويد'}}}return{version:'0',label:'متصفح'}}
async function fetchFeed(){if(PLAT==='desktop')return window.fawateerDesktop.updCheck(UPD_FEED+'latest.json');
 const r=await fetch(UPD_FEED+'latest.json?t='+Date.now(),{cache:'no-store'});if(!r.ok)throw new Error('تعذّر الوصول إلى خادم التحديثات ('+r.status+')');return r.json()}
async function checkUpdates({silent=false}={}){if(PLAT==='browser'){if(!silent)toast('التحديث التلقائي متاح في برنامج وندوز وتطبيق أندرويد');return null}
 try{if(!silent)toast('جارٍ البحث عن تحديث…');const f=await fetchFeed(),sh=await shellInfo();
  const shellNew=PLAT==='desktop'?cmpVer(f.desktop?.version,sh.version)>0:num(f.android?.versionCode)>num(sh.build);
  const webNew=num(f.web)>APP_BUILD;UPD={f,sh,shellNew,webNew,at:nowISO()};S.settings.lastUpdCheck=today();await saveSettings();
  if(webNew||shellNew)updateModal();else if(!silent)toast('✅ لديك أحدث إصدار');if(USER)rerender();return UPD}
 catch(e){if(!silent)toast('⚠️ '+(navigator.onLine===false?'لا يوجد اتصال بالإنترنت':e.message));return null}}
function updateModal(){if(!UPD)return;const {f,shellNew,webNew}=UPD;
 openModal(`<h3>⬆️ يتوفر تحديث جديد</h3><div class="small muted">الإصدار ${esc(f.version||'')} · بناء ${num(f.web)} · ${esc(String(f.date||'').slice(0,10))}</div>
 ${f.notes?`<div class="hint info" style="margin-top:10px;white-space:pre-line">${esc(f.notes)}</div>`:''}
 ${webNew&&!shellNew?`<p class="small">تحديث سريع للواجهة والمزايا (نحو 1 ميغابايت). يُطبَّق فوراً دون إعادة تثبيت، وتبقى بياناتك كما هي.</p><div class="btns"><button class="btn pri" data-act="updWeb">تحديث الآن</button><button class="btn" data-act="close">لاحقاً</button></div>`:''}
 ${shellNew?`<p class="small">${PLAT==='desktop'?'هذا التحديث يشمل البرنامج نفسه، فسيُنزَّل المثبّت ويُشغَّل تلقائياً، وتبقى بياناتك محفوظة.':'هذا التحديث يشمل التطبيق نفسه. نزّل الملف وثبّته فوق النسخة الحالية، وتبقى بياناتك محفوظة.'}</p>
  <div id="updProg" class="small" style="color:var(--pri)"></div><div class="btns">${PLAT==='desktop'?'<button class="btn pri" data-act="updShell">تنزيل وتثبيت التحديث</button>':`<a class="btn pri" href="${esc(f.android?.url||'#')}" target="_blank" rel="noopener">⬇️ تنزيل التطبيق الجديد</a>`}${webNew?'<button class="btn" data-act="updWeb">تحديث الواجهة فقط الآن</button>':''}<button class="btn" data-act="close">لاحقاً</button></div>`:''}`)}
async function mobileApplyHtml(html,build){if(!html.includes('FAWATEER_APP')||html.length<100000)throw new Error('ملف التحديث غير صالح');
 const Fs=CAP('Filesystem'),WV=CAP('WebView');if(!html.includes('src="capacitor.js"'))html=html.replace('<body>','<body>\n<script src="capacitor.js"></script>');
 const capjs=await (await fetch('/capacitor.js')).text();const dir=`ota/${build}`;
 await Fs.writeFile({path:dir+'/index.html',data:html,directory:'DATA',encoding:'utf8',recursive:true});
 await Fs.writeFile({path:dir+'/capacitor.js',data:capjs,directory:'DATA',encoding:'utf8',recursive:true});
 const {uri}=await Fs.getUri({path:dir,directory:'DATA'});S.settings.otaPending=build;await saveSettings();
 toast('✅ جارٍ تشغيل الإصدار الجديد…');setTimeout(()=>WV.setServerBasePath({path:decodeURIComponent(uri.replace(/^file:\/\//,''))}),400)}
async function applyWebUpdate(){try{toast('جارٍ تنزيل التحديث…');const b=num(UPD.f.web);
 if(PLAT==='desktop')await window.fawateerDesktop.updWeb({url:UPD_FEED+'app.html',build:b});
 else{const r=await fetch(UPD_FEED+'app.html?t='+Date.now(),{cache:'no-store'});if(!r.ok)throw new Error('تعذّر تنزيل التحديث');await mobileApplyHtml(await r.text(),b)}}
 catch(e){toast('⚠️ '+e.message)}}
async function applyShellUpdate(){try{const url=UPD.f.desktop?.url;if(!url)throw new Error('لا يوجد رابط للتحديث');$('#updProg').textContent='جارٍ تنزيل المثبّت…';
 window.fawateerDesktop.onUpdProgress(p=>{const el=$('#updProg');if(el)el.textContent=`جارٍ التنزيل ${Math.round(p*100)}%`});await window.fawateerDesktop.updShell({url})}
 catch(e){toast('⚠️ '+e.message);const el=$('#updProg');if(el)el.textContent=''}}
/* الهاتف يأخذ تحديث الواجهة من الكمبيوتر أثناء المزامنة (دون إنترنت) */
async function offerPcUpdate(host,pr,pcBuild){if(PLAT!=='mobile'||!(pcBuild>APP_BUILD))return;
 if(!await ask(`يوجد إصدار أحدث من التطبيق في الكمبيوتر (بناء ${pcBuild}، والحالي ${APP_BUILD}). تحديث الهاتف منه الآن؟`,{ok:'تحديث'}))return;
 try{toast('جارٍ نقل التحديث من الكمبيوتر…');const j=await apiFetch(host,pr.port,'/api/app',{token:pr.token,timeout:60000});await mobileApplyHtml(j.html,j.build)}catch(e){toast('⚠️ '+e.message)}}
async function otaBoot(){if(PLAT!=='mobile')return;const Fs=CAP('Filesystem'),WV=CAP('WebView');
 try{if(S.settings.otaPending&&S.settings.otaPending===APP_BUILD){await WV.persistServerBasePath();S.settings.otaPending=0;await saveSettings();setTimeout(()=>toast(`✅ تم التحديث إلى بناء ${APP_BUILD}`),1500)}
  const cur=(await WV.getServerBasePath()).path||'';const ls=await Fs.readdir({path:'ota',directory:'DATA'}).catch(()=>null);
  for(const f of ls?.files||[]){const n=f.name||f;if(!cur.endsWith('/ota/'+n))await Fs.rmdir({path:'ota/'+n,directory:'DATA',recursive:true}).catch(()=>{})}}catch(e){console.warn(e)}}
function updatesCard(){const has=UPD&&(UPD.webNew||UPD.shellNew);return `<div class="card"><h3>🔄 التحديثات</h3>
 <div class="small muted" id="verInfo">بناء الواجهة ${APP_BUILD} · ${PLAT==='desktop'?'برنامج وندوز '+esc(NET?.version||''):PLAT==='mobile'?'تطبيق أندرويد':'متصفح'}${S.settings.lastUpdCheck?' · آخر بحث '+esc(S.settings.lastUpdCheck):''}</div>
 ${has?`<div class="hint info" style="margin-top:8px">⬆️ يتوفر تحديث (بناء ${num(UPD.f.web)})</div>`:''}
 <div class="btns">${has?'<button class="btn pri" data-act="updModal">عرض التحديث</button>':''}<button class="btn" data-act="updCheck">البحث عن تحديث</button></div>
 <label class="chk"><input type="checkbox" id="autoUpd" ${S.settings.autoUpdate!==false?'checked':''}> البحث عن التحديثات تلقائياً عند فتح البرنامج (مرة يومياً)</label>
 ${PLAT==='mobile'?'<div class="small muted">ويأخذ الهاتف التحديث من الكمبيوتر أيضاً أثناء المزامنة بالكيبل، حتى دون إنترنت.</div>':''}</div>`}

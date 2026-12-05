/* ================= المنصّة والحسابات والربط بالباركود والمزامنة ================= */
const PLAT=window.fawateerDesktop?'desktop':(window.Capacitor&&window.Capacitor.isNativePlatform&&window.Capacitor.isNativePlatform())?'mobile':'browser';
const _plug={};const CAP=n=>{if(_plug[n])return _plug[n];try{_plug[n]=window.capacitorExports?window.capacitorExports.registerPlugin(n):(window.Capacitor&&window.Capacitor.Plugins||{})[n]}catch(_){}return _plug[n]};
const SYNC_PORT=47821;let USER=null,NET=null,SYNCING=false;
const rnd=n=>{const a=new Uint8Array(n);crypto.getRandomValues(a);return[...a].map(x=>x.toString(16).padStart(2,'0')).join('')};
const blobToB64=b=>new Promise((res,rej)=>{const r=new FileReader();r.onload=()=>res(String(r.result).split(',')[1]||'');r.onerror=rej;r.readAsDataURL(b)});
const b64ToBlob=(b64,type)=>{const s=atob(b64);const u=new Uint8Array(s.length);for(let i=0;i<s.length;i++)u[i]=s.charCodeAt(i);return new Blob([u],{type:type||'application/octet-stream'})};
async function pwHash(pw,salt){if(hasSubtle()){const km=await crypto.subtle.importKey('raw',new TextEncoder().encode(pw),'PBKDF2',false,['deriveBits']);
 const b=await crypto.subtle.deriveBits({name:'PBKDF2',salt:new TextEncoder().encode(salt),iterations:150000,hash:'SHA-256'},km,256);return[...new Uint8Array(b)].map(x=>x.toString(16).padStart(2,'0')).join('')}return sha256(salt+':'+pw)}
const findUser=u=>live('users').find(x=>norm(x.username)===norm(u));
const deviceId=()=>S.settings.deviceId||(S.settings.deviceId=uid('dev'));
const pcId=()=>S.settings.pcId||(S.settings.pcId=uid('pc'));
const pcName=()=>NET?.hostname||'الكمبيوتر';
function deviceName(){const m=navigator.userAgent.match(/Android [\d.]+; ([^;)]+)/);return m?m[1].replace(/ Build.*/,'').trim():(PLAT==='mobile'?'هاتف أندرويد':'متصفح')}
function fullData(){return{schemaVersion:'1.3',app:'fawateer',exportedAt:nowISO(),...Object.fromEntries(COLLS.map(c=>[c,S[c]]))}}
function normalizeData(data){data=data||{};for(const c of COLLS)data[c]=Array.isArray(data[c])?data[c].filter(r=>r&&r.id):[];
 for(const t of Array.isArray(data.tombstones)?data.tombstones:[])if(COLLS.includes(t.coll)&&!data[t.coll].some(x=>x.id===t.id))data[t.coll].push({id:t.id,deletedAt:t.deletedAt,updatedAt:t.deletedAt,purged:true});
 for(const c of COLLS)for(const r of data[c]){if(r.deletedAt===undefined)r.deletedAt=null;if(!r.updatedAt)r.updatedAt=r.deletedAt||r.createdAt||''}return data}
async function mergeData(data){let n=0,u=0,d=0;for(const c of COLLS)for(const r of data[c]){const l=byIdAny(c,r.id);
 if(!l){await save(c,{...r},{touch:false});if(!r.deletedAt)n++}else if((r.updatedAt||'')>(l.updatedAt||'')){await save(c,{...r},{touch:false});if(r.deletedAt&&!l.deletedAt)d++;else u++}}return{n,u,d}}
function qrSVG(text){qrcode.stringToBytes=qrcode.stringToBytesFuncs['UTF-8'];const q=qrcode(0,'M');q.addData(text,'Byte');q.make();return q.createSvgTag({cellSize:6,margin:3,scalable:true})}
const netIps=()=>(NET?.ips||[]).map(x=>x.address);

/* ---------- شاشة الدخول ---------- */
function authShell(inner){const el=$('#auth');el.innerHTML=`<div class="authcard"><div class="authlogo">🧾</div><h2>فواتيري</h2>${inner}</div>`;el.classList.add('open');
 el.querySelectorAll('input').forEach(i=>i.addEventListener('keydown',e=>{if(e.key==='Enter'){const b=el.querySelector('.btn.pri[data-act]');if(b)b.click()}}))}
function ensureLogin(){return new Promise(res=>{window._authDone=u=>{USER=u;$('#auth').classList.remove('open');$('#auth').innerHTML='';SRV.loginNonce=null;clearInterval(window._lqTimer);window._authDone=null;res(u)};
 const rem=S.settings.rememberUserId&&byId('users',S.settings.rememberUserId);if(rem){window._authDone(rem);return}
 authView(live('users').length?'login':'setup')})}
function authView(mode){
 if(mode==='setup')authShell(`<p class="asub">أنشئ الحساب الرئيسي لحماية بياناتك. ستستخدم الحساب نفسه في الكمبيوتر والهاتف بعد الربط.</p>
  ${PLAT==='mobile'?`<button class="btn pri block" data-act="authScan">📷 ربط بالكمبيوتر بالباركود (موصى به)</button><div class="aor">أو أنشئ حساباً جديداً على الهاتف</div>`:''}
  <label class="f"><span>الاسم</span><input id="au_name" autocomplete="name"></label>
  <label class="f"><span>اسم المستخدم</span><input id="au_user" autocapitalize="off" autocomplete="username" dir="ltr"></label>
  <label class="f"><span>كلمة المرور (6 أحرف على الأقل)</span><input id="au_pw" type="password" dir="ltr" autocomplete="new-password"></label>
  <label class="f"><span>تأكيد كلمة المرور</span><input id="au_pw2" type="password" dir="ltr" autocomplete="new-password"></label>
  <button class="btn ${PLAT==='mobile'?'':'pri'} block" data-act="authCreate">إنشاء الحساب والدخول</button><div class="aerr" id="au_err"></div>`);
 else authShell(`<p class="asub">سجّل الدخول للمتابعة</p>
  <label class="f"><span>اسم المستخدم</span><input id="au_user" autocapitalize="off" autocomplete="username" dir="ltr"></label>
  <label class="f"><span>كلمة المرور</span><input id="au_pw" type="password" dir="ltr" autocomplete="current-password"></label>
  <label class="chk"><input type="checkbox" id="au_rem" checked> تذكرني على هذا الجهاز</label>
  <button class="btn pri block" data-act="authLogin">دخول</button><div class="aerr" id="au_err"></div>
  ${PLAT==='desktop'?`<div class="aor">أو</div><button class="btn block" data-act="authQR">📱 الدخول بباركود من الهاتف</button><div id="loginQR"></div>`:PLAT==='mobile'?`<div class="aor">أو</div><button class="btn block" data-act="authScan">📷 الدخول بمسح باركود الكمبيوتر</button>`:''}`);
 setTimeout(()=>$('#au_name,#au_user')?.focus(),80)}
async function authCreate(){const name=$('#au_name').value.trim(),un=$('#au_user').value.trim(),pw=$('#au_pw').value,pw2=$('#au_pw2').value;const er=m=>$('#au_err').textContent=m;
 if(!name||!un)return er('أدخل الاسم واسم المستخدم');if(!/^[\w.@-]{3,32}$/.test(un))return er('اسم المستخدم: 3 أحرف لاتينية أو أرقام على الأقل');if(pw.length<6)return er('كلمة المرور قصيرة');if(pw!==pw2)return er('كلمتا المرور غير متطابقتين');if(findUser(un))return er('اسم المستخدم موجود');
 const salt=rnd(16);const u={id:uid('user'),username:un,displayName:name,salt,hash:await pwHash(pw,salt),role:live('users').length?'user':'admin'};await save('users',u);
 S.settings.rememberUserId=u.id;await saveSettings();window._authDone?window._authDone(u):null}
async function authLogin(){const u=findUser($('#au_user').value.trim());const pw=$('#au_pw').value;const er=m=>{$('#au_err').textContent=m;$('#au_pw').value=''};
 if(!u||await pwHash(pw,u.salt)!==u.hash)return er('اسم المستخدم أو كلمة المرور غير صحيحة');S.settings.rememberUserId=$('#au_rem').checked?u.id:'';await saveSettings();window._authDone(u)}
function showLoginQR(){const box=$('#loginQR');if(!box)return;const draw=()=>{SRV.loginNonce={nonce:rnd(12),exp:Date.now()+120000};
  const payload=JSON.stringify({a:'fw',t:'login',id:pcId(),n:pcName(),h:netIps(),p:SYNC_PORT,x:SRV.loginNonce.nonce});
  box.innerHTML=`<div class="qrbox">${qrSVG(payload)}</div><div class="small muted" style="text-align:center">افتح التطبيق في الهاتف المربوط ← الأجهزة ← «مسح باركود»، وسيدخل الكمبيوتر بحسابك. يتجدد الباركود كل دقيقتين.</div>`};
 draw();clearInterval(window._lqTimer);window._lqTimer=setInterval(async()=>{if(!$('#loginQR'))return clearInterval(window._lqTimer);NET=await window.fawateerDesktop.netInfo();draw()},110000)}
async function logout(){S.settings.rememberUserId='';await saveSettings();USER=null;recUnlocked=false;location.hash='#/';await ensureLogin();render()}

/* ---------- ماسح الباركود (كاميرا أو صورة) ---------- */
function scanQR(title){return new Promise(res=>{let stream=null,over=false;
 openModal(`<h3>📷 ${esc(title||'امسح الباركود الظاهر على شاشة الكمبيوتر')}</h3><div class="scanbox"><video id="scv" playsinline muted></video><div class="scanframe"></div></div>
 <div class="small muted" id="scmsg" style="text-align:center;margin-top:6px">وجّه الكاميرا نحو الباركود</div>
 <div class="btns" style="justify-content:center"><label class="btn">🖼️ من صورة<input type="file" accept="image/*" id="scfile" hidden></label><button class="btn" id="sccancel">إلغاء</button></div>`);
 const done=v=>{if(over)return;over=true;if(stream)stream.getTracks().forEach(t=>t.stop());window._onModalClose=null;closeModal();res(v)};
 window._onModalClose=()=>done(null);$('#sccancel').onclick=()=>done(null);
 $('#scfile').onchange=async e=>{const f=e.target.files[0];if(!f)return;const c=await blobToCanvas(f,1400);const d=c.getContext('2d').getImageData(0,0,c.width,c.height);const r=jsQR(d.data,c.width,c.height);if(r&&r.data)done(r.data);else $('#scmsg').textContent='لم يُعثر على باركود في الصورة، حاول مجدداً'};
 (async()=>{try{stream=await navigator.mediaDevices.getUserMedia({video:{facingMode:'environment'},audio:false});if(over){stream.getTracks().forEach(t=>t.stop());return}
  const v=$('#scv');v.srcObject=stream;await v.play();const c=document.createElement('canvas'),x=c.getContext('2d',{willReadFrequently:true});
  const tick=()=>{if(over)return;if(v.videoWidth){const k=Math.min(1,720/v.videoWidth);c.width=Math.round(v.videoWidth*k);c.height=Math.round(v.videoHeight*k);x.drawImage(v,0,0,c.width,c.height);
   const d=x.getImageData(0,0,c.width,c.height);const r=jsQR(d.data,c.width,c.height,{inversionAttempts:'dontInvert'});if(r&&r.data)return done(r.data)}setTimeout(tick,120)};tick()}
  catch(e){$('#scmsg').textContent='تعذّر تشغيل الكاميرا. اسمح للتطبيق بالكاميرا، أو التقط صورة للباركود واخترها من «من صورة».'}})()})}
async function scanAndHandle(){const txt=await scanQR();if(!txt)return;let o=null;try{o=JSON.parse(txt)}catch(_){}
 if(!o||o.a!=='fw')return toast('هذا الباركود ليس من برنامج فواتيري');
 try{if(o.t==='pair')await pairWith(o);else if(o.t==='login')await approvePcLogin(o);else toast('باركود غير معروف')}catch(e){console.warn(e);toast('⚠️ '+e.message)}}

/* ---------- عميل المزامنة (الهاتف) ---------- */
async function apiFetch(host,port,path,{method='GET',body,token,timeout=8000}={}){const ctl=new AbortController();const t=setTimeout(()=>ctl.abort(),timeout);
 try{const r=await fetch(`http://${host}:${port}${path}`,{method,headers:{'Content-Type':'application/json',...(token?{Authorization:'Bearer '+token}:{})},body:body?JSON.stringify(body):undefined,signal:ctl.signal});
  const j=await r.json().catch(()=>({}));if(!r.ok){const e=new Error(j.error||('خطأ '+r.status));e.status=r.status;throw e}return j}
 catch(e){if(e.name==='AbortError')throw new Error('انتهت مهلة الاتصال بالكمبيوتر');throw e}finally{clearTimeout(t)}}
async function findHost(pr){const hosts=[...new Set([pr.lastHost,...(pr.hosts||[])].filter(Boolean))];
 const tries=hosts.map(h=>apiFetch(h,pr.port,'/api/hello',{timeout:3000}).then(j=>{if(pr.pcId&&j.pcId&&j.pcId!==pr.pcId)throw new Error('جهاز مختلف');return h}));
 try{return await Promise.any(tries)}catch(_){throw new Error('لم يُعثر على الكمبيوتر. تأكد أن برنامج فواتيري مفتوح على الكمبيوتر، وأن الهاتف موصول بالكيبل مع تفعيل «ربط USB» (USB tethering)، أو أن الجهازين على نفس شبكة Wi‑Fi.')}}
function setSyncUI(m){const el=$('#syncState');if(el)el.textContent=m;const b=$('#syncBtn');if(b)b.disabled=!!m}
async function pairWith(o){toast('جارٍ الاتصال بالكمبيوتر…');const pr={pcId:o.id,pcName:o.n,hosts:o.h||[],port:o.p||SYNC_PORT};const host=await findHost(pr);
 const j=await apiFetch(host,pr.port,'/api/pair',{method:'POST',body:{code:o.c,phoneId:deviceId(),phoneName:deviceName()},timeout:15000});
 S.settings.pairing={...pr,lastHost:host,token:j.token,pcName:j.pcName||pr.pcName,pairedAt:nowISO(),lastSync:''};if(S.settings.autoSync==null)S.settings.autoSync=true;await saveSettings();
 toast('✅ تم الربط، جارٍ المزامنة الأولى…');await syncNow();
 if(!USER){const u=byId('users',j.userId);if(u){S.settings.rememberUserId=u.id;await saveSettings();if(window._authDone)window._authDone(u);render()}else toast('تم الربط. سجّل الدخول بحسابك.')}else rerender()}
async function approvePcLogin(o){if(!USER)return toast('سجّل الدخول في الهاتف أولاً، أو امسح باركود «ربط الهاتف» من شاشة الأجهزة في الكمبيوتر');
 const pr=S.settings.pairing;if(!pr||pr.pcId!==o.id)return toast('هذا الهاتف غير مربوط بهذا الكمبيوتر. اربطه أولاً من شاشة الأجهزة في الكمبيوتر.');
 if(!await ask(`تسجيل دخول الكمبيوتر «${esc(o.n)}» بحسابك (${esc(USER.displayName)})؟`,{ok:'نعم، أدخِله'}))return;
 await syncNow({silent:true});const host=await findHost({...pr,hosts:[...(o.h||[]),...(pr.hosts||[])]});
 await apiFetch(host,pr.port,'/api/login',{method:'POST',token:pr.token,body:{nonce:o.x,userId:USER.id},timeout:10000});toast('✅ دخل الكمبيوتر بحسابك')}
async function syncNow({silent=false}={}){const pr=S.settings.pairing;if(!pr){if(!silent)toast('الهاتف غير مربوط بكمبيوتر');return}if(SYNCING)return;SYNCING=true;setSyncUI('جارٍ البحث عن الكمبيوتر…');
 try{const host=await findHost(pr);pr.lastHost=host;setSyncUI('جارٍ مزامنة البيانات…');
  const j=await apiFetch(host,pr.port,'/api/sync',{method:'POST',token:pr.token,body:{data:fullData(),images:await imageKeys(),deviceName:deviceName()},timeout:180000});
  const c=await mergeData(normalizeData(j.data));let up=0,down=0;
  const need=j.need||[];for(let i=0;i<need.length;i++){setSyncUI(`رفع الصور ${i+1}/${need.length}`);const r=await getImage(need[i]);if(r&&r.blob){await apiFetch(host,pr.port,'/api/img',{method:'POST',token:pr.token,body:{name:need[i],b64:await blobToB64(r.blob)},timeout:90000});up++}}
  const mine=new Set(await imageKeys()),refs=imageRefs();const want=(j.have||[]).filter(n=>!mine.has(n)&&refs.has(n));
  for(let i=0;i<want.length;i++){setSyncUI(`تنزيل الصور ${i+1}/${want.length}`);const im=await apiFetch(host,pr.port,'/api/img?name='+encodeURIComponent(want[i]),{token:pr.token,timeout:90000});await persistImage(want[i],b64ToBlob(im.b64,mimeOf(want[i])));down++}
  pr.lastSync=nowISO();if(j.pcName)pr.pcName=j.pcName;S.settings.lastSyncAt=pr.lastSync;await saveSettings();
  await addLog('sync',pr.pcName||'الكمبيوتر',`مزامنة: ${c.n} جديد، ${c.u} محدَّث، ${c.d} حذف · صور ↑${up} ↓${down}`);
  if(!silent||c.n+c.u+c.d)toast(`✅ تمت المزامنة: ${c.n+c.u+c.d} تغيير وصلت، و${up+down} صورة`);if(USER)rerender()}
 catch(e){if(e.status===401){S.settings.pairing=null;await saveSettings();toast('أُلغي ربط هذا الهاتف من الكمبيوتر. أعد الربط بالباركود.');rerender()}else if(!silent)toast('⚠️ '+e.message);else console.warn(e)}
 finally{SYNCING=false;setSyncUI('')}}

/* ---------- خادم المزامنة (الكمبيوتر) ---------- */
const SRV={codes:new Map(),loginNonce:null};
async function apiHandle(req){const u=new URL(req.path,'http://x');const p=u.pathname;let body={};try{body=req.body?JSON.parse(req.body):{}}catch(_){}
 const ok=b=>({status:200,body:b}),err=(s,m)=>({status:s,body:{error:m}});
 if(p==='/api/hello')return ok({app:'fawateer',pcId:pcId(),name:pcName(),v:'1.3'});
 if(p==='/api/pair'&&req.method==='POST'){const c=SRV.codes.get(body.code);if(!c||c.exp<Date.now())return err(410,'انتهت صلاحية باركود الربط. اعرض باركوداً جديداً في الكمبيوتر.');SRV.codes.delete(body.code);
  const token=rnd(32);const devs=(S.settings.devices||[]).filter(d=>d.id!==body.phoneId);devs.push({id:String(body.phoneId||uid('dev')),name:String(body.phoneName||'هاتف').slice(0,60),tokenHash:await sha256(token),pairedAt:nowISO(),lastSync:''});
  S.settings.devices=devs;await saveSettings();setTimeout(()=>{if($('#pairQR'))closeModal();toast(`📱 تم ربط «${body.phoneName||'الهاتف'}» بنجاح`);if(USER)rerender()},60);
  return ok({token,pcId:pcId(),pcName:pcName(),userId:c.userId})}
 const tok=String(req.auth||'').replace(/^Bearer\s+/i,'');
 const devOk=tok?await (async()=>{const h=await sha256(tok);return(S.settings.devices||[]).find(d=>d.tokenHash===h)})():null;
 if(!devOk)return err(401,'هذا الهاتف غير مربوط بالكمبيوتر. أعد الربط بالباركود.');
 if(p==='/api/sync'&&req.method==='POST'){const c=await mergeData(normalizeData(body.data));const mine=new Set(await imageKeys()),refs=imageRefs();
  const need=(body.images||[]).filter(n=>!mine.has(n)&&refs.has(n)),have=[...mine].filter(n=>refs.has(n));
  devOk.lastSync=nowISO();if(body.deviceName)devOk.name=String(body.deviceName).slice(0,60);S.settings.lastSyncAt=devOk.lastSync;await saveSettings();
  await addLog('sync',devOk.name,`مزامنة مع الهاتف: ${c.n} جديد، ${c.u} محدَّث، ${c.d} حذف`);
  setTimeout(()=>{if(USER&&!$('#modal').classList.contains('open')&&!F&&!RF)rerender();if(USER)toast(`🔄 تمت المزامنة مع «${devOk.name}»`)},60);
  return ok({data:fullData(),need,have,pcName:pcName()})}
 if(p==='/api/img'){if(req.method==='POST'){if(!body.name||!body.b64)return err(400,'بيانات ناقصة');await persistImage(String(body.name),b64ToBlob(body.b64,mimeOf(body.name)));return ok({ok:1})}
  const r=await getImage(u.searchParams.get('name'));if(!r||!r.blob)return err(404,'الصورة غير موجودة');return ok({b64:await blobToB64(r.blob)})}
 if(p==='/api/login'&&req.method==='POST'){const L0=SRV.loginNonce;if(!L0||L0.nonce!==body.nonce||L0.exp<Date.now())return err(410,'انتهت صلاحية باركود الدخول. حدّث شاشة الدخول في الكمبيوتر.');
  const usr=byId('users',body.userId);if(!usr)return err(404,'المستخدم غير موجود على الكمبيوتر بعد، فزامن أولاً');SRV.loginNonce=null;setTimeout(()=>{if(window._authDone){window._authDone(usr);render();toast(`👋 مرحباً ${usr.displayName}، دخلت عبر الهاتف`)}},60);return ok({ok:1})}
 return err(404,'غير معروف')}
function pairModal(){if(PLAT!=='desktop')return;const code=rnd(4);SRV.codes.set(code,{exp:Date.now()+300000,userId:USER.id});let last='';
 const draw=()=>{const ips=netIps();const payload=JSON.stringify({a:'fw',t:'pair',id:pcId(),n:pcName(),h:ips,p:SYNC_PORT,c:code});if(payload===last)return;last=payload;
  const box=$('#pairQR');if(!box)return;box.innerHTML=`<div class="qrbox">${qrSVG(payload)}</div><div class="small muted" style="text-align:center">العناوين: <bdi dir="ltr">${ips.map(esc).join(' · ')||'لا توجد شبكة'}</bdi> · المنفذ ${SYNC_PORT}</div>`};
 openModal(`<h3>📱 ربط هاتف وتسجيل دخوله</h3><div id="pairQR"></div><div class="small muted" id="pairLeft" style="text-align:center"></div>
 <ol class="small steps"><li>وصّل الهاتف بالكمبيوتر بالكيبل، ثم فعّل في الهاتف: الإعدادات ← الاتصالات ← نقطة الاتصال والربط ← <b>ربط USB</b>. أو اجعل الجهازين على نفس شبكة Wi‑Fi.</li>
 <li>افتح تطبيق فواتيري في الهاتف، ثم اختر «ربط بالكمبيوتر بالباركود» أو الأجهزة ← مسح باركود.</li><li>امسح هذا الباركود. سيُربط الهاتف ويدخل بحسابك (${esc(USER.displayName)}) وتبدأ المزامنة.</li></ol>
 <div class="btns" style="justify-content:center"><button class="btn" data-act="close">إغلاق</button></div>`);
 draw();const t=setInterval(async()=>{if(!$('#pairQR')){clearInterval(t);SRV.codes.delete(code);return}NET=await window.fawateerDesktop.netInfo();draw();
  const left=Math.max(0,Math.round((SRV.codes.get(code)?.exp-Date.now())/1000));const pl=$('#pairLeft');if(pl)pl.textContent=SRV.codes.has(code)?`صالح لمدة ${Math.floor(left/60)}:${pad(left%60)}`:'استُخدم الباركود أو انتهت صلاحيته';if(!left){clearInterval(t)}},3000)}

/* ---------- شاشة الأجهزة ---------- */
function vDevices(){let h='';
 if(PLAT==='desktop'){const ips=NET?.ips||[];const devs=S.settings.devices||[];
  h+=`<div class="card"><div class="hdr"><h3>💻 هذا الكمبيوتر: ${esc(pcName())}</h3><span class="badge ok">● خادم المزامنة يعمل</span></div>
  <div class="small muted">المنفذ ${SYNC_PORT} · العناوين المتاحة: ${ips.length?ips.map(x=>`<bdi dir="ltr">${esc(x.address)}</bdi> <span class="muted">(${esc(x.name)})</span>`).join(' · '):'لا توجد شبكة. وصّل الهاتف بالكيبل وفعّل «ربط USB»'}</div>
  <div class="btns"><button class="btn pri" data-act="pairPhone">📱 ربط هاتف / دخوله بالباركود</button><button class="btn" data-act="refreshNet">↻ تحديث العناوين</button></div></div>
  <div class="card"><h3>الهواتف المربوطة (${devs.length})</h3>${devs.length?devs.map(d=>`<div class="li" style="cursor:default"><div class="thumb">📱</div><div class="grow"><div class="t">${esc(d.name)}</div><div class="small muted">رُبط ${esc(dt16(d.pairedAt))} · آخر مزامنة ${d.lastSync?esc(dt16(d.lastSync)):'لم تتم بعد'}</div></div><button class="btn sm danger" data-act="revokeDev" data-id="${esc(d.id)}">إلغاء الربط</button></div>`).join(''):'<div class="muted small">لا توجد هواتف مربوطة بعد</div>'}</div>`}
 else if(PLAT==='mobile'){const pr=S.settings.pairing;
  h+=pr?`<div class="card"><div class="hdr"><h3>💻 مربوط بـ «${esc(pr.pcName)}»</h3><span class="badge ok">✓ موثّق</span></div>
  <div class="small muted">رُبط ${esc(dt16(pr.pairedAt))} · آخر مزامنة ${pr.lastSync?esc(dt16(pr.lastSync)):'لم تتم بعد'}${pr.lastHost?` · عبر <bdi dir="ltr">${esc(pr.lastHost)}</bdi>`:''}</div>
  <div class="btns"><button class="btn pri" id="syncBtn" data-act="syncNow">🔄 مزامنة الآن</button><button class="btn" data-act="scanQR">📷 مسح باركود (دخول الكمبيوتر / إعادة الربط)</button></div><div id="syncState" class="small" style="margin-top:8px;color:var(--pri)"></div>
  <label class="chk"><input type="checkbox" id="autoSync" ${S.settings.autoSync!==false?'checked':''}> مزامنة تلقائية عند فتح التطبيق</label>
  <button class="btn sm danger" data-act="unpair">إلغاء الربط</button></div>`
  :`<div class="card empty"><div style="font-size:40px">🔗</div><h3>الهاتف غير مربوط بكمبيوتر</h3><p class="small">افتح برنامج فواتيري في الكمبيوتر ← الأجهزة ← «ربط هاتف»، ثم امسح الباركود.</p><button class="btn pri" data-act="scanQR">📷 مسح باركود الربط</button></div>`;
  h+=`<div class="card"><h3>🔌 المزامنة بالكيبل</h3><ol class="small steps"><li>وصّل الهاتف بالكمبيوتر بكيبل USB.</li><li>فعّل في الهاتف: الإعدادات ← الاتصالات ← نقطة الاتصال والربط ← <b>ربط USB</b> (USB tethering).</li><li>اضغط «مزامنة الآن». تنتقل البيانات والصور مباشرة دون إنترنت.</li></ol><div class="small muted">إن لم يتوفر الكيبل، تعمل المزامنة أيضاً إذا كان الجهازان على نفس شبكة Wi‑Fi.</div></div>`}
 else h+=`<div class="card"><h3>الأجهزة والمزامنة</h3><p class="small">الربط بالباركود والمزامنة بالكيبل متاحان في برنامج وندوز وتطبيق أندرويد. في هذه النسخة (ملف المتصفح) استخدم النسخ الاحتياطي والاستيراد لنقل البيانات.</p><a class="btn" href="#/backup">النسخ الاحتياطي</a></div>`;
 const logs=S.syncLog.filter(l=>l.type==='sync').sort((a,b)=>b.at.localeCompare(a.at)).slice(0,15);
 h+=`<div class="card"><h3>🕘 سجل المزامنة</h3>${logs.length?logs.map(l=>`<div class="li" style="cursor:default"><div class="thumb" style="width:36px;height:36px;font-size:17px">🔄</div><div class="grow"><div class="small"><b>${esc(l.fileName)}</b> · ${esc(dt16(l.at))}</div><div class="small muted">${esc(l.details)}</div></div></div>`).join(''):'<div class="muted small">لا توجد عمليات مزامنة بعد</div>'}</div>`;
 return{title:'الأجهزة والمزامنة',back:true,tab:'more',html:h}}

/* ---------- إدارة المستخدمين ---------- */
function usersCard(){const us=live('users');return `<div class="card"><div class="hdr"><h3>👤 المستخدمون (${us.length})</h3><button class="btn sm pri" data-act="newUser">＋ مستخدم</button></div>
 ${us.map(u=>`<div class="li" style="cursor:default"><div class="thumb">${u.role==='admin'?'👑':'👤'}</div><div class="grow"><div class="t">${esc(u.displayName)}${u.id===USER?.id?' <span class="badge">أنت</span>':''}</div><div class="small muted"><bdi dir="ltr">@${esc(u.username)}</bdi> · ${u.role==='admin'?'مدير':'مستخدم'}</div></div>
 <button class="btn sm" data-act="userPw" data-id="${u.id}">🔑 كلمة المرور</button>${u.id!==USER?.id?`<button class="btn sm danger" data-act="delUser" data-id="${u.id}">🗑️</button>`:''}</div>`).join('')}
 <div class="small muted">الحسابات تُزامَن بين الكمبيوتر والهاتف، فتعمل نفس بيانات الدخول على الجهازين.</div></div>`}
function userModal(u){const self=u&&u.id===USER.id;openModal(`<h3>${u?'تغيير كلمة المرور: '+esc(u.displayName):'مستخدم جديد'}</h3>
 ${u?'':`<label class="f"><span>الاسم</span><input id="um_name"></label><label class="f"><span>اسم المستخدم</span><input id="um_user" dir="ltr" autocapitalize="off"></label><label class="f"><span>الصلاحية</span><select id="um_role">${opts({user:'مستخدم',admin:'مدير'},'user')}</select></label>`}
 ${self?'<label class="f"><span>كلمة المرور الحالية</span><input id="um_old" type="password" dir="ltr"></label>':''}
 <label class="f"><span>كلمة المرور ${u?'الجديدة':''}</span><input id="um_pw" type="password" dir="ltr"></label><label class="f"><span>التأكيد</span><input id="um_pw2" type="password" dir="ltr"></label>
 <div class="btns"><button class="btn pri" data-act="userSave" data-id="${u?.id||''}">حفظ</button><button class="btn" data-act="close">إلغاء</button></div>`)}
async function userSave(id){const pw=$('#um_pw').value,pw2=$('#um_pw2').value;if(pw.length<6)return toast('كلمة المرور 6 أحرف على الأقل');if(pw!==pw2)return toast('كلمتا المرور غير متطابقتين');
 let u;if(id){u={...byId('users',id)};if(u.id===USER.id&&await pwHash($('#um_old').value,u.salt)!==u.hash)return toast('كلمة المرور الحالية غير صحيحة');if(USER.role!=='admin'&&u.id!==USER.id)return toast('هذه العملية للمدير فقط')}
 else{if(USER.role!=='admin')return toast('إضافة المستخدمين للمدير فقط');const un=$('#um_user').value.trim(),nm=$('#um_name').value.trim();if(!nm||!/^[\w.@-]{3,32}$/.test(un))return toast('أدخل الاسم واسم مستخدم لاتيني صالح');if(findUser(un))return toast('اسم المستخدم موجود');u={id:uid('user'),username:un,displayName:nm,role:$('#um_role').value}}
 u.salt=rnd(16);u.hash=await pwHash(pw,u.salt);await save('users',u);if(u.id===USER.id)USER=u;closeModal();toast(id?'🔑 تم تغيير كلمة المرور':'تمت إضافة المستخدم');rerender()}

/* ---------- مشاركة الملفات في الهاتف ---------- */
async function mobileShare(blob,name){const Fs=CAP('Filesystem'),Sh=CAP('Share');if(!Fs||!Sh)throw new Error('المشاركة غير متاحة');
 const r=await Fs.writeFile({path:name,data:await blobToB64(blob),directory:'CACHE'});await Sh.share({title:name,dialogTitle:'مشاركة أو حفظ الملف',files:[r.uri]})}
async function mobileSaveDocs(blob,name){const Fs=CAP('Filesystem');await Fs.writeFile({path:'Fawateer/'+name,data:await blobToB64(blob),directory:'DOCUMENTS',recursive:true});toast('✅ حُفظ في المستندات/Fawateer')}

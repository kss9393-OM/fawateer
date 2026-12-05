/* ================= المزامنة السحابية (Supabase) ================= */
/* يعمل التطبيق محلياً دائماً، ويرفع التغييرات ويجلبها عند توفر الإنترنت.
   الخادم لا يكشف جداوله، وكل العمليات تمر بدوال تتحقق من جلسة المستخدم. */
const CLOUD={url:'https://tcwurdqdgqjohelgpvtp.supabase.co',key:'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InRjd3VyZHFkZ3Fqb2hlbGdwdnRwIiwicm9sZSI6ImFub24iLCJpYXQiOjE3OTY0NjAwMTIsImV4cCI6MjExMjAzNjAxMn0.GZ0sA36hexjSPj-JHmWKG0_Xr96GA0BtatVRsYg5u3Q'};
const CLOUD_COLLS=COLLS.filter(c=>c!=='users');
const CERR={BAD_CREDENTIALS:'اسم المستخدم أو كلمة المرور غير صحيحة',LOCKED:'أُوقف الدخول مؤقتاً بعد 5 محاولات خاطئة. حاول بعد 15 دقيقة',
 USERNAME_TAKEN:'اسم المستخدم مستخدم من قبل، فاختر اسماً آخر',USERNAME_INVALID:'اسم المستخدم: من 3 إلى 32 حرفاً لاتينياً أو رقماً، دون مسافات',
 PASSWORD_SHORT:'كلمة المرور 6 أحرف على الأقل',NAME_REQUIRED:'أدخل الاسم',ADMIN_ONLY:'هذه العملية لمدير الحساب فقط',
 QR_EXPIRED:'انتهت صلاحية الباركود، فاعرض باركوداً جديداً',SESSION_INVALID:'انتهت جلستك، فسجّل الدخول من جديد',CANNOT_REMOVE_SELF:'لا يمكنك حذف حسابك',
 NOT_FOUND:'غير موجود',TOO_LARGE:'الصورة كبيرة جداً',BAD_NAME:'اسم ملف غير صالح',BAD_REQUEST:'طلب غير صالح'};
class CloudErr extends Error{constructor(code,msg){super(msg||CERR[code]||code);this.code=code}}
async function rpc(fn,args={},{timeout=30000}={}){
 if(navigator.onLine===false)throw new CloudErr('OFFLINE','لا يوجد اتصال بالإنترنت');
 const ctl=new AbortController(),t=setTimeout(()=>ctl.abort(),timeout);
 try{const r=await fetch(`${CLOUD.url}/rest/v1/rpc/${fn}`,{method:'POST',headers:{apikey:CLOUD.key,Authorization:'Bearer '+CLOUD.key,'Content-Type':'application/json'},body:JSON.stringify(args),signal:ctl.signal});
  const j=await r.json().catch(()=>null);
  if(!r.ok){const code=String(j&&j.message||'').trim();throw new CloudErr(CERR[code]?code:'SERVER',CERR[code]||('خطأ من الخادم: '+(code||r.status)))}
  if(j&&typeof j==='object'&&!Array.isArray(j)&&j.error)throw new CloudErr(j.error);return j}
 catch(e){if(e instanceof CloudErr)throw e;throw new CloudErr('OFFLINE',e.name==='AbortError'?'انتهت مهلة الاتصال بالسحابة':'تعذّر الاتصال بالسحابة. تحقق من الإنترنت')}
 finally{clearTimeout(t)}}
const cloudTok=()=>S.settings.cloud&&S.settings.cloud.token;
const devLabel=()=>(PLAT==='desktop'?'كمبيوتر '+(NET?.hostname||''):PLAT==='mobile'?'هاتف '+deviceName():'متصفح').trim();
let CLOUD_STATE={s:'idle',msg:''};
function setCloudState(s,msg=''){CLOUD_STATE={s,msg,at:nowISO()};const el=$('#cloudState');if(el)el.innerHTML=cloudStateHTML()}
function cloudStateHTML(){const d=dirtyCount(),ls=S.settings.lastSyncAt;const m={syncing:'🔄 جارٍ المزامنة…',offline:'📴 غير متصل بالإنترنت',error:'⚠️ '+esc(CLOUD_STATE.msg)}[CLOUD_STATE.s];
 return `${m?`<b>${m}</b> · `:''}${d?`${d} تغيير محفوظ على الجهاز بانتظار الرفع`:'✓ كل التغييرات مرفوعة'}${ls?` · آخر مزامنة ${esc(dt16(new Date(new Date(ls).getTime()-new Date().getTimezoneOffset()*60000).toISOString()))}`:''}`}
function dirtyCount(){const t=S.settings.cloudPushedAt||'';let n=0;for(const c of CLOUD_COLLS)for(const r of S[c])if(!t||(r.updatedAt||'')>t)n++;return n}
async function wipeLocal(){for(const s of [...COLLS,'images'])await clearStore(s);for(const c of COLLS)S[c]=[];urlCache.clear();S.settings.cloudSeq=0;S.settings.cloudPushedAt='';await saveSettings()}
async function setSession(res){const ws=res.user.ws,prev=S.settings.cloudWs,hasLocal=CLOUD_COLLS.some(c=>S[c].some(r=>!r.purged));
 if(prev&&prev!==ws&&hasLocal){if(await ask('هذا الجهاز يحتوي بيانات حساب سحابي آخر. أحذفها من هذا الجهاز قبل الدخول؟ تبقى محفوظة في سحابة ذلك الحساب. (إلغاء = دمجها مع هذا الحساب)',{ok:'نعم، احذفها من الجهاز',danger:true}))await wipeLocal()}
 if(prev!==ws){S.settings.cloudWs=ws;S.settings.cloudSeq=0;S.settings.cloudPushedAt=''}
 S.settings.cloud={token:res.token,user:res.user};await saveSettings();if(window._authDone)window._authDone(res.user)}
function sessionExpired(){if(!S.settings.cloud)return;S.settings.cloud=null;saveSettings();USER=null;toast(CERR.SESSION_INVALID);ensureLogin().then(()=>{render();syncNow({silent:true})})}

/* ---------- الدخول ---------- */
let LQR=null;const stopQR=()=>{clearInterval(window._lqTimer);LQR=null};
function ensureLogin(){return new Promise(res=>{window._authDone=u=>{USER=u;$('#auth').classList.remove('open');$('#auth').innerHTML='';stopQR();window._authDone=null;res(u)};
 if(cloudTok()){window._authDone(S.settings.cloud.user);setTimeout(()=>rpc('fw_me',{p_token:cloudTok()}).then(async u=>{S.settings.cloud.user=u;USER=u;await saveSettings()}).catch(e=>{if(e.code==='SESSION_INVALID')sessionExpired()}),2500);return}
 authView('login')})}
function authView(mode){stopQR();
 if(mode==='signup')authShell(`<p class="asub">أنشئ حساباً سحابياً تستخدمه في الكمبيوتر والهاتف. ستكون مدير الحساب، وتستطيع إضافة مستخدمين آخرين لاحقاً.</p>
  <label class="f"><span>اسمك</span><input id="au_name" autocomplete="name"></label>
  <label class="f"><span>اسم المنشأة أو الحساب (اختياري)</span><input id="au_ws" placeholder="مثال: مشاريع العائلة"></label>
  <label class="f"><span>اسم المستخدم (أحرف لاتينية)</span><input id="au_user" autocapitalize="off" autocomplete="username" dir="ltr"></label>
  <label class="f"><span>كلمة المرور (6 أحرف على الأقل)</span><input id="au_pw" type="password" dir="ltr" autocomplete="new-password"></label>
  <label class="f"><span>تأكيد كلمة المرور</span><input id="au_pw2" type="password" dir="ltr" autocomplete="new-password"></label>
  <button class="btn pri block" data-act="authCreate">إنشاء الحساب والدخول</button><div class="aerr" id="au_err"></div>
  <div class="aor">لديك حساب؟</div><button class="btn block" data-act="authMode" data-m="login">تسجيل الدخول</button>`);
 else authShell(`<p class="asub">سجّل الدخول بحسابك السحابي</p>
  <label class="f"><span>اسم المستخدم</span><input id="au_user" autocapitalize="off" autocomplete="username" dir="ltr"></label>
  <label class="f"><span>كلمة المرور</span><input id="au_pw" type="password" dir="ltr" autocomplete="current-password"></label>
  <button class="btn pri block" data-act="authLogin">دخول</button><div class="aerr" id="au_err"></div>
  <div class="aor">أو</div>
  ${PLAT==='mobile'?`<button class="btn block" data-act="authScan">📷 الدخول بمسح باركود من الكمبيوتر</button>`:`<button class="btn block" data-act="authQR">📱 الدخول بباركود من الهاتف</button><div id="loginQR"></div>`}
  <button class="btn ghost block" data-act="authMode" data-m="signup" style="margin-top:8px">ليس لديك حساب؟ أنشئ حساباً جديداً</button>
  <div class="small muted" style="text-align:center;margin-top:6px">يلزم الإنترنت عند الدخول أول مرة فقط، وبعدها يعمل التطبيق دونه.</div>`);
 setTimeout(()=>$('#au_name,#au_user')?.focus(),80)}
async function authBusy(fn){const b=$('#auth .btn.pri');const er=$('#au_err');if(er)er.textContent='';if(b){b.disabled=true;b.dataset.t=b.textContent;b.textContent='جارٍ الاتصال…'}
 try{await fn()}catch(e){if(er)er.textContent=e.message}finally{if(b&&document.body.contains(b)){b.disabled=false;b.textContent=b.dataset.t}}}
function authCreate(){return authBusy(async()=>{const pw=$('#au_pw').value;if(pw!==$('#au_pw2').value)throw new Error('كلمتا المرور غير متطابقتين');
 const r=await rpc('fw_signup',{p_username:$('#au_user').value,p_password:pw,p_display:$('#au_name').value,p_ws_name:$('#au_ws').value,p_device:devLabel()});await setSession(r)})}
function authLogin(){return authBusy(async()=>{const r=await rpc('fw_login',{p_username:$('#au_user').value,p_password:$('#au_pw').value,p_device:devLabel()});await setSession(r)})}
async function showLoginQR(){const box=$('#loginQR');if(!box)return;stopQR();box.innerHTML='<div class="small muted" style="text-align:center;margin-top:10px">جارٍ تجهيز الباركود…</div>';
 const make=async()=>{try{const q=await rpc('fw_qr_request');LQR={...q,exp:Date.now()+170000};
  box.innerHTML=`<div class="qrbox">${qrSVG(JSON.stringify({a:'fw',t:'creq',i:q.id}))}</div><div class="small muted" style="text-align:center">افتح التطبيق في هاتف مسجَّل الدخول ← المزامنة والأجهزة ← «مسح باركود»، فيدخل هذا الجهاز بنفس الحساب.</div>`}
  catch(e){box.innerHTML=`<div class="aerr">${esc(e.message)}</div>`;stopQR()}};
 await make();window._lqTimer=setInterval(async()=>{if(!$('#loginQR')||!LQR)return stopQR();if(Date.now()>LQR.exp)return make();
  try{const r=await rpc('fw_qr_claim',{p_id:LQR.id,p_secret:LQR.secret,p_device:devLabel()},{timeout:8000});if(r&&r.token){stopQR();await setSession(r)}}catch(e){if(e.code==='QR_EXPIRED')make()}},2000)}
async function logout(){if(!await ask('تسجيل الخروج من هذا الجهاز؟ تبقى البيانات محفوظة في السحابة.',{ok:'تسجيل الخروج'}))return;
 if(dirtyCount()&&navigator.onLine!==false)await syncNow({silent:true});const t=cloudTok();if(t)rpc('fw_logout',{p_token:t}).catch(()=>{});
 S.settings.cloud=null;await saveSettings();USER=null;recUnlocked=false;location.hash='#/';await ensureLogin();render();syncNow({silent:true})}

/* ---------- الباركود: منح الدخول والموافقة عليه ---------- */
async function grantModal(){try{const q=await rpc('fw_qr_grant',{p_token:cloudTok()});
 openModal(`<h3>📱 دخول جهاز آخر بحسابك</h3><div class="qrbox">${qrSVG(JSON.stringify({a:'fw',t:'cgrant',i:q.id,s:q.secret}))}</div>
 <div class="small muted" style="text-align:center">صالح 5 دقائق ولمرة واحدة</div>
 <ol class="small steps"><li>ثبّت تطبيق فواتيري على الهاتف وافتحه.</li><li>اختر «الدخول بمسح باركود من الكمبيوتر».</li><li>امسح هذا الباركود، فيدخل الهاتف بحسابك (${esc(USER.displayName)}) وتصله كل البيانات.</li></ol>
 <div class="btns" style="justify-content:center"><button class="btn" data-act="close">إغلاق</button></div>`)}catch(e){toast('⚠️ '+e.message)}}
async function scanAndHandle(){const txt=await scanQR('امسح الباركود الظاهر على الجهاز الآخر');if(!txt)return;let o=null;try{o=JSON.parse(txt)}catch(_){}
 if(!o||o.a!=='fw')return toast('هذا الباركود ليس من برنامج فواتيري');
 try{if(o.t==='cgrant'){toast('جارٍ الدخول…');const r=await rpc('fw_qr_claim',{p_id:o.i,p_secret:o.s,p_device:devLabel()});if(!r.token)throw new CloudErr('QR_EXPIRED');await setSession(r);if(!window._authDone)render();toast(`👋 مرحباً ${r.user.displayName}`);syncNow()}
  else if(o.t==='creq'){if(!USER)return toast('سجّل الدخول في هذا الجهاز أولاً، ثم امسح باركود الجهاز الآخر');
   if(!await ask(`تسجيل دخول الجهاز الآخر بحسابك (${esc(USER.displayName)})؟`,{ok:'نعم، أدخِله'}))return;await rpc('fw_qr_approve',{p_token:cloudTok(),p_id:o.i});toast('✅ تم، وسيدخل الجهاز الآخر خلال ثوانٍ')}
  else toast('هذا باركود من إصدار سابق. حدّث البرنامج في الجهاز الآخر.')}catch(e){toast('⚠️ '+e.message)}}

/* ---------- محرك المزامنة ---------- */
let CS=false,CS_AGAIN=false,syncT=null;
function scheduleSync(d=2500){if(!cloudTok())return;clearTimeout(syncT);syncT=setTimeout(()=>syncNow({silent:true}),d)}
async function syncNow({silent=false}={}){if(!cloudTok())return;if(CS){CS_AGAIN=true;return}CS=true;setCloudState('syncing');
 try{const tok=cloudTok(),mark=nowISO(),since=S.settings.cloudPushedAt||'';
  const rows=[];for(const c of CLOUD_COLLS)for(const r of S[c]){const u=r.updatedAt||r.createdAt||'';if(!since||u>since)rows.push({coll:c,id:r.id,data:r,updated_at:u||mark,deleted:!!r.deletedAt})}
  let pushed=0;for(let i=0;i<rows.length;i+=300){setSyncUI(`رفع التغييرات ${Math.min(i+300,rows.length)}/${rows.length}`);pushed+=(await rpc('fw_push',{p_token:tok,p_rows:rows.slice(i,i+300)},{timeout:90000})).applied||0}
  S.settings.cloudPushedAt=mark;await saveSettings();
  let seq=S.settings.cloudSeq||0,more=true;const got={n:0,u:0,d:0};
  while(more){setSyncUI('تنزيل التغييرات…');const r=await rpc('fw_pull',{p_token:tok,p_since:seq,p_limit:500},{timeout:90000});const data={};
   for(const x of r.rows||[])(data[x.coll]=data[x.coll]||[]).push(x.data);const c=await mergeData(normalizeData(data));got.n+=c.n;got.u+=c.u;got.d+=c.d;seq=r.last;more=!!r.more}
  S.settings.cloudSeq=seq;await saveSettings();
  const cloudImgs=new Set(await rpc('fw_img_names',{p_token:tok},{timeout:60000})),mine=new Set(await imageKeys()),refs=imageRefs();
  const up=[...mine].filter(n=>refs.has(n)&&!cloudImgs.has(n)),down=[...cloudImgs].filter(n=>refs.has(n)&&!mine.has(n));
  for(let i=0;i<up.length;i++){setSyncUI(`رفع الصور ${i+1}/${up.length}`);const r=await getImage(up[i]);if(r&&r.blob)await rpc('fw_img_put',{p_token:tok,p_name:up[i],p_b64:await blobToB64(r.blob)},{timeout:120000})}
  for(let i=0;i<down.length;i++){setSyncUI(`تنزيل الصور ${i+1}/${down.length}`);const r=await rpc('fw_img_get',{p_token:tok,p_name:down[i]},{timeout:120000});await persistImage(down[i],b64ToBlob(r.b64,mimeOf(down[i])))}
  S.settings.lastSyncAt=nowISO();await saveSettings();const ch=got.n+got.u+got.d;
  if(ch||up.length||down.length)await addLog('sync','السحابة',`↑ ${pushed} سجل · ↓ ${got.n} جديد، ${got.u} محدَّث، ${got.d} حذف · صور ↑${up.length} ↓${down.length}`);
  setCloudState('ok');if(!silent)toast(ch?`✅ تمت المزامنة، ووصل ${ch} تغيير`:'✅ تمت المزامنة، وكل شيء محدَّث');
  if((ch||down.length)&&USER&&!F&&!RF&&!$('#modal').classList.contains('open')&&!$('#printArea').classList.contains('open'))rerender()}
 catch(e){if(e.code==='SESSION_INVALID')sessionExpired();setCloudState(e.code==='OFFLINE'?'offline':'error',e.message);if(!silent)toast('⚠️ '+e.message);else console.warn(e)}
 finally{CS=false;setSyncUI('');const el=$('#cloudState');if(el)el.innerHTML=cloudStateHTML();if(CS_AGAIN){CS_AGAIN=false;scheduleSync(800)}}}
function startCloud(){syncNow({silent:true});setInterval(()=>{if(!document.hidden)syncNow({silent:true})},60000);
 window.addEventListener('online',()=>syncNow({silent:true}));window.addEventListener('offline',()=>setCloudState('offline'));
 document.addEventListener('visibilitychange',()=>{if(!document.hidden)scheduleSync(800)})}

/* ---------- شاشة المزامنة والأجهزة ---------- */
function vDevices(){const u=USER||{};const logs=S.syncLog.filter(l=>l.type==='sync').sort((a,b)=>b.at.localeCompare(a.at)).slice(0,15);
 return{title:'المزامنة والأجهزة',back:true,tab:'more',html:`
 <div class="card"><div class="hdr"><h3>☁️ ${esc(u.wsName||'حسابك السحابي')}</h3><span class="badge ${navigator.onLine===false?'gray':'ok'}">${navigator.onLine===false?'غير متصل':'● متصل'}</span></div>
 <div class="small muted">${esc(u.displayName||'')} · <bdi dir="ltr">@${esc(u.username||'')}</bdi> · ${u.role==='admin'?'مدير الحساب':'مستخدم'}</div>
 <div id="cloudState" class="small" style="margin-top:8px">${cloudStateHTML()}</div><div id="syncState" class="small" style="color:var(--pri)"></div>
 <div class="btns"><button class="btn pri" id="syncBtn" data-act="syncNow">🔄 مزامنة الآن</button></div>
 <div class="small muted" style="margin-top:8px">تتم المزامنة تلقائياً: عند فتح البرنامج، وبعد كل تعديل، وكل دقيقة، وفور عودة الإنترنت. وتعمل كل المزايا دون إنترنت، ثم تُرفع التغييرات لاحقاً.</div></div>
 <div class="card"><h3>📱 إضافة جهاز</h3>
 <p class="small" style="margin-top:0">لإدخال جهاز آخر بحسابك دون كتابة كلمة المرور: اعرض باركود الدخول هنا وامسحه من الهاتف${PLAT==='mobile'?'، أو امسح باركود الدخول الظاهر على شاشة الكمبيوتر':''}.</p>
 <div class="btns"><button class="btn" data-act="grantQR">🔳 عرض باركود دخول لجهاز آخر</button>${PLAT==='mobile'?'<button class="btn" data-act="scanQR">📷 مسح باركود</button>':''}</div>
 <div class="small muted">ويمكن أيضاً الدخول في أي جهاز باسم المستخدم وكلمة المرور.</div></div>
 <div class="card"><h3>🕘 سجل المزامنة</h3>${logs.length?logs.map(l=>`<div class="li" style="cursor:default"><div class="thumb" style="width:36px;height:36px;font-size:17px">☁️</div><div class="grow"><div class="small"><b>${esc(dt16(l.at))}</b></div><div class="small muted">${esc(l.details)}</div></div></div>`).join(''):'<div class="muted small">لا توجد عمليات بعد</div>'}</div>`}}

/* ---------- إدارة المستخدمين (في السحابة) ---------- */
function usersCard(){setTimeout(loadMembers,30);return `<div class="card" id="membersCard"><h3>👤 مستخدمو الحساب</h3><div class="small muted">جارٍ التحميل…</div></div>`}
async function loadMembers(){const el=$('#membersCard');if(!el)return;
 try{const ms=await rpc('fw_members',{p_token:cloudTok()});const adm=USER.role==='admin';
  el.innerHTML=`<div class="hdr"><h3>👤 مستخدمو الحساب (${ms.length})</h3>${adm?'<button class="btn sm pri" data-act="newUser">＋ مستخدم</button>':''}</div>
  ${ms.map(m=>`<div class="li" style="cursor:default"><div class="thumb">${m.role==='admin'?'👑':'👤'}</div><div class="grow"><div class="t">${esc(m.displayName)}${m.id===USER.id?' <span class="badge">أنت</span>':''}</div>
  <div class="small muted"><bdi dir="ltr">@${esc(m.username)}</bdi> · ${m.role==='admin'?'مدير':'مستخدم'}${m.lastSeen?' · آخر نشاط '+esc(String(m.lastSeen).slice(0,10)):''}</div></div>
  ${m.id===USER.id||adm?`<button class="btn sm" data-act="userPw" data-id="${m.id}" data-n="${esc(m.displayName)}">🔑 كلمة المرور</button>`:''}${adm&&m.id!==USER.id?`<button class="btn sm danger" data-act="delUser" data-id="${m.id}" data-n="${esc(m.displayName)}">🗑️</button>`:''}</div>`).join('')}
  <div class="small muted">كل مستخدمي الحساب يرون البيانات نفسها، ويدخلون من أي جهاز بأسمائهم وكلمات مرورهم.</div>`}
 catch(e){el.innerHTML=`<h3>👤 مستخدمو الحساب</h3><div class="small muted">${esc(e.code==='OFFLINE'?'إدارة المستخدمين تتطلب اتصالاً بالإنترنت.':e.message)}</div>`}}
function userModal(id,name){const self=id&&id===USER.id;openModal(`<h3>${id?'تغيير كلمة المرور: '+esc(name||''):'مستخدم جديد في الحساب'}</h3>
 ${id?'':`<label class="f"><span>الاسم</span><input id="um_name"></label><label class="f"><span>اسم المستخدم (أحرف لاتينية)</span><input id="um_user" dir="ltr" autocapitalize="off"></label><label class="f"><span>الصلاحية</span><select id="um_role">${opts({user:'مستخدم',admin:'مدير'},'user')}</select></label>`}
 ${self?'<label class="f"><span>كلمة المرور الحالية</span><input id="um_old" type="password" dir="ltr"></label>':''}
 <label class="f"><span>كلمة المرور ${id?'الجديدة':''}</span><input id="um_pw" type="password" dir="ltr"></label><label class="f"><span>التأكيد</span><input id="um_pw2" type="password" dir="ltr"></label>
 <div class="btns"><button class="btn pri" data-act="userSave" data-id="${id||''}">حفظ</button><button class="btn" data-act="close">إلغاء</button></div>`)}
async function userSave(id){const pw=$('#um_pw').value;if(pw!==$('#um_pw2').value)return toast('كلمتا المرور غير متطابقتين');
 try{if(id)await rpc('fw_set_password',{p_token:cloudTok(),p_user:id,p_old:$('#um_old')?$('#um_old').value:null,p_new:pw});
  else await rpc('fw_add_member',{p_token:cloudTok(),p_username:$('#um_user').value,p_password:pw,p_display:$('#um_name').value,p_role:$('#um_role').value});
  closeModal();toast(id?'🔑 تم تغيير كلمة المرور':'✅ أُضيف المستخدم، ويستطيع الدخول الآن من أي جهاز');loadMembers()}catch(e){toast('⚠️ '+e.message)}}

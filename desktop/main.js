// فواتيري — برنامج وندوز: نافذة التطبيق + خادم مزامنة محلي للهاتف (كيبل USB أو Wi‑Fi)
const {app,BrowserWindow,ipcMain,Menu,shell,dialog}=require('electron');
const http=require('http'),https=require('https'),os=require('os'),path=require('path'),fs=require('fs'),{spawn}=require('child_process');
const PORT=47821,MAX_BODY=80*1024*1024;
let win=null,seq=0,serverError='',readyTimer=null;const pending=new Map();
/* تحديث الواجهة دون إعادة تثبيت: نسخة أحدث تُحفظ في مجلد المستخدم وتُحمَّل بدل المدمجة */
const BUNDLED=path.join(__dirname,'app','index.html');
const otaDir=()=>path.join(app.getPath('userData'),'web'),OTA=()=>path.join(otaDir(),'index.html');
const readBuild=f=>{try{return JSON.parse(fs.readFileSync(f,'utf8')).build||0}catch(_){return 0}};
const bundledBuild=()=>readBuild(path.join(__dirname,'app','build.json')),otaBuild=()=>readBuild(path.join(otaDir(),'build.json'));
const entry=()=>(otaBuild()>bundledBuild()&&fs.existsSync(OTA()))?OTA():BUNDLED;
function loadEntry(){const f=entry();win.loadFile(f);clearTimeout(readyTimer);
 if(f!==BUNDLED)readyTimer=setTimeout(()=>{/* لم يعمل الإصدار المحدَّث: نعود للمدمج */try{fs.rmSync(otaDir(),{recursive:true,force:true})}catch(_){}win&&win.loadFile(BUNDLED)},25000)}
function get(url,onProgress,redirects=6){return new Promise((res,rej)=>{const req=(url.startsWith('http:')?http:https).get(url,{headers:{'User-Agent':'Fawateer'},timeout:60000},r=>{
 if(r.statusCode>=300&&r.statusCode<400&&r.headers.location){r.resume();if(!redirects)return rej(new Error('تحويلات كثيرة'));return res(get(new URL(r.headers.location,url).toString(),onProgress,redirects-1))}
 if(r.statusCode!==200){r.resume();return rej(new Error('خطأ من الخادم '+r.statusCode))}
 const total=+r.headers['content-length']||0;let got=0;const chunks=[];r.on('data',c=>{chunks.push(c);got+=c.length;if(onProgress&&total)onProgress(got/total)});r.on('end',()=>res(Buffer.concat(chunks)));r.on('error',rej)});
 req.on('timeout',()=>req.destroy(new Error('انتهت مهلة الاتصال')));req.on('error',e=>rej(e.code==='ENOTFOUND'||e.code==='EAI_AGAIN'?new Error('لا يوجد اتصال بالإنترنت'):e))})}

if(!app.requestSingleInstanceLock()){app.quit()}
app.on('second-instance',()=>{if(win){if(win.isMinimized())win.restore();win.focus()}});

function ipv4s(){const out=[];for(const [name,list] of Object.entries(os.networkInterfaces()))for(const a of list||[])if(a.family==='IPv4'&&!a.internal&&!a.address.startsWith('169.254.'))out.push({name,address:a.address});
 // واجهات ربط USB أولاً (عادةً 192.168.42.x أو 192.168.43.x أو RNDIS)
 return out.sort((x,y)=>score(y)-score(x))}
function score(a){const n=a.name.toLowerCase();return(/rndis|usb|remote ndis/.test(n)?3:0)+(/^192\.168\.4[2-9]\./.test(a.address)?2:0)+(/wi-?fi|wlan|wireless/.test(n)?1:0)}

function createWindow(){
 win=new BrowserWindow({width:1320,height:880,minWidth:380,minHeight:600,title:'فواتيري',backgroundColor:'#0f766e',icon:path.join(__dirname,'build','icon.png'),
  webPreferences:{preload:path.join(__dirname,'preload.js'),contextIsolation:true,nodeIntegration:false,spellcheck:false}});
 Menu.setApplicationMenu(null);
 loadEntry();
 win.webContents.setWindowOpenHandler(({url})=>{if(/^https?:/.test(url))shell.openExternal(url);return{action:'deny'}});
 win.webContents.on('will-navigate',(e,url)=>{if(!url.startsWith('file:')){e.preventDefault();shell.openExternal(url)}});
 win.webContents.session.on('will-download',(e,item)=>{item.setSaveDialogOptions({title:'حفظ الملف',defaultPath:path.join(app.getPath('documents'),item.getFilename())})});
 win.on('closed',()=>{win=null})}

ipcMain.handle('net-info',()=>({hostname:os.hostname(),port:PORT,ips:ipv4s(),serverError,version:app.getVersion()}));
ipcMain.on('app-ready',()=>clearTimeout(readyTimer));
ipcMain.handle('app-html',()=>fs.readFileSync(entry(),'utf8'));
ipcMain.handle('upd-check',async(e,url)=>JSON.parse((await get(url+'?t='+Date.now())).toString('utf8')));
ipcMain.handle('upd-web',async(e,{url,build})=>{const buf=await get(url+'?t='+Date.now());const s=buf.toString('utf8');
 if(!s.includes('FAWATEER_APP')||buf.length<100000)throw new Error('ملف التحديث غير صالح');fs.mkdirSync(otaDir(),{recursive:true});
 fs.writeFileSync(OTA()+'.tmp',buf);fs.renameSync(OTA()+'.tmp',OTA());fs.writeFileSync(path.join(otaDir(),'build.json'),JSON.stringify({build}));setTimeout(loadEntry,300);return true});
ipcMain.handle('upd-shell',async(e,{url})=>{const f=path.join(app.getPath('temp'),'Fawateer-Setup-update.exe');
 const buf=await get(url,p=>win&&win.webContents.send('upd-progress',p));if(buf.length<5e6)throw new Error('ملف المثبّت غير صالح');fs.writeFileSync(f,buf);
 /* المثبّت يتطلب صلاحية المسؤول، و spawn لا يُظهر نافذة UAC فيفشل بـ EACCES؛ shell.openPath يمرّ عبر ShellExecute فتظهر النافذة */
 const err=await shell.openPath(f);if(err){shell.showItemInFolder(f);throw new Error('تعذّر تشغيل المثبّت تلقائياً، وفُتح مجلده: شغّل الملف Fawateer-Setup-update.exe يدوياً ('+err+')')}
 setTimeout(()=>app.quit(),1500);return true});
process.on('uncaughtException',e=>{try{console.error(e);dialog.showErrorBox('فواتيري',String(e&&e.message||e))}catch(_){}});
const bkDir=()=>path.join(app.getPath('documents'),'Fawateer Backups');
ipcMain.handle('bk-save',async(e,{name,b64,keep})=>{const d=bkDir();fs.mkdirSync(d,{recursive:true});const safe=path.basename(String(name));fs.writeFileSync(path.join(d,safe),Buffer.from(b64,'base64'));
 const fl=fs.readdirSync(d).filter(f=>/^fawateer_auto_.*\.zip$/.test(f)).sort();const k=Math.max(2,Number(keep)||8);for(const f of fl.slice(0,Math.max(0,fl.length-k)))try{fs.unlinkSync(path.join(d,f))}catch(_){}
 return{path:path.join(d,safe),dir:d,count:Math.min(fl.length,k)}});
ipcMain.handle('bk-open',()=>{const d=bkDir();fs.mkdirSync(d,{recursive:true});return shell.openPath(d)});
ipcMain.on('api-res',(e,{id,res})=>{const p=pending.get(id);if(p){pending.delete(id);p(res)}});

function startServer(){
 const srv=http.createServer((req,res)=>{
  res.setHeader('Access-Control-Allow-Origin','*');res.setHeader('Access-Control-Allow-Headers','Content-Type, Authorization');res.setHeader('Access-Control-Allow-Methods','GET, POST, OPTIONS');
  if(req.method==='OPTIONS'){res.writeHead(204);return res.end()}
  if(!req.url.startsWith('/api/')){res.writeHead(404);return res.end()}
  const chunks=[];let size=0;
  req.on('data',c=>{size+=c.length;if(size>MAX_BODY){res.writeHead(413);res.end();req.destroy()}else chunks.push(c)});
  req.on('end',()=>{
   if(!win){res.writeHead(503,{'Content-Type':'application/json'});return res.end(JSON.stringify({error:'البرنامج غير جاهز'}))}
   const id=++seq;const timer=setTimeout(()=>{if(pending.delete(id)){res.writeHead(504,{'Content-Type':'application/json'});res.end(JSON.stringify({error:'انتهت المهلة'}))}},180000);
   pending.set(id,r=>{clearTimeout(timer);res.writeHead(r.status||200,{'Content-Type':'application/json; charset=utf-8'});res.end(JSON.stringify(r.body||{}))});
   win.webContents.send('api-req',{id,method:req.method,path:req.url,auth:req.headers.authorization||'',body:Buffer.concat(chunks).toString('utf8')})})});
 srv.on('error',e=>{serverError=e.code==='EADDRINUSE'?`المنفذ ${PORT} مستخدم من برنامج آخر`:String(e.message)});
 srv.listen(PORT,'0.0.0.0')}

app.whenReady().then(()=>{createWindow();startServer()});
app.on('window-all-closed',()=>app.quit());

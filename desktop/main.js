// فواتيري — برنامج وندوز: نافذة التطبيق + خادم مزامنة محلي للهاتف (كيبل USB أو Wi‑Fi)
const {app,BrowserWindow,ipcMain,Menu,shell,dialog}=require('electron');
const http=require('http'),os=require('os'),path=require('path');
const PORT=47821,MAX_BODY=80*1024*1024;
let win=null,seq=0,serverError='';const pending=new Map();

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
 win.loadFile(path.join(__dirname,'app','index.html'));
 win.webContents.setWindowOpenHandler(({url})=>{if(/^https?:/.test(url))shell.openExternal(url);return{action:'deny'}});
 win.webContents.on('will-navigate',(e,url)=>{if(!url.startsWith('file:')){e.preventDefault();shell.openExternal(url)}});
 win.webContents.session.on('will-download',(e,item)=>{item.setSaveDialogOptions({title:'حفظ الملف',defaultPath:path.join(app.getPath('documents'),item.getFilename())})});
 win.on('closed',()=>{win=null})}

ipcMain.handle('net-info',()=>({hostname:os.hostname(),port:PORT,ips:ipv4s(),serverError,version:app.getVersion()}));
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

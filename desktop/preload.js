const {contextBridge,ipcRenderer}=require('electron');
contextBridge.exposeInMainWorld('fawateerDesktop',{
 netInfo:()=>ipcRenderer.invoke('net-info'),
 appReady:()=>ipcRenderer.send('app-ready'),appHtml:()=>ipcRenderer.invoke('app-html'),
 updCheck:url=>ipcRenderer.invoke('upd-check',url),updWeb:o=>ipcRenderer.invoke('upd-web',o),updShell:o=>ipcRenderer.invoke('upd-shell',o),
 bkSave:o=>ipcRenderer.invoke('bk-save',o),bkOpen:()=>ipcRenderer.invoke('bk-open'),
 onUpdProgress:fn=>{ipcRenderer.removeAllListeners('upd-progress');ipcRenderer.on('upd-progress',(e,p)=>fn(p))},
 onApi:fn=>ipcRenderer.on('api-req',async(e,req)=>{let res;try{res=await fn(req)}catch(err){res={status:500,body:{error:String(err&&err.message||err)}}}ipcRenderer.send('api-res',{id:req.id,res})})
});

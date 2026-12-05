const {contextBridge,ipcRenderer}=require('electron');
contextBridge.exposeInMainWorld('fawateerDesktop',{
 netInfo:()=>ipcRenderer.invoke('net-info'),
 onApi:fn=>ipcRenderer.on('api-req',async(e,req)=>{let res;try{res=await fn(req)}catch(err){res={status:500,body:{error:String(err&&err.message||err)}}}ipcRenderer.send('api-res',{id:req.id,res})})
});

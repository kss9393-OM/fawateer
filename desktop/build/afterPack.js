// عند البناء على لينكس (بدون wine): نضع أيقونة البرنامج وبيانات الإصدار داخل الملف التنفيذي بمكتبة resedit.
const fs=require('fs'),path=require('path');
exports.default=async ctx=>{
 if(ctx.electronPlatformName!=='win32'||process.platform==='win32')return;
 const ResEdit=require('resedit'),PE=require('pe-library');
 const exe=path.join(ctx.appOutDir,`${ctx.packager.appInfo.productFilename}.exe`);
 const e=PE.NtExecutable.from(fs.readFileSync(exe),{ignoreCert:true});const res=PE.NtExecutableResource.from(e);
 const ico=ResEdit.Data.IconFile.from(fs.readFileSync(path.join(__dirname,'icon.ico')));
 const groups=ResEdit.Resource.IconGroupEntry.fromEntries(res.entries);const gid=groups.length?groups[0].id:1;const lang=groups.length?groups[0].lang:1033;
 ResEdit.Resource.IconGroupEntry.replaceIconsForResource(res.entries,gid,lang,ico.icons.map(i=>i.data));
 const vi=ResEdit.Resource.VersionInfo.fromEntries(res.entries)[0];const v=ctx.packager.appInfo.version.split('.').map(Number);
 if(vi){vi.setFileVersion(v[0],v[1],v[2],0,1033);vi.setProductVersion(v[0],v[1],v[2],0,1033);
  vi.setStringValues({lang:1033,codepage:1200},{FileDescription:'Fawateer',ProductName:'Fawateer',CompanyName:'Fawateer',OriginalFilename:'Fawateer.exe',LegalCopyright:'Fawateer'});vi.outputToResourceEntries(res.entries)}
 res.outputResource(e);fs.writeFileSync(exe,Buffer.from(e.generate()));console.log('  • exe icon/version set via resedit')};

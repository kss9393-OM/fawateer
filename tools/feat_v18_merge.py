#!/usr/bin/env python3
# 1.8 (1أ): دمج القوائم المضمّنة (الدفعات، السداد، الصور، تعبئة العُهد، سجل الشيك) بالمعرّف عند المزامنة، مع علامات حذف
import sys
P='web/src.html';s=open(P,encoding='utf8').read()
def rep(o,n,c=1):
    global s
    k=s.count(o)
    if k!=c: sys.exit(f'expected {c} got {k}: {o[:100]!r}')
    s=s.replace(o,n)
rep("async function save(coll,obj,{touch=true}={}){const t=nowISO();",
"""/* القوائم المضمّنة تُدمج بالمعرّف بين الأجهزة بدل أن يستبدل سجلٌ سجلاً. أي عنصر يُزال يُسجَّل في _del حتى لا يعود عند الدمج */
const SUBF={rentals:['payments','attachments'],receivables:['repayments','attachments'],pettyCash:['topups'],cheques:['history'],invoices:['attachments']};
const subKey=x=>x&&(x.id||x.fileName||((x.st||'')+'@'+(x.at||'')));
function subDelTrack(coll,obj){const fs=SUBF[coll];if(!fs)return;const prev=S[coll].find(x=>x.id===obj.id);if(!prev)return;const del=new Set([...(prev._del||[]),...(obj._del||[])]);const n0=del.size;
 for(const f of fs){const now=new Set((obj[f]||[]).map(subKey));for(const x of prev[f]||[]){const k=subKey(x);if(k&&!now.has(k))del.add(f+':'+k)}}
 if(del.size||obj._del)obj._del=[...del].slice(-500);return del.size>n0}
function subMerge(coll,base,other){const fs=SUBF[coll];if(!fs)return null;const del=new Set([...(base._del||[]),...(other._del||[])]);let ch=del.size!==(base._del||[]).length;const out={...base};
 for(const f of fs){const a=base[f]||[],b=other[f]||[];const have=new Set(a.map(subKey));let arr=a.filter(x=>!del.has(f+':'+subKey(x)));let fch=arr.length!==a.length;
  for(const x of b){const k=subKey(x);if(k&&!have.has(k)&&!del.has(f+':'+k)){arr.push(x);have.add(k);fch=true}}
  if(fch){out[f]=arr;ch=true}}
 if(!ch)return null;out._del=[...del].slice(-500);return out}
async function save(coll,obj,{touch=true}={}){const t=nowISO();subDelTrack(coll,obj);""")
rep("""async function mergeData(data){let n=0,u=0,d=0;for(const c of COLLS)for(const r of data[c]){const l=byIdAny(c,r.id);
 if(!l){await save(c,{...r},{touch:false});if(!r.deletedAt)n++}else if((r.updatedAt||'')>(l.updatedAt||'')){await save(c,{...r},{touch:false});if(r.deletedAt&&!l.deletedAt)d++;else u++}}return{n,u,d}}""",
"""async function mergeData(data){let n=0,u=0,d=0;for(const c of COLLS)for(const r of data[c]){const l=byIdAny(c,r.id);
 if(!l){await save(c,{...r},{touch:false});if(!r.deletedAt)n++}
 else if((r.updatedAt||'')>(l.updatedAt||'')){const m=!r.deletedAt&&!l.deletedAt?subMerge(c,r,l):null;
  /* الأحدث هو الأساس، وتُضاف إليه العناصر التي عندنا فقط، ثم يُعاد رفعه */
  if(m)await save(c,m);else await save(c,{...r},{touch:false});if(r.deletedAt&&!l.deletedAt)d++;else u++}
 else if((r.updatedAt||'')<(l.updatedAt||'')&&!r.deletedAt&&!l.deletedAt){const m=subMerge(c,l,r);if(m){await save(c,m);u++}}}return{n,u,d}}""")
open(P,'w',encoding='utf8').write(s);print('ok merge')

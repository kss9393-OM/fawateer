import json,uuid,hashlib,secrets,time
class Mock:
  def __init__(s): s.users={};s.ws={};s.sess={};s.recs={};s.seq=0;s.imgs={};s.qr={};s.calls=[]
  def me(s,t):
    u=s.sess.get(t)
    if not u: raise Exception('SESSION_INVALID')
    return s.users[u]
  def uj(s,u): return {'id':u['id'],'username':u['username'],'displayName':u['dn'],'role':u['role'],'ws':u['ws'],'wsName':s.ws[u['ws']],'perms':u.get('perms')}
  # انعكاس fw.can_read في السحابة
  def lvl(s,p,c): return 3 if p is None else int((p.get('c') or {}).get(c,0))
  def ins(s,p,k,v): sc=p.get('scope') or {}; return k not in sc or (v is not None and v in sc[k])
  def can_read(s,p,c,d,uid):
    if p is None: return True
    if c=='invoices' and d.get('pettyCashId') and s.lvl(p,'pettyCash')>=1 and s.ins(p,'pettyCash',d.get('pettyCashId')): return True
    if s.lvl(p,c)<1: return False
    if d.get('_owner')==uid: return True
    sc=p.get('scope') or {}
    if c=='tuition': return s.ins(p,'tuitionWho',d.get('who') or 'child')
    if c=='accounts': return s.ins(p,'accounts',d.get('id'))
    if c=='txns': return 'accounts' not in sc or any(v and s.ins(p,'accounts',v) for v in (d.get('accountId'),d.get('from'),d.get('to')))
    if c=='pettyCash': return s.ins(p,'pettyCash',d.get('id'))
    if c=='projects': return s.ins(p,'projects',d.get('id'))
    if c=='budgetItems': return s.ins(p,'projects',d.get('projectId'))
    if c=='invoices' and 'inv' in sc:
      return bool(('pettyCash' in sc['inv'] and d.get('pettyCashId') and s.ins(p,'pettyCash',d.get('pettyCashId'))) or ('bills' in sc['inv'] and d.get('recurringId')) or ('projects' in sc['inv'] and any(s.ins(p,'projects',a.get('projectId')) for a in d.get('allocations') or [])))
    return True
  def img_ok(s,u,n): p=u.get('perms'); return p is None or any(k[0]==u['ws'] and not v.get('del') and n in json.dumps(v['data'],ensure_ascii=False) and s.can_read(p,v['coll'],v['data'],u['id']) for k,v in s.recs.items())
  def newsess(s,uid): t=secrets.token_hex(32); s.sess[t]=uid; return {'token':t,'user':s.uj(s.users[uid])}
  def call(s,fn,a):
    s.calls.append(fn)
    if fn=='fw_signup':
      n=(a.get('p_username') or '').strip().lower()
      if len(n)<3: raise Exception('USERNAME_INVALID')
      if len(a.get('p_password') or '')<6: raise Exception('PASSWORD_SHORT')
      if any(u['username']==n for u in s.users.values()): raise Exception('USERNAME_TAKEN')
      w=str(uuid.uuid4()); s.ws[w]=a.get('p_ws_name') or a['p_display']; uid=str(uuid.uuid4())
      s.users[uid]={'id':uid,'username':n,'dn':a['p_display'],'pw':a['p_password'],'role':'admin','ws':w}; return s.newsess(uid)
    if fn=='fw_login':
      u=next((u for u in s.users.values() if u['username']==(a.get('p_username') or '').strip().lower()),None)
      if not u or u['pw']!=a.get('p_password'): return {'error':'BAD_CREDENTIALS'}
      return s.newsess(u['id'])
    if fn=='fw_me': return s.uj(s.me(a['p_token']))
    if fn=='fw_logout': s.sess.pop(a['p_token'],None); return None
    if fn=='fw_members': u=s.me(a['p_token']); return [{'id':x['id'],'username':x['username'],'displayName':x['dn'],'role':x['role'],'perms':x.get('perms') if u['role']=='admin' or x['id']==u['id'] else None,'lastSeen':None} for x in s.users.values() if x['ws']==u['ws']]
    if fn=='fw_add_member':
      u=s.me(a['p_token'])
      if u['role']!='admin': raise Exception('ADMIN_ONLY')
      uid=str(uuid.uuid4()); s.users[uid]={'id':uid,'username':a['p_username'].lower(),'dn':a['p_display'],'pw':a['p_password'],'role':'admin' if a.get('p_role')=='admin' else 'user','perms':None if a.get('p_role')=='admin' else a.get('p_perms'),'ws':u['ws']}; return {'id':uid}
    if fn=='fw_set_perms':
      u=s.me(a['p_token'])
      if u['role']!='admin': raise Exception('ADMIN_ONLY')
      if a['p_user']==u['id']: raise Exception('CANNOT_LIMIT_SELF')
      t=s.users[a['p_user']]; t['perms']=a.get('p_perms') if isinstance(a.get('p_perms'),dict) else None
      if t['perms']: t['role']='user'
      return {'ok':True}
    if fn=='fw_push':
      u=s.me(a['p_token']); n=0; dn=0; p=u.get('perms')
      for r in a['p_rows']:
        if r['coll'] not in ('projects','budgetItems','vendors','invoices','receivables','pettyCash','recurring','rentals','cheques','contracts','wealth','accounts','txns','tuition'): continue
        k=(u['ws'],r['coll'],r['id']); cur=s.recs.get(k); d=dict(r['data']); dele=bool(r.get('deleted'))
        if p is not None:
          od=cur['data'] if cur else None
          if od is None: d['_owner']=u['id']
          elif '_owner' in od: d['_owner']=od['_owner']
          else: d.pop('_owner',None)
          own=od is None or od.get('_owner')==u['id']
          if r['coll']=='invoices' and (d.get('pettyCashId') or (od or {}).get('pettyCashId')):
            lv=s.lvl(p,'pettyCash')
            ok=lv>=2 and bool(d.get('pettyCashId')) and s.ins(p,'pettyCash',d.get('pettyCashId')) and (od is None or (bool(od.get('pettyCashId')) and s.ins(p,'pettyCash',od.get('pettyCashId')))) and not d.get('recurringId') and not (od or {}).get('recurringId') and not (d.get('allocations') or []) and (lv>=3 or own)
            if ok:
              pcr=s.recs.get((u['ws'],'pettyCash',d.get('pettyCashId')))
              if not (pcr and pcr['data'].get('household')):
                if (od or {}).get('approval')=='approved': ok=False
                elif not dele: d.pop('approvedBy',None); d.pop('approvedAt',None); d['approval']='pending'
          else:
            lv=s.lvl(p,r['coll'])
            ok=lv>=2 and s.can_read(p,r['coll'],d,u['id']) and (od is None or s.can_read(p,r['coll'],od,u['id'])) and (not dele or lv>=3 or own)
            if ok and r['coll']=='pettyCash' and lv<3: ok=False
            if ok and r['coll']=='invoices' and (d.get('recurringId') or (od or {}).get('recurringId')) and s.lvl(p,'recurring')<2: ok=False
          if not ok: dn+=1; continue
        if not cur or r['updated_at']>cur['upd']:
          s.seq+=1; s.recs[k]={'coll':r['coll'],'data':d,'upd':r['updated_at'],'seq':s.seq,'del':dele}; n+=1
      return {'applied':n,'denied':dn}
    if fn=='fw_pull':
      u=s.me(a['p_token']); since=a.get('p_since') or 0; lim=a.get('p_limit') or 500
      rows=sorted([v for k,v in s.recs.items() if k[0]==u['ws'] and v['seq']>since],key=lambda v:v['seq'])[:lim]; p=u.get('perms')
      ok=lambda v: p is None or (v.get('del') and s.lvl(p,v['coll'])>0) or s.can_read(p,v['coll'],v['data'],u['id'])
      return {'rows':[{'coll':v['coll'],'data':v['data']} for v in rows if ok(v)],'last':rows[-1]['seq'] if rows else since,'more':len(rows)==lim}
    if fn=='fw_img_names': u=s.me(a['p_token']); return [k[1] for k in s.imgs if k[0]==u['ws'] and s.img_ok(u,k[1])]
    if fn=='fw_img_put': u=s.me(a['p_token']); s.imgs.setdefault((u['ws'],a['p_name']),a['p_b64']); return {'ok':True}
    if fn=='fw_img_get':
      u=s.me(a['p_token'])
      if not s.img_ok(u,a['p_name']): raise Exception('NOT_FOUND')
      return {'b64':s.imgs[(u['ws'],a['p_name'])]}
    if fn=='fw_qr_request': i=str(uuid.uuid4()); sec=secrets.token_hex(16); s.qr[i]={'sec':sec,'user':None,'used':False,'kind':'login'}; return {'id':i,'secret':sec}
    if fn=='fw_qr_grant': u=s.me(a['p_token']); i=str(uuid.uuid4()); sec=secrets.token_hex(16); s.qr[i]={'sec':sec,'user':u['id'],'used':False,'kind':'grant'}; return {'id':i,'secret':sec}
    if fn=='fw_qr_approve':
      u=s.me(a['p_token']); q=s.qr.get(a['p_id'])
      if not q or q['used'] or q['user'] or q['kind']!='login': raise Exception('QR_EXPIRED')
      q['user']=u['id']; return {'ok':True}
    if fn=='fw_qr_claim':
      q=s.qr.get(a['p_id'])
      if not q or q['sec']!=a.get('p_secret') or q['used']: return {'error':'QR_EXPIRED'}
      if not q['user']: return {'pending':True}
      q['used']=True; return s.newsess(q['user'])
    if fn=='fw_ping': return {'ok':True}
    if fn=='fw_report': s.errors=getattr(s,'errors',[])+a.get('p_rows',[]); return {'ok':True}
    raise Exception('unknown '+fn)
M=Mock()
async def route(route):
  req=route.request; fn=req.url.split('/rpc/')[1]
  try: body=M.call(fn,json.loads(req.post_data or '{}')); await route.fulfill(status=200,content_type='application/json',body=json.dumps(body))
  except Exception as e: await route.fulfill(status=400,content_type='application/json',body=json.dumps({'message':str(e)}))

import json,uuid,hashlib,secrets,time
class Mock:
  def __init__(s): s.users={};s.ws={};s.sess={};s.recs={};s.seq=0;s.imgs={};s.qr={};s.calls=[]
  def me(s,t):
    u=s.sess.get(t)
    if not u: raise Exception('SESSION_INVALID')
    return s.users[u]
  def uj(s,u): return {'id':u['id'],'username':u['username'],'displayName':u['dn'],'role':u['role'],'ws':u['ws'],'wsName':s.ws[u['ws']]}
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
    if fn=='fw_members': u=s.me(a['p_token']); return [{'id':x['id'],'username':x['username'],'displayName':x['dn'],'role':x['role'],'lastSeen':None} for x in s.users.values() if x['ws']==u['ws']]
    if fn=='fw_add_member':
      u=s.me(a['p_token'])
      if u['role']!='admin': raise Exception('ADMIN_ONLY')
      uid=str(uuid.uuid4()); s.users[uid]={'id':uid,'username':a['p_username'].lower(),'dn':a['p_display'],'pw':a['p_password'],'role':a.get('p_role','user'),'ws':u['ws']}; return {'id':uid}
    if fn=='fw_push':
      u=s.me(a['p_token']); n=0
      for r in a['p_rows']:
        if r['coll'] not in ('projects','budgetItems','vendors','invoices','receivables','pettyCash','recurring','rentals','cheques','contracts','wealth'): continue
        k=(u['ws'],r['coll'],r['id']); cur=s.recs.get(k)
        if not cur or r['updated_at']>cur['upd']:
          s.seq+=1; s.recs[k]={'coll':r['coll'],'data':r['data'],'upd':r['updated_at'],'seq':s.seq}; n+=1
      return {'applied':n}
    if fn=='fw_pull':
      u=s.me(a['p_token']); since=a.get('p_since') or 0; lim=a.get('p_limit') or 500
      rows=sorted([v for k,v in s.recs.items() if k[0]==u['ws'] and v['seq']>since],key=lambda v:v['seq'])[:lim]
      return {'rows':[{'coll':v['coll'],'data':v['data']} for v in rows],'last':rows[-1]['seq'] if rows else since,'more':len(rows)==lim}
    if fn=='fw_img_names': u=s.me(a['p_token']); return [k[1] for k in s.imgs if k[0]==u['ws']]
    if fn=='fw_img_put': u=s.me(a['p_token']); s.imgs.setdefault((u['ws'],a['p_name']),a['p_b64']); return {'ok':True}
    if fn=='fw_img_get': u=s.me(a['p_token']); return {'b64':s.imgs[(u['ws'],a['p_name'])]}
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

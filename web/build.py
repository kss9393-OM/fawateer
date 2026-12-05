"""يبني ملف الواجهة الموحّد ويضعه في برنامج وندوز وتطبيق أندرويد."""
import base64,json,os,shutil
H=os.path.dirname(os.path.abspath(__file__));V=os.path.join(H,'vendor')
uni=json.load(open(os.path.join(V,'fonts','unicode.json')))
css='/* IBM Plex Sans Arabic — SIL Open Font License 1.1 */\n'
for sub in ['arabic','latin']:
  for w in [400,500,600,700]:
    b=base64.b64encode(open(os.path.join(V,'fonts',f'ibm-plex-sans-arabic-{sub}-{w}-normal.woff2'),'rb').read()).decode()
    css+=f'@font-face{{font-family:"Plex Arabic";font-style:normal;font-weight:{w};font-display:swap;src:url(data:font/woff2;base64,{b}) format("woff2");unicode-range:{uni[sub]}}}\n'
rd=lambda n:open(os.path.join(V,n),encoding='utf-8').read().replace('</script','<\\/script')
BUILD=int(os.environ.get('BUILD') or open(os.path.join(H,'BUILD')).read().strip())
s=open(os.path.join(H,'src.html'),encoding='utf-8').read().replace('__BUILD__',str(BUILD))
s=s.replace('/*__FONTS__*/',css,1).replace('/*__JSZIP__*/',rd('jszip.min.js'),1).replace('/*__QRGEN__*/',rd('qrcode.js'),1).replace('/*__JSQR__*/',rd('jsQR.js'),1)
os.makedirs(os.path.join(H,'dist'),exist_ok=True)
open(os.path.join(H,'dist','index.html'),'w',encoding='utf-8').write(s)
mob=s.replace('<script>/*__JSZIP__*/','',1) if False else s.replace('<body>','<body>\n<script src="capacitor.js"></script>',1)
targets=[(os.path.join(H,'..','desktop','app','index.html'),s),(os.path.join(H,'..','mobile','www','index.html'),mob)]
for p,c in targets:
  os.makedirs(os.path.dirname(p),exist_ok=True);open(p,'w',encoding='utf-8').write(c)
capjs=os.path.join(H,'..','mobile','node_modules','@capacitor','core','dist','capacitor.js')
if os.path.exists(capjs):shutil.copy(capjs,os.path.join(H,'..','mobile','www','capacitor.js'))
json.dump({'build':BUILD},open(os.path.join(H,'..','desktop','app','build.json'),'w'))
print('built',len(s.encode()),'build',BUILD)

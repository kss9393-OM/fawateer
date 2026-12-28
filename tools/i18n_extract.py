#!/usr/bin/env python3
# استخراج نصوص الواجهة العربية من web/src.html إلى i18n/keys.json (ثابتة) و i18n/tpl.json (قوالب فيها {0}، {1}...)
import re, json, sys
s = open('web/src.html', encoding='utf8').read()
# مناطق ليست واجهة: محلل الإدخال الصوتي، والتعليقات، وقوالب العارض المنفصلة
a = s.index("const AR_DIG="); b = s.index("async function vcListen(")
s = s[:a] + s[b:]
s = re.sub(r'/\*[\s\S]*?\*/', ' ', s)
s = re.sub(r'<!--[\s\S]*?-->', ' ', s)
# أنماط التعابير النمطية التي تحوي عربياً (للقراءة لا للعرض)
s = re.sub(r'/(?:[^/\n\\]|\\.){0,400}?[\u0600-\u06FF](?:[^/\n\\]|\\.){0,400}?/[gimsuy]*(?=[.,;)\]}]|\.test|\.exec)', ' ', s)
A = '\u0600-\u06FF\u0750-\u077F'
W = rf'[{A}](?:[{A}\s\u060C\u061B\u061F«»:.,()\-–/%0-9+!؟]*[{A}»)!؟])?'
EXPR = r'\$\{(?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*\}'
seg = set(); tpl = set()
# قوالب: تسلسل من نص عربي وتعابير ${...} داخل السطر نفسه
for m in re.finditer(rf'(?:{EXPR}\s*)?{W}(?:\s*{EXPR}\s*(?:{W})?)+|{EXPR}\s*{W}', s):
    t = m.group(0); n = [0]
    def ph(_):
        k = '{%d}' % n[0]; n[0] += 1; return k
    k = re.sub(EXPR, ph, t).strip()
    k = re.sub(r'\s+', ' ', k)
    if re.search(f'[{A}]', k) and '{0}' in k and len(k) < 300:
        tpl.add(k)
for m in re.finditer(W, s):
    k = re.sub(r'\s+', ' ', m.group(0)).strip()
    if k: seg.add(k)
# أزل ما هو رموز فقط
seg = sorted(x for x in seg if re.search(f'[{A}]{{2,}}', x) or len(x) == 1 and False)
tpl = sorted(tpl)
json.dump(seg, open('i18n/keys.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
json.dump(tpl, open('i18n/tpl.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
print('segments', len(seg), 'chars', sum(map(len, seg)), '| templates', len(tpl), 'chars', sum(map(len, tpl)))

#!/usr/bin/env python3
# يبني i18n/en.json من i18n/en_strings.tsv و i18n/en_templates.tsv (عربي<TAB>إنجليزي)، ويبيّن ما لم يُترجم بعد
import json, re, subprocess
subprocess.run(['python3', 'tools/i18n_extract.py'], check=True, capture_output=True)
def load(f):
    d = {}
    for ln in open(f, encoding='utf8'):
        ln = ln.rstrip('\n')
        if '\t' in ln: k, v = ln.split('\t', 1); d[k] = v
    return d
s = load('i18n/en_strings.tsv'); t = load('i18n/en_templates.tsv')
bad = [k for k, v in t.items() if sorted(re.findall(r'\{\d\}', k)) != sorted(re.findall(r'\{\d\}', v))]
json.dump({'s': s, 't': t}, open('i18n/en.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
keys = json.load(open('i18n/keys.json', encoding='utf8')); tpls = json.load(open('i18n/tpl.json', encoding='utf8'))
ms = [k for k in keys if k not in s and k != 'ال' and not re.fullmatch(r'[٠-٩۰-۹]+', k)]; mt = [k for k in tpls if k not in t]
open('i18n/missing.txt', 'w', encoding='utf8').write('\n'.join(ms + ['--- templates ---'] + mt))
print('strings', len(s), 'templates', len(t), '| untranslated', len(ms), 'strings,', len(mt), 'templates (i18n/missing.txt) | placeholder mismatch', bad)

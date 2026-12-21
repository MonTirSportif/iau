#!/usr/bin/env python3
"""Met à jour js/search-index*.js depuis les pages (parties <section id>), en gardant l'ordre et les autres entrées.
Usage, depuis la racine du site : python3 outils-dev/index_recherche.py"""
import re, json, html, os
def txt(t):
    t = re.sub(r'<(script|style|svg|select|noscript)\b.*?</\1>', ' ', t, flags=re.S)
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', t))).strip()
def page(f):
    t = open(f, encoding='utf-8').read(); m = t[t.index('<main'):t.index('</main>')]
    s = []
    for x in re.finditer(r'<section id="([^"]+)"[^>]*>(.*?)</section>', m, re.S):
        h = re.search(r'<h2[^>]*>(.*?)</h2>', x[2], re.S)
        if h: s.append((x[1], txt(h[1]), txt(x[2])[:400]))
    d = re.search(r'<meta name="description" content="([^"]*)"', t)
    return txt(re.search(r'<h1[^>]*>(.*?)</h1>', t, re.S)[1]), html.unescape(d[1]) if d else '', s
for l in ['', 'en', 'de', 'es', 'it', 'pt']:
    p = 'js/search-index%s.js' % ('-' + l if l else ''); t = open(p, encoding='utf-8').read()
    a = t.index('[{'); b = t.rindex('}]') + 2; D = json.loads(t[a:b]); pre = l + '/' if l else ''
    U = []
    for d in D:
        f = d['u'].split('#')[0]
        if f not in U: U.append(f)
    if pre + 'outils/commandements.html' not in U: U.append(pre + 'outils/commandements.html')
    out = []; n = 0
    for f in U:
        old = [d for d in D if d['u'].split('#')[0] == f]
        if not os.path.exists(f): continue
        h1, desc, S = page(f); ids = {s[0] for s in S}
        base = [d for d in old if '#' not in d['u']] or [{'u': f, 't': h1, 'p': 'Page', 'x': desc}]
        src = open(f, encoding='utf-8').read()
        autres = [d for d in old if '#' in d['u'] and d['u'].split('#')[1] not in ids and 'id="%s"' % d['u'].split('#')[1] in src]
        sec = [{'u': f + '#' + i, 't': h, 'p': base[0]['t'], 'x': x} for i, h, x in S]
        n += len(base + sec + autres) - len(old); out += base + sec + autres
    open(p, 'w', encoding='utf-8').write(t[:a] + json.dumps(out, ensure_ascii=False) + t[b:]); print(l or 'fr', len(D), '->', len(out))

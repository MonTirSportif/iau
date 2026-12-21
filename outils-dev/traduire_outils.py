#!/usr/bin/env python3
"""Fabrique les outils traduits (en, de, es, it, pt) à partir des outils français.

    python3 outils-dev/traduire_outils.py            (depuis la racine du dépôt)
    python3 outils-dev/traduire_outils.py --manque   (liste les textes sans traduction)

On modifie toujours outils/*.html (français), puis on relance : le contenu et le script de chaque page
traduite sont refaits. Les traductions sont dans outils_textes.txt (fr ¦ en ¦ de ¦ es ¦ it ¦ pt).
L'en-tête, le menu et le pied de page viennent de la page traduite existante.
"""
import html, os, re, sys
ICI = os.path.dirname(os.path.abspath(__file__)); L = ['en', 'de', 'es', 'it', 'pt']
OUTILS = ['minuterie', 'commandements', 'feuille-de-marque', 'carnet', 'plan-de-saison']
LIT = re.compile(r"'((?:[^'\\\n]|\\.)*)'"); ATT = re.compile(r'\b(placeholder|title|aria-label)="([^"]*)"')
def utile(s): return re.search(r'[A-Za-zÀ-ÿ]{2}', s) is not None
def dico():
    d = {}
    p = ICI + '/outils_textes.txt'
    if os.path.exists(p):
        for li in open(p, encoding='utf-8'):
            if li.startswith('#') or '¦' not in li: continue
            c = [x.strip().replace('␣', ' ') for x in li.rstrip('\n').split('¦')]
            assert len(c) == 6, li
            d[c[0]] = dict(zip(L, c[1:]))
    return d
def htm(t, f):
    """Applique f à chaque texte visible (nœuds de texte, placeholder, title, aria-label)."""
    sv = []; t = re.sub(r'<svg.*?</svg>', lambda m: sv.append(m[0]) or '<svg%d>' % (len(sv) - 1), t, flags=re.S)
    t = ATT.sub(lambda m: '%s="%s"' % (m[1], f(m[2])), t)
    t = re.sub(r'(^|>)([^<>]+)(?=<|$)', lambda m: m[1] + f(m[2]), t)
    return re.sub('<svg(\\d+)>', lambda m: sv[int(m[1])], t)
def js(t, f):
    def g(m):
        s = m[1]
        if '<' in s or '>' in s: return "'" + htm(s, f) + "'"
        return "'" + f(s) + "'"
    return LIT.sub(g, t)
def coupe(t):
    i = t.index('<main'); j = t.index('</main>') + 7; k = t.rindex('<script>'); e = t.index('</script>', k)
    return i, j, k, e
CODE = re.compile(r"^[a-z0-9_#.:;%\[\]=\-/,*(){}|+&!?\\\s]*$|^(mts-|iau:|https?:|fm-|cs-|ps-|cm-|mt-|\.|#)|T00:00:00|[Uu]tterance|speechSynthesis|^(Space|BACKSPACE|DELETE|X|M)$|^Mts|text/csv")
CLE = {'séances', 'compétitions'}
def segments(t, jsq):
    out = []
    def f(s):
        x = s.strip()
        if utile(x) and x not in out: out.append(x)
        return s
    if not jsq: htm(t, f)
    else:
        def h(s):
            x = s.strip()
            if utile(x) and x not in out and (x in CLE or x in DF or not CODE.search(x)): out.append(x)
            return s
        js(t, h)
    return out
DF = set()
if __name__ == '__main__':
    d = dico(); DF.update(d); manque = []
    for o in OUTILS:
        fr = open('outils/%s.html' % o, encoding='utf-8').read(); i, j, k, e = coupe(fr); M, S = fr[i:j], fr[k:e]
        manque += ['%s ¦ %s' % (o, s) for s in segments(M, 0) + segments(S, 1) if s not in d and 'montirsportif.com/' not in s and not re.match('^(\\d+ \\d+)?\" ', s)]
        if '--manque' in sys.argv: continue
        for l in L:
            p = '%s/outils/%s.html' % (l, o); t = open(p, encoding='utf-8').read(); a, b, c, q = coupe(t)
            def f(s):
                x = s.strip()
                if x not in d or (s == x and re.match('^[a-z]+$', x)): return s  # mot de code, pas un texte
                return s.replace(x, d[x][l])
            m = htm(M, f).replace('src="../img/', 'src="../../img/').replace('https://iau.montirsportif.com/outils/', 'https://iau.montirsportif.com/%s/outils/' % l)
            s = js(S, f).replace("GUIDE+'/mon-espace", "GUIDE+'/%s/mon-espace" % l)
            st = ''.join(re.findall(r'<style>.*?</style>\n?', fr, re.S)); tete = t[:a]
            tete = re.sub(r'(?:<style>.*?</style>\s*)+', lambda _: st, tete, count=1, flags=re.S)
            u = tete + m + t[b:c] + s + t[q:]
            # langue des voix et des dates
            loc = {'en': 'en-GB', 'de': 'de-DE', 'es': 'es-ES', 'it': 'it-IT', 'pt': 'pt-PT'}[l]
            u = u.replace("u.lang='fr-FR'", "u.lang='%s'" % loc).replace('/^fr/i', '/^%s/i' % l)
            if 'compte-sync' in fr and 'compte-sync' not in u:
                src = re.search(r'<script src="\.\./(js/compte-sync\.js[^"]*)"></script>\n?', fr)[1]
                n = u.rindex('<script>'); u = u[:n] + '<script src="../../%s"></script>\n' % src + u[n:]
            u = re.sub(r'(</(?:a|b|em|strong)>) ,', r'\1,', u).replace('10 : <b', '10: <b')  # pas d'espace avant la virgule ou les deux-points
            open(p, 'w', encoding='utf-8').write(u)
    if manque: print('\n'.join(manque)); print(len(manque), 'textes sans traduction')

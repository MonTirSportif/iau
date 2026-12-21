#!/usr/bin/env python3
"""Schémas du site Arbalète, au format téléphone (360 de large), dans les 6 langues.

    python3 outils-dev/schemas.py          (depuis la racine du dépôt)

Les textes sont dans schemas_textes.txt (une ligne par texte : clé ¦ fr ¦ en ¦ de ¦ es ¦ it ¦ pt).
Chaque schéma est une balise <figure data-schema="nom"> dans les pages : le script la remplace par
le dessin à jour, dans la langue de la page. Pour modifier un texte ou un dessin : changer ici, relancer.
"""
import glob, html, os, re
ICI = os.path.dirname(os.path.abspath(__file__)); L = ['fr', 'en', 'de', 'es', 'it', 'pt']
TX = {}
for li in open(ICI + '/schemas_textes.txt', encoding='utf-8'):
    if li.startswith('#') or not li.strip(): continue
    c = [x.strip() for x in li.rstrip('\n').split('¦')]
    assert len(c) == 7, li
    TX[c[0]] = dict(zip(L, c[1:]))
V, O, B, G, R, N, J = '#12938a', '#e0601f', '#2c6fb7', '#5a6676', '#d93025', '#1b2430', '#d9a400'
W = 360


class D:
    def __init__(s, nom, lg): s.o = []; s.n = nom; s.l = lg
    def t(s, k): return TX[k if '.' in k else s.n + '.' + k][s.l]
    def a(s, x): s.o.append(x)
    def dec(s, x): return x if s.l == 'en' else x.replace('.', ',')
    def txt(s, x, y, t, sz=14, an='start', w=None, b=False, c='currentColor', lh=1.3):
        """Texte sur plusieurs lignes si besoin ; rend l'ordonnée de la dernière ligne."""
        w = w or W; m = max(6, int(w / (sz * (.56 if b else .53)))); lig = ['']
        for mot in t.split(' '):
            if len(lig[-1]) + len(mot) + 1 > m and lig[-1]: lig.append(mot)
            else: lig[-1] = (lig[-1] + ' ' + mot).strip()
        for i, g in enumerate(lig):
            s.a('<text x="%g" y="%g" font-size="%g" text-anchor="%s"%s fill="%s">%s</text>' % (x, y + i * sz * lh, sz, an, ' font-weight="700"' if b else '', c, html.escape(g, False)))
        return y + (len(lig) - 1) * sz * lh
    def rect(s, x, y, w, h, c='none', r=8, st=None, sw=2): s.a('<rect x="%g" y="%g" width="%g" height="%g" rx="%g" fill="%s"%s/>' % (x, y, w, h, r, c, ' stroke="%s" stroke-width="%g"' % (st, sw) if st else ''))
    def cir(s, x, y, r, c='none', st=None, sw=1): s.a('<circle cx="%g" cy="%g" r="%g" fill="%s"%s/>' % (x, y, r, c, ' stroke="%s" stroke-width="%g"' % (st, sw) if st else ''))
    def titre(s): return s.txt(180, 22, s.t('t'), 16, 'middle', 340, True) + 14
    def coche(s, x, y, ok, z=1):
        s.a('<path d="M%g %gl%g %gl%g %g" fill="none" stroke="%s" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>' % (x - 6 * z, y, 4 * z, 5 * z, 8 * z, -10 * z, V) if ok else
            '<path d="M%g %gl%g %gM%g %gl%g %g" fill="none" stroke="%s" stroke-width="3" stroke-linecap="round"/>' % (x - 5 * z, y - 5 * z, 10 * z, 10 * z, x + 5 * z, y - 5 * z, -10 * z, 10 * z, R))
    def blason(s, x, y, r, reduit=False):
        cs = ['#fff', '#fff', N, N, '#2f7fd1', '#2f7fd1', '#e53935', '#e53935', '#f6c443', '#f6c443']
        if reduit: cs = cs[5:]
        for i, c in enumerate(cs): s.cir(x, y, r * (1 - i / len(cs)), c, '#fff' if c == N else N, .6)
    def fleche(s, x, y, h=12): s.a('<path d="M%g %gv%gm-5 -5l5 5l5 -5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>' % (x, y, h))
    def fin(s, y):
        return ('<figure class="fig vz" data-schema="%s" style="margin:1rem 0"><svg style="display:block;width:100%%;max-width:440px;height:auto;margin:0 auto" viewBox="0 0 %d %d" role="img" aria-label="%s" font-family="Luciole,system-ui,-apple-system,Segoe UI,Roboto,sans-serif" fill="currentColor" xmlns="http://www.w3.org/2000/svg">%s</svg><figcaption>%s</figcaption></figure>'
                % (s.n, W, round(y), html.escape(s.t('t'), True), ''.join(s.o), html.escape(s.t('f'), False)))


def jours(d):
    y = d.titre()
    for k, c in (('a', V), ('b', B), ('c', O)):
        h0 = y; i = len(d.o); d.a('')
        y2 = d.txt(24, y + 22, d.t(k), 15, b=True, c=c); y2 = d.txt(24, y2 + 21, d.t(k + '1'), 14, w=316); y2 = d.txt(24, y2 + 20, d.t(k + '2'), 14, w=316)
        d.o[i] = '<rect x="10" y="%g" width="340" height="%g" rx="8" fill="none" stroke="%s" stroke-width="1.5"/><rect x="10" y="%g" width="5" height="%g" rx="2" fill="%s"/>' % (y, y2 + 14 - y, c, y, y2 + 14 - y, c)
        y = y2 + 14
        if k != 'c': d.fleche(180, y + 4); y += 22
    return d.fin(y + 6)


def volee(d):
    y = d.titre()
    for k, k2, c in (('a', 'a1', R), ('b', 'b1', '#1e8a3c'), ('c', 'c1', '#f2b705'), ('d', 'a1', R), ('e', 'e1', None)):
        d.rect(10, y, 340, 50, 'none', 8, G, 1); d.cir(36, y + 25, 14, c or 'none', G if not c else None, 2)
        d.txt(62, y + 21, d.t(k), 15, w=280, b=True); d.txt(62, y + 40, d.t(k2), 13.5, w=286); y += 56
    y += 4; i = len(d.o); d.a(''); y2 = d.txt(46, y + 21, d.t('s'), 13.5, w=296, b=True, c=R)
    d.o[i] = '<rect x="10" y="%g" width="340" height="%g" rx="8" fill="none" stroke="%s" stroke-width="2"/><path d="M28 %gl11 19h-22z" fill="none" stroke="%s" stroke-width="2" stroke-linejoin="round"/><path d="M28 %gv6m0 3v1" stroke="%s" stroke-width="2"/>' % (y, y2 + 12 - y, R, y + 9, R, y + 15, R)
    return d.fin(y2 + 18)


def tenue(d):
    y = d.titre(); s = 'stroke="%s" stroke-width="1.5"' % N
    d.a('<g transform="translate(-36 %g) scale(.8)">' % (y - 32))
    d.a('<circle cx="270" cy="70" r="22" fill="#f1d3b8" %s/><path d="M244 56q26-26 52 0zM290 56h22v5h-22z" fill="%s"/><rect x="256" y="66" width="28" height="7" rx="3" fill="none" %s/><path d="M232 104l-22 92M308 104l22 92" stroke="%s" stroke-width="19" stroke-linecap="round"/><path d="M232 104l-22 92M308 104l22 92" stroke="#fff" stroke-width="16" stroke-linecap="round"/><path d="M232 98h76l6 110h-88z" fill="#fff" %s/><circle cx="208" cy="202" r="8" fill="#f1d3b8" %s/><circle cx="332" cy="202" r="8" fill="#f1d3b8" %s/><path d="M226 211h88l-4 150h-34l-6-120-6 120h-34z" fill="#fff" %s/><rect x="226" y="204" width="88" height="8" fill="%s"/><path d="M228 361h34v12h-40zM278 361h34l6 12h-40z" fill="%s"/>' % (s, V, s, N, s, s, s, s, N, N))
    d.a('</g>'); o = lambda x, z: (x * .8 - 36, z * .8 + y - 32)
    P = [('1', 270, 46, 330, 40, V), ('2', 282, 70, 356, 78, V), ('3', 248, 72, 176, 60, V), ('4', 262, 145, 160, 130, V), ('5', 332, 202, 380, 190, R), ('6', 306, 208, 380, 240, V), ('7', 245, 290, 160, 290, R), ('8', 300, 368, 380, 350, V)]
    for n, x1, y1, x2, y2, c in P:
        a, b = o(x1, y1); e, f = o(x2, y2)
        d.a('<path d="M%g %gL%g %g" stroke="%s" stroke-width="1.5"/>' % (a, b, e, f, c)); d.cir(a, b, 3, c); d.cir(e, f, 11, c); d.txt(e, f + 5, n, 13, 'middle', b=True, c='#fff')
    y += 290
    for n, *_, c in P:
        d.cir(24, y - 5, 11, c); d.txt(24, y, n, 13, 'middle', b=True, c='#fff'); y = d.txt(44, y, d.t(n), 14, w=306) + 27
    y = d.txt(14, y, d.t('p'), 13.5, w=336)
    return d.fin(y + 10)


def ouinon(d):
    y = d.titre()
    for k, c in (('o', V), ('n', R)):
        d.rect(10, y, 340, 30, c); d.txt(180, y + 21, d.t(k), 15, 'middle', b=True, c='#fff'); y += 52
        for i in '12345':
            d.coche(26, y - 5, k == 'o'); y = d.txt(46, y, d.t(k + i), 14, w=304) + 26
        y -= 6
    return d.fin(y - 4)


def c18(d):
    y = d.titre() + 62
    for x, z in ((180, y), (115, y + 112), (245, y + 112)): d.blason(x, z, 60)
    b = y + 186; d.a('<path d="M115 %gh130M115 %gv10M245 %gv10" stroke="currentColor" stroke-width="1.5"/>' % (b, b - 5, b - 5)); d.txt(180, b + 18, '260 mm', 14, 'middle'); y = b + 44
    for i in '123': d.cir(20, y - 5, 4, V); y = d.txt(34, y, d.t(i), 14, w=316) + 24
    return d.fin(y - 12)


def ir900(d):
    y = d.titre(); u = {'fr': ('2 h', '1 h 45', '1 h 30'), 'de': ('2 Std.', '1 Std. 45', '1 Std. 30')}.get(d.l, ('2 h', '1 h 45', '1 h 30'))
    for i, (m, c) in enumerate((('65 m', V), ('50 m', B), ('35 m', O))):
        d.rect(10, y, 340, 46, c); d.txt(26, y + 30, m, 19, b=True, c='#fff'); d.txt(338, y + 29, d.t('d') + ' ' + u[i], 14, 'end', b=True, c='#fff'); y += 46
        if i < 2: d.fleche(110, y + 6, 14); d.txt(180, y + 19, d.t('r') + (' : ' if d.l == 'fr' else ': ') + ('45' if i == 0 else '30') + ' min', 14, 'middle'); y += 27
    y = d.txt(14, y + 26, d.t('n'), 13.5, w=334) + 72
    d.blason(95, y, 52)
    for x, z in ((265, y - 24), (238, y + 24), (292, y + 24)): d.blason(x, z, 25, True)
    y += 76; a = d.txt(95, y, d.t('x'), 13, 'middle', 158); b = d.txt(265, y, d.t('y'), 13, 'middle', 158)
    return d.fin(max(a, b) + 12)


def cible(d, z, noir, lignes, mouche):
    y = d.titre() + 104; r = 98
    d.rect(180 - 112, y - 112, 224, 224, '#fff', 2, G, 1)
    for i in range(10):
        q = r * (1 - i / 10); c = q <= r * noir + .5
        if c and not getattr(d, 'n0', 0): d.cir(180, y, r * noir, N); d.n0 = 1
        d.cir(180, y, max(q, 2), 'none', '#fff' if c else N, .9)
    if mouche: d.cir(180, y, 3.4, '#fff')
    y += 138
    for a, b in lignes:
        d.txt(20, y, a, 14, w=190); d.txt(340, y, b, 14, 'end', b=True); d.a('<path d="M20 %gh320" stroke="%s" stroke-width=".6" opacity=".6"/>' % (y + 8, G)); y += 27
    d.txt(180, y + 2, d.t('mc.1'), 14, 'middle', b=True, c=V)
    return d.fin(y + 12)


def m10(d): f = d.dec; return cible(d, 45.5, 30.5 / 45.5, [(d.t('mc.z'), 'Ø ' + f('45.5') + ' mm'), (d.t('mc.v'), 'Ø ' + f('30.5') + ' mm'), ('10', 'Ø ' + f('0.5') + ' mm'), (d.t('mc.c'), '100 × 100 mm'), (d.t('mc.h'), '140 ± 20 cm')], False)
def m30(d): return cible(d, 114, 90 / 114, [(d.t('mc.z'), 'Ø 114 mm'), (d.t('mc.v'), 'Ø 90 mm'), ('10', 'Ø 6 mm'), (d.t('mc.m'), 'Ø 2 mm'), (d.t('mc.c'), '200 × 200 mm'), (d.t('mc.h'), '140 ± 20 cm')], True)


def d10(d):
    y = d.titre()
    for a, b, w, c in (('1', '2', 340, V), ('3', '4', 227, B)):
        d.txt(12, y + 16, d.t(a), 14, b=True, c=c); d.rect(10, y + 24, w, 38, c); d.txt(20, y + 48, d.t(b), 14, w=330, b=True, c='#fff'); y += 76
    return d.fin(y - 4)


def d30(d):
    y = d.titre()
    d.rect(10, y, 340, 54, V); d.txt(180, y + 23, d.t('1'), 16, 'middle', b=True, c='#fff'); d.txt(180, y + 43, d.t('2'), 14, 'middle', c='#fff'); y += 54
    d.fleche(90, y + 8, 14); d.txt(180, y + 21, d.t('3'), 14, 'middle'); y += 32
    d.rect(10, y, 340, 54, B); d.txt(180, y + 23, d.t('4'), 16, 'middle', b=True, c='#fff'); d.txt(180, y + 43, d.t('2'), 14, 'middle', c='#fff')
    return d.fin(y + 60)


def mp(d):
    y = d.titre()
    for k, n, m, c in (('q', None, 0, G), ('8', 16, 0, V), ('4', 8, 26, V), ('2', 4, 52, V)):
        d.rect(10 + m, y, 340 - 2 * m, 48, c); d.txt(180, y + 21, d.t(k), 15, 'middle', b=True, c='#fff'); d.txt(180, y + 40, d.t('q1') if n is None else '%d %s' % (n, d.t('s')), 13.5, 'middle', c='#fff'); y += 48
        if k != '2': d.fleche(180, y + 4); y += 21
    d.fleche(95, y + 4); d.fleche(265, y + 4); y += 21
    for x, a, b, c in ((10, 'w', 'g', '#8a6a00'), (185, 'l', 'b', '#8a4b16')):
        d.rect(x, y, 165, 52, 'none', 8, c, 2); d.txt(x + 82, y + 22, d.t(a), 13.5, 'middle', 160); d.txt(x + 82, y + 42, d.t(b), 15, 'middle', b=True)
    return d.fin(y + 58)


def cotes(d):
    y = d.titre()
    for k, c, l, n in (('m', V, (('1', 760), ('2', 630), ('3', 75)), '7'), ('e', O, (('4', 900), ('1', 760), ('5', 300), ('6', 150), ('3', 60)), '8')):
        d.txt(12, y + 14, d.t(k), 15.5, b=True, c=c); y += 34
        for a, v in l:
            d.txt(12, y, d.t(a), 13.5, w=350); d.rect(12, y + 6, v * .285, 13, c, 3); d.txt(12 + v * .285 + 7, y + 17, '%d mm' % v, 13.5, b=True); y += 41
        y = d.txt(12, y, d.t(n), 13.5, w=340) + 16
    return d.fin(y - 4)


def trait(d):
    y = d.titre(); d.txt(12, y + 14, d.t('a'), 15, b=True, c=V)
    d.rect(60, y + 28, 200, 18, V, 4); d.a('<path d="M260 %gh30l10 3l-10 3h-30z" fill="%s"/>' % (y + 34, V)); y += 72
    for k in ('a1', 'a2'): y = d.txt(12, y, d.t(k), 14, w=340) + 22
    d.txt(12, y + 12, d.t('b'), 15, b=True, c=O)
    d.rect(50, y + 32, 260, 8, O, 3); d.a('<path d="M310 %gh8l16 6l-16 6h-8zM50 %gl-14 -8h30l12 8zM50 %gl-14 8h30l12 -8z" fill="%s"/>' % (y + 30, y + 33, y + 39, O)); y += 72
    for k in ('b1', 'b2', 'b3'): y = d.txt(12, y, d.t(k), 14, w=340) + 22
    return d.fin(y - 10)


def comp(d):
    y = d.titre(); d.rect(196, y, 72, 28, V); d.rect(276, y, 74, 28, O); d.txt(232, y + 19, 'Match', 14, 'middle', b=True, c='#fff'); d.txt(313, y + 19, 'Field', 14, 'middle', b=True, c='#fff'); y += 52
    for i, (m, f) in enumerate(((1, 0), (1, 0), (1, 0), (1, 0), (1, 1), (None, 1))):
        d.txt(12, y, d.t(str(i + 1)), 14, w=184)
        for x, v in ((232, m), (313, f)):
            if v is None: d.txt(x, y, '–', 16, 'middle')
            else: d.coche(x, y - 5, v, 1.1)
        d.a('<path d="M12 %gh338" stroke="%s" stroke-width=".6" opacity=".6"/>' % (y + 11, G)); y += 32
    return d.fin(y - 12)


def genou(d):
    y = d.titre()
    for x, k, c in ((14, '1', V), (206, '2', O)):
        d.rect(x, y, 140, 50, 'none', 10, c); d.txt(x + 70, y + 30, '25 × 35 × 15 cm', 13.5, 'middle')
        d.rect(x, y + 60, 140, 50 if k == '1' else 42, 'none', 10 if k == '1' else 21, c); d.txt(x + 70, y + (90 if k == '1' else 86), '25 × 35 × 15 cm' if k == '1' else 'Ø 18, L 25 cm', 13.5, 'middle')
        z = d.txt(x + 70, y + 134, d.t(k), 14, 'middle', 164, True)
    d.txt(180, y + 60, d.t('o'), 14, 'middle', b=True)
    y = d.txt(180, y + 176, d.t('3'), 13.5, 'middle', 340)
    return d.fin(y + 12)


def visee(d):
    y = d.titre() + 74; m = 0
    for x, dx, k, c in ((92, 0, '1', V), (268, 12, '2', O)):
        d.cir(x, y, 66, '#fff'); d.cir(x, y, 66, 'none', 'currentColor', 8); d.cir(x + dx, y, 39, 'none', c, 6); d.cir(x + dx * 1.6, y, 22, N); d.coche(x, y + 94, k == '1', 1.5)
        m = max(m, d.txt(x, y + 126, d.t(k), 13.5, 'middle', 166))
    return d.fin(m + 12)


F = dict(jours=jours, volee=volee, tenue=tenue, ouinon=ouinon, c18=c18, ir900=ir900, m10=m10, m30=m30, d10=d10, d30=d30, mp=mp, cotes=cotes, trait=trait, comp=comp, genou=genou, visee=visee)
if __name__ == '__main__':
    n = 0
    for f in glob.glob('**/*.html', recursive=True):
        lg = f[:2] if f[2:3] in '/\\' and f[:2] in L else 'fr'; t = open(f, encoding='utf-8').read()
        u = re.sub(r'<figure[^>]*data-schema="(\w+)".*?</figure>', lambda m: F[m[1]](D(m[1], lg)), t, flags=re.S)
        n += len(re.findall('data-schema=', u))
        if u != t: open(f, 'w', encoding='utf-8').write(u)
    print(n, 'schémas')

# -*- coding: utf-8 -*-
"""Controle de traduction : les nombres doivent etre les memes des deux cotes."""
import re, sys, collections

def nombres(chemin, langue):
    t = open(chemin, encoding='utf-8').read()
    t = t.replace(' ', ' ').replace(' ', ' ')
    if langue == 'fr':
        # milliers separes par une espace, decimale a la virgule
        for _ in range(3):
            t = re.sub(r'(?<=\d) (?=\d\d\d(?!\d))', '', t)
        t = re.sub(r'(?<=\d),(?=\d)', '.', t)
    else:
        t = re.sub(r'(?<=\d),(?=\d\d\d(?!\d))', '', t)
    bruts = re.findall(r'\d+(?:\.\d+)?', t)
    c = collections.Counter()
    for b in bruts:
        c[float(b)] += 1
    return c

a, b = nombres(sys.argv[1], 'fr'), nombres(sys.argv[2], 'en')
manquants = {k: a[k] - b.get(k, 0) for k in a if a[k] != b.get(k, 0)}
ajoutes  = {k: b[k] - a.get(k, 0) for k in b if b[k] != a.get(k, 0)}
print('%-28s FR %4d valeurs distinctes / %4d occurrences'
      % (sys.argv[1].split('/')[-1], len(a), sum(a.values())))
print('%-28s EN %4d valeurs distinctes / %4d occurrences'
      % (sys.argv[2].split('/')[-1], len(b), sum(b.values())))
ecarts = sorted(set(manquants) | set(ajoutes))
if not ecarts:
    print('  -> aucun ecart : tous les nombres concordent')
else:
    print('  -> %d valeurs a verifier (FR puis EN) :' % len(ecarts))
    for v in ecarts:
        print('     %-12s FR x%-3d  EN x%-3d' % (('%g' % v), a.get(v, 0), b.get(v, 0)))

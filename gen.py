"""Builds index.html from template.html + the merged kit's puzzle data (kit/puzzles.py, kit/rules.py).
Answers are COMPUTED from the rule predicates, then cross-checked against kit/final_keys.json (the PDF kit's keys).
Run: python3 gen.py"""
import json, sys
sys.path.insert(0, 'kit')
import puzzles, rules
ORDER = ['C1', 'C4', 'C3', 'C6', 'C2', 'C5', 'C7', 'C8', 'C9', 'C10']   # same order as the paper kit: 7 days + 3 spares
keys = json.load(open('kit/final_keys.json'))
out = []
for i, p in enumerate(ORDER):
    P = puzzles.P[p]; R = rules.RULES[p]
    assert R(P['fit']) and not R(P['non']), p + ' starters'
    sh = lambda c: [list(s) for s in c]
    gal = []
    for gid, c in P['gal']:
        fits = bool(R(c)); assert keys['gal'][gid] == fits, (p, gid); gal.append(dict(id=gid, s=sh(c), f=int(fits)))
    ex = []
    for k, (L, c) in enumerate(P['exam']):
        fits = bool(R(c)); assert keys['key'][p][k] == fits, (p, L); ex.append(dict(L=L, s=sh(c), f=int(fits)))
    out.append(dict(n=i + 1, rule=P['rule'], fold=bool(P.get('fold')), fit=sh(P['fit']), non=sh(P['non']), gal=gal, exam=ex))
t = open('template.html').read()
open('index.html', 'w').write(t.replace('/*PUZZLES*/[]', json.dumps(out, separators=(',', ':'))))
print('built index.html with', len(out), 'puzzles; all starters, 100 gallery and 60 exam keys match kit/final_keys.json')

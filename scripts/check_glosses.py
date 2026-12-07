"""Flag a Sindarin word whose glosses in different articles share no English word
(e.g. gwaew 'wind' vs 'storm'): a likely wrong meaning in one article."""
import yaml, glob, re, sys, collections
# Real double meanings (Eldamo): pant adj. 'full' / n. 'money'; roval adj. 'winged' / n. 'wing'.
HOMONYMS = {'pant', 'roval'}
STOP = {'a', 'an', 'the', 'of', 'to', 'lit', 'and', 'or', 'pl', 'as'}
def toks(e):
    return {t.rstrip('s') for t in re.findall(r"[a-z]+", e.lower())} - STOP
g = collections.defaultdict(lambda: collections.defaultdict(list))
for f in sorted(glob.glob('pennais/*.md')):
    fm = yaml.safe_load(open(f).read().split('---')[1])
    for w in fm.get('words') or []:
        if len(w) >= 2:
            g[str(w[0])][str(w[1])].append(f[8:-3])
bad = 0
for k, v in sorted(g.items()):
    if k in HOMONYMS:
        continue
    gl = list(v)
    for i in range(len(gl)):
        for j in range(i + 1, len(gl)):
            if not toks(gl[i]) & toks(gl[j]):
                bad += 1
                print(f"{k}: '{gl[i]}' ({','.join(v[gl[i]][:3])}) vs '{gl[j]}' ({','.join(v[gl[j]][:3])})")
print("glosses consistent" if not bad else f"{bad} gloss clashes")
sys.exit(1 if bad else 0)

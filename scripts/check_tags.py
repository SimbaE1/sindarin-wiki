#!/usr/bin/env python3
"""Report words tagged differently (A/E/N/C/?) in different articles.

Usage: python3 scripts/check_tags.py
Homonyms that really are different words can be listed in ALLOW.
"""
import glob, collections
try:
    import yaml
except ImportError:
    raise SystemExit("needs pyyaml (use the project venv)")

ALLOW = {'pant'}  # pant 'full' (A) vs. pant 'money' (E)
tags = collections.defaultdict(lambda: collections.defaultdict(list))
for f in sorted(glob.glob('pennais/*.md')):
    fm = yaml.safe_load(open(f, encoding='utf-8').read().split('---', 2)[1])
    for w in fm.get('words') or []:
        if len(w) >= 3:
            tags[str(w[0]).lower()][str(w[2])].append(f[8:-3])
bad = {w: t for w, t in tags.items() if len(t) > 1 and w not in ALLOW}
for w, t in sorted(bad.items()):
    print(w, '  '.join(f"{k}: {', '.join(v[:5])}" for k, v in t.items()))
print('tags consistent' if not bad else f'{len(bad)} words with mixed tags')

import sys
sys.exit(1 if bad else 0)

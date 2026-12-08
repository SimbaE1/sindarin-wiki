#!/usr/bin/env python3
"""Print article English titles that appear more than once. Run before adding a topic."""
import glob, re, collections
titles = collections.defaultdict(list)
for f in glob.glob('pennais/*.md'):
    m = re.search(r'^english:\s*(.+)$', open(f).read(), re.M)
    if m: titles[re.sub(r'^the |s$', '', m.group(1).strip().lower())].append(f)  # Ear ~ Ears
dups = {t: fs for t, fs in titles.items() if len(fs) > 1}
for t, fs in dups.items(): print(t, fs)
print('no duplicates' if not dups else f'{len(dups)} duplicate(s)')

import sys
sys.exit(1 if dups else 0)

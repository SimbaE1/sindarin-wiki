"""Report links to ../<slug>/ whose pennais/<slug>.md does not exist."""
import re, glob, os
bad = 0
for f in sorted(glob.glob('pennais/*.md')):
    for m in re.finditer(r"\]\(\.\./([\w-]+)/\)", open(f).read()):
        if not os.path.exists(f"pennais/{m.group(1)}.md"):
            print(f, m.group(1)); bad += 1
print('no broken links' if not bad else f'{bad} broken link(s)')

import sys
sys.exit(1 if bad else 0)

"""Check that each article's English translation parallels the Sindarin:
same number of sections (## vs ###) and, per section, the same number of sentences."""
import glob, re, sys

def sentences(t):
    t = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", t)   # links → text
    t = re.sub(r"\d+(?:[.,]\d+)*", "0", t)          # 1.5, 14,000 (a full stop after a number still ends the sentence)
    t = t.replace('…', '...')
    return len(re.findall(r"[.!?](?:\s|$)", t.replace('...', '.')))

files = sys.argv[1:] or sorted(f for f in glob.glob('pennais/*.md') if not f.endswith('index.md'))
bad = 0
for f in files:
    s = open(f, encoding='utf-8').read().split('---', 2)[2]
    if '<details' not in s:
        print(f, 'no English translation'); bad += 1; continue
    sd, en = s.split('<details', 1)
    en = en.split('</summary>', 1)[-1]
    A = re.split(r'^## .*$', sd, flags=re.M)
    B = re.split(r'^### .*$', en, flags=re.M)
    if len(A) != len(B):
        print(f, f'sections: {len(A)-1} Sindarin vs {len(B)-1} English'); bad += 1; continue
    for i, (x, y) in enumerate(zip(A, B)):
        if sentences(x) != sentences(y):
            print(f, f'section {i}: {sentences(x)} vs {sentences(y)} sentences'); bad += 1
print('all parallel' if not bad else f'{bad} mismatch(es)')
sys.exit(1 if bad else 0)

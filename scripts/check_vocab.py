#!/usr/bin/env python3
"""List words in the Sindarin text that are not in _data/gobeth.yml.

Mutated forms are traced back (vâd → mâd/bâd, 'lae → glae, chîn → hîn ...),
regular plural/past verb endings are stripped, and forms named in notes
count as known. Capitalised words (names, sentence starts) and *italic*
words (loans, quoted words) are skipped. Hits are suspects: a typo
(rîw for rhîw), an untagged word, or a form worth adding to a note.

Usage: <venv>/bin/python scripts/check_vocab.py [pennais/foo.md ...]
"""
import glob, re, sys, yaml

TOKEN = r"[\w'âêîôûŷ-]+"
known = set()
for e in yaml.safe_load(open('_data/gobeth.yml', encoding='utf-8')):
    for field in ('sindarin', 'note'):
        known.update(t.rstrip('-') for t in re.findall(TOKEN, str(e.get(field, '')).lower()))
for path in glob.glob('pennais/*.md'):
    fm = yaml.safe_load(open(path, encoding='utf-8').read().split('---', 2)[1])
    for entry in fm.get('words') or []:
        text = f"{entry[0]} {entry[3] if len(entry) > 3 else ''}".lower()
        known.update(t.rstrip('-') for t in re.findall(TOKEN, text))
known |= {'a', 'ah', 'i', 'in', 'o', 'os', 'mi', 'na', 'or', 'trî', 'ab', 'pen', 'sui', 'an', 'egor', 'dae',
          'hí', 'ú', 'ach', 'io', 'nui', 'dín', 'hon', 'sen', 'pi', 'avo', 'lû', 'ilaurui', 'mîn', 'tâd',
          'neledh', 'canad', 'leben', 'eneg', 'odog', 'toloth', 'neder', 'pae', 'meneg', 'în', 'bc', 'm', 'km', 'cm', 'kg', 'díro', 'van'}  # van: Ludwig van Beethoven  # díro: avo díro, the style guide's own example

UNMUT = [("v", "b"), ("v", "m"), ("dh", "d"), ("'", "g"), ("g", "c"), ("b", "p"), ("d", "t"), ("h", "s"),
         ("ch", "h"), ("n", "d"), ("m", "b"), ("ñ", "g"), ("ph", "p"), ("th", "t"), ("l", "lh"), ("r", "rh"),
         ("'w", "gw"), ("", "g")]


def ok(w):
    if w in known or w.isdigit():
        return True
    return any(w.startswith(a) and b + w[len(a):] in known for a, b in UNMUT)


def stems(w):
    out = [w, w[:-1]]
    if w.endswith('ar'):
        out += [w[:-2], w[:-2] + 'a']
    if w.endswith('ir'):
        out.append(w[:-2])
    if w.endswith('ant'):
        out.append(w[:-3] + 'a')
    if w.endswith('of'):        # 'we' of A-verbs: istof, cuiof (style guide 10)
        out.append(w[:-2] + 'a')
    if w.endswith('if'):        # 'we' of basic verbs: cenif; i-affected stem as 3pl: gerif ~ gerir
        out += [w[:-2], w[:-1] + 'r']
    if w.endswith('og') or w.endswith('ol'):   # 'you' of A-verbs: annog, anírog
        out.append(w[:-2] + 'a')
    if w.endswith('o'):         # imperative: tiro, nesto
        out += [w[:-1], w[:-1] + 'a']
    return [x for x in out if x]


files = sys.argv[1:] or sorted(f for f in glob.glob('pennais/*.md') if not f.endswith('index.md'))
for f in files:
    body = open(f, encoding='utf-8').read().split('---', 2)[2].split('<details')[0]
    body = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", body)  # links → their text
    body = re.sub(r"\*\*([^*\n]+)\*\*", r"\1", body)  # bold first, so its stars do not pair with italics
    body = re.sub(r"\*[^*\n]+\*", " ", body)              # italics: loans, quoted words
    body = re.sub(r"\([^)]*\)", " ", body)                 # bracketed English glosses
    for line in body.split('\n'):
        if line.startswith('|'):
            continue
        for w in re.findall(r"(?<![\w'-])['\w][\wâêîôûŷ']*", line):
            if w[0].isupper():
                continue
            if not any(ok(x) for x in stems(w.lower())):
                print(f"{f[8:-3]}\t{w}")

#!/usr/bin/env python3
"""Heuristic mutation linter for Parf Ist articles.

Prints lines worth a second look: unmutated objects after common verbs,
unmutated verbs after noun subjects, and unmutated words after soft-mutating
prepositions. Many hits are correct (names, numbers, already-mutated forms,
historically nasal words like bâr/dôr/gil): read each one, don't auto-fix.

Usage: python3 scripts/check_mutations.py [pennais/foo.md ...]
"""
import glob, re, sys
import os
# m- headwords from the word list (plain regex: this script runs without pyyaml).
_GOB = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '_data', 'gobeth.yml')
# Basic (non -a) verb stems from the word list: their gerund is -ed (cened, nored, peded), never -ad.
_BASIC = {v.lower() for v in re.findall(r"^- sindarin: ([^\s'\"]+)-$", open(_GOB).read(), re.M) if not v.endswith('a')}
_UNMUT = [("v","b"),("v","m"),("dh","d"),("'","g"),("g","c"),("b","p"),("d","t"),("ch","h"),("n","d"),("m","b"),("ph","p"),("th","t"),("'w","gw"),("","")]
M_HEAD = sorted(set(re.findall(r"^- sindarin: (m[^\s'\"]+)$", open(_GOB).read(), re.M))) or ['menel']

MUTABLE = "bcdghmptsBCDGHMPTS"
SKIP = {'guia', 'guiar', 'moth', 'mâr', 'mair', 'mas', 'sindarin', 'mars', 'dae', 'mi', 'trî', 'sui', 'pen', 'mîn', 'tâd', 'neledh', 'canad', 'leben',
        'pae', 'meneg', 'toloth', 'taphaen', 'bain', 'bân', 'perin', 'laew', 'i', 'in'}
VERBS = r"(vâd|mâd|gâr|gerir|aníra|anírar|anna|annar|nâb|nebir|thâg|thegir|vedir|genir|gên|cenif|deithar|agor|agorer|echad|chirir|farar|fara|gelir|gôl|velir|veriar|veria|doba|dobant|ora|nesta|nestar|dîr|lasta|lastar|sôg|hôg|egin)"
SUBJ = r"\b(Edain|Hîn|Rych|Hui|Droeg|Aewin|Hail|Lhŷg|Gelaidh|Galas|Levain|Gonodoed|Lais|Thoron|Muig|Hû|Draug|Roch|Anor|Ithil|Amar|Nîw|Athor|Sereg|Nen|Gwae|Aglad|Calad|Naur|Hûn|Gwelu)"
PREP = r"\b([Mm]i|[Nn]a|[Oo]r|[Tt]rî|[Aa]b|[Pp]en|[Ss]ui)"
WORD = r"\s+([" + MUTABLE + r"][\wâêîôûŷ']*)"

# Generic: any word followed by a plural verb (-ir/-ar) starting with c/p/t,
# which cannot be a soft-mutated form, so is suspicious right after a subject.
GEN = r"(\b[\wâêîôûŷ']+)\s+([cptCPT](?!h)[\wâêîôûŷ']*(?:ir|ar))\b"
GEN_SKIP_PREV = {'laew', 'mi', 'na', 'or', 'trî', 'ab', 'pen', 'sui', 'a', 'ah', 'i', 'o', 'os', 'egor', 'an', 'in', 'ú', 'ach', 'io', 'pi', 'avo'}
NUMS = {'tâd', 'canad', 'leben', 'neledh', 'eneg', 'odog', 'toloth', 'neder', 'pae', 'laew', 'mîn', 'dae', 'ennas', 'se', 'imbe'}
IR_NOUNS = {'cebir', 'randir', 'forodtir', 'lanthir', 'rochir', 'aeglir', 'tirith'}
PLURAL_NOUNS = ['aewin', 'droeg', 'eryd', 'gelaidh', 'hail', 'chail', 'hîn', 'chîn', 'hui', 'lais', 'levain',
                'naid', 'pennais', 'pith', 'rendir', 'rych', 'ryd', 'saith', 'thynd', 'ych', 'goed', "'oed",
                'gonodoed', 'gwenyd', 'gîl', 'perf', 'cîr', 'ceraid', 'geraid', 'edain', 'crebain', 'mellyn',
                'vellyn', 'felf', 'aech', 'eilph', 'bruig', 'niwrim', 'tîw', 'dîw', 'emyn', 'giliath', 'ñiliath']
LAEW_SG = ['ael', 'amon', 'cair', 'lond', 'rusc', 'toss', 'pant', 'râd', 'hwand', 'galas', 'nen', 'ithil',
           'mellon', 'roch', 'adan', 'aew', 'galadh', 'orod', 'parf', 'lavan', 'nad', 'sath', 'randir', 'gaud',
           'malt', 'lam', 'dôr', 'peth', 'hal', 'tol', 'barad', 'ost', 'aran', 'dor', 'ardh', 'thond', 'golf', 'lass']
# Every word-list singular with a different plural in its notes ('pl. lais') also counts.
for _e in open('_data/gobeth.yml', encoding='utf-8').read().split('\n- ')[1:]:
    _m = re.match(r"sindarin: ([\wâêîôûŷ']+)\n", _e)
    _p = re.search(r"pl\. ([\wâêîôûŷ']+)", _e)
    if _m and _p and _p.group(1) not in ('of', _m.group(1)) and _m.group(1) not in LAEW_SG:
        LAEW_SG.append(_m.group(1))
try:
    import yaml
    GOBETH = {str(e['sindarin']).lower().rstrip('-') for e in yaml.safe_load(open('_data/gobeth.yml'))}
except Exception:
    GOBETH = set(re.findall(r"^- sindarin: (\S+?)-?$", open('_data/gobeth.yml').read(), re.M))
    GOBETH = {g.lower() for g in GOBETH}
# h-initial base forms and their plurals (hên/hîn, hâl/hail, hû/hui, heleg, hîth ...).
H_BASE = {g for g in GOBETH if g.startswith('h') and not g.startswith('hw')}
for entry in open('_data/gobeth.yml', encoding='utf-8').read().split('\n- ')[1:]:
    if re.match(r"sindarin: h", entry, re.I):
        H_BASE.update(p.lower() for p in re.findall(r"pl\. (h[\wâêîôûŷ']+)", entry))
NOT_VERBS = {'tathar', 'caran', 'tawar', 'harad', 'galadh', 'baran', 'cerain', 'tobar', 'cair'}

BASE = ['gaes', 'galas', 'galadh', 'gelaidh', 'gond', 'gonn', 'gwelu', 'gwaith', 'gwae', 'gwath', 'glae', 'glî',
        'glass', 'beleg', 'belig', 'born', 'brôg', 'bruig', 'dû', 'draug', 'droeg', 'dôr', 'dŷr', 'barad',
        'baran', 'gil', 'bâr', 'bair', 'bas', 'doll', 'dagor', 'gaear', 'gaud', 'goed', 'gonodaud', 'gonodoed', 'dam', 'damma']
PLURAL_OK = {'gelaidh', 'gonn', 'belig', 'bruig', 'droeg', 'dŷr', 'bair', 'goed', 'gonodoed'}

# Names of places with their own article (category Amar a Gaear): 'ab' + one of these is a location
# misread as "beyond/near" (ab Israel, ab England). ab only means 'after'.
LAND_NAMES = set()
for _p in glob.glob('pennais/*.md'):
    _t = open(_p, encoding='utf-8').read().split('\n---\n', 1)[0]
    if 'category: Amar a Gaear' in _t:
        for _k in ('title', 'english'):
            _m = re.search(r"^" + _k + r": (.+)$", _t, re.M)
            if _m:
                LAND_NAMES.add(_m.group(1).strip().strip('"').split(' (')[0])

def body(path):
    s = open(path, encoding="utf-8").read().split('---', 2)[2]
    return s.split('<details')[0]

files = sys.argv[1:] or sorted(f for f in glob.glob('pennais/*.md') if not f.endswith('index.md'))
for f in files:
    for n, line in enumerate(body(f).split('\n'), 1):
        # Read links as their text, so 'o [dinc](../tinc/)' is checked like 'o dinc'.
        line = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", line)
        if line.startswith(('|', '`')):
            continue
        for kind, pat in (('object', VERBS + WORD), ('verb', SUBJ + WORD), ('prep', PREP + WORD)):
            for m in re.finditer(pat, line):
                w = m.group(2)
                if w.lower() in SKIP or w[0].isupper() and kind != 'verb':
                    continue
                print(f"{f}\t{kind}\t{m.group(0)}")
        for m in re.finditer(r"\b([Aa]n|[Ii]n)\s+([bcdgptBCDGPT][\wâêîôûŷ']*)", line):
            print(f"{f}\tnasal\t{m.group(0)}")
        # 'a' "and" takes soft mutation: an unmutated c/p/t/m/s after it is suspect.
        for m in re.finditer(r"\b[Aa]\s+([cptms](?!h)[\wâêîôûŷ']*)", line):
            if m.group(1) not in SKIP or m.group(1) in ('mi', 'pen', 'trî', 'sui', 'mîn', 'tâd'):
                print(f"{f}\tand\t{m.group(0)}")
        # Known base forms beginning b/d/g: never right after a soft trigger.
        for m in re.finditer(r"\b(a|mi|na|or|trî|ab|pen|sui|i)\s+(" + "|".join(BASE) + r")\b", line):
            if m.group(1) == 'i' and m.group(2) in PLURAL_OK:
                continue  # plural article 'i' + plural noun has no soft mutation
            print(f"{f}\tbase\t{m.group(0)}")
        # Singular verbs with a long vowel (tôl, cên, tîr...) right after a noun.
        if not line.startswith('#'):
            for m in re.finditer(r"(\b[\wâêîôûŷ']+)\s+([cptCPT](?!h)[^\s,.:;]*[âêîôû][^\s,.:;]*)", line):
                if m.group(1).lower() in GEN_SKIP_PREV | NUMS or m.group(2).lower() in ('trî', 'tâd', 'tîw'):
                    continue
                print(f"{f}\tverb3?\t{m.group(0)}")
        # Verbs in -ir (they) and -if (we) change a/o in the stem to e (car- gerir, gerif; tol- telir).
        for m in re.finditer(r"\b[\w']*[aoAO][^aeiouâêîôûy\s,.:;]+i[rf]\b", line):
            if m.group(0).lower() not in IR_NOUNS:
                print(f"{f}\tplural?\t{m.group(0)}")
        # 'o'/'os' take no mutation: a mutated-looking word after them is suspect.
        for m in re.finditer(r"\b[Oo]s? (v[\wâêîôû]*|dh[\wâêîôû]*|'[\wâêîôû]*|ch[\wâêîôû]*)", line):
            print(f"{f}\to-nomut\t{m.group(0)}")
        # Headings are title-cased, so check them lowercased against the soft triggers.
        if line.startswith('#'):
            for m in re.finditer(r"\b(mi|na|or|trî|ab|pen|sui|a|i) ([\wâêîôû']+)", line.lower()):
                w = m.group(2)
                if w in SKIP or not (re.match(r"[cptms](?!h)", w) or w in BASE):
                    continue
                if m.group(1) == 'i' and w in PLURAL_OK:
                    continue
                print(f"{f}\theading\t{m.group(0)}")
        # Article/relative 'i': c/p/t never stay unchanged (soft → g/b/d, plural nasal → ch/ph/th).
        for m in re.finditer(r"(?<![\w'])[iI] ([cptCPT](?!h)[\wâêîôûŷ']*)", line):
            if m.group(1).lower() not in SKIP:
                print(f"{f}\tarticle\t{m.group(0)}")
        # 'a' "and" is 'ah' before a vowel (consonantal i- as in iâf is fine).
        for m in re.finditer(r"(?<![\w'])a ([aeouâêôûyAEOU]|[iI](?![aâou]))[\wâêîôû']*", line):
            print(f"{f}\tah\t{m.group(0)}")
        # 'ah' only before vowels; before a consonant it is 'a' + soft mutation (ah mi → a vi).
        for m in re.finditer(r"(?<![\w'])[Aa]h ([b-df-hj-np-tv-xzB-DF-HJ-NP-TV-XZ][\wâêîôû']*)", line):
            print(f"{f}\tah-cons\t{m.group(0)}")
        # Plural noun + singular 'beleg/veleg' (should be belig/velig).
        for m in re.finditer(r"\b(" + "|".join(PLURAL_NOUNS) + r")\s+(veleg|beleg)\b", line, re.I):
            print(f"{f}\tpl-adj\t{m.group(0)}")
        # iaur has no attested plural: not after a plural noun (Lhŷg Iaur is a fixed coined name).
        for m in re.finditer(r"\b(Edain|edain|levain|eryd|emyn|aelin|lyth|cîr|gîr|tyl|elin|nelig|lebir|duil|yrch|eilph|aewin|hîn|chîn|rîn|nîr|nŷr|egil|perin|naid|nîn)\s+iaur\b", line):
            print(f"{f}\tiaur-pl\t{m.group(0)} (iaur has no attested plural: 'o lû iaur')")
        # o / os / egor cause no mutation: a softened initial after them is wrong (o dîw → o tîw).
        for m in re.finditer(r"\b([Oo]s?|egor) (dîw|gair|gîr|garas|barf|bain|dol|'aear|'aearon|nôr|nŷr|vaf|vâb|venel|'alas|'ond|'lae|'wae|'waew|chammad|chîn|chui|galad|gerth)\b", line):
            print(f"{f}\to-none\t{m.group(0)} (o/os/egor: no mutation)")
        # Adjective after article/preposition + noun must soften (i adan minui → vinui).
        for m in re.finditer(r"\b(i|in|mi|na|or|trî|ab|pen|sui|a) ([a-zâêîôûŷ'][\wâêîôûŷ']*) (minui|beleg|belig|calen|celin|morn|born|baran|caran|tithen|mîw|pant|gwaen|brûn|tirn|parch|dínen|tond|toll|cûr|cuin|gail|glân|duir|dûr|brand|calan|celeb|maer|mêl)\b", line):
            print(f"{f}\tadj-soft\t{m.group(0)} (adjective after a noun softens)")
        # a(h) 'and' takes soft mutation here (house rule): a ph- form is sibilant mutation (a phae → a bae).
        for m in re.finditer(r"\b[Aa]h? ph[\wâêîôûŷ']*", line):
            print(f"{f}\ta-ph\t{m.group(0)} (house rule: soft after a, p → b)")
        # ab means 'after' (time), never 'by/near': ab + a place name is suspect (ab Cairo, ab Gaear).
        for m in re.finditer(r"\b[Aa]b \[?[A-Z'][\wâêîôûŷ']*", line):
            print(f"{f}\tab-place\t{m.group(0)} (ab = 'after', not 'by')")
        # Sea names keep their Sindarin head noun, which softens like any noun: mi 'Aearon Pacific, na 'Aear Vorn.
        for m in re.finditer(r"\b([Mm]i|[Nn]a|[Oo]r|trî|[Pp]en|[Aa]|[Ss]ui) \[?(Gaear(?:on)?) [A-Z]", line):
            print(f"{f}\tgaear-soft\t{m.group(0)} (→ '{m.group(2)[1:].capitalize()})")
        for m in re.finditer(r"\b[Aa]b \[?([A-Z][\w'âêîôûŷ]*(?: [A-Z][\w'âêîôûŷ]*)?)", line):
            nm = m.group(1)
            if nm in LAND_NAMES or nm.split(' ')[0] in LAND_NAMES:
                print(f"{f}\tab-land\t{m.group(0)} (ab = 'after': use imbe X a Y or mi)")
        # ab + a place noun is a strict error: 'after the lake' is never meant (ab ael → mi ael / nef ael).
        for m in re.finditer(r"\b[Aa]b \[?(ael|aelin|sîr|gaear|'aear|orod|eryd|tol|dol|dôr|nôr|caras|garas|ram|taur|daur|imlad|nen)\b", line):
            print(f"{f}\tab-noun\t{m.group(0)} (ab = 'after': not 'beside/near')")
        # mi/na/trî/or/pen soften p/t/c: an unmutated lowercase p/t/c word after them is an error (mi parf → mi barf).
        for m in re.finditer(r"\b([Mm]i|[Nn]a|trî|[Oo]r|[Pp]en|[Dd]ae) \[?([ptc](?!h)[a-zâêîôûŷ']+)", line):
            print(f"{f}\tprep-ptc\t{m.group(0)} (soft: p→b, t→d, c→g)")
        # Word-list headwords in m- soften to v- after soft triggers (mi menel → mi venel, a mîr → a vîr).
        # [mb-] words are headed b- (bâr → mi mâr), so they are not in M_HEAD and stay allowed.
        for m in re.finditer(r"\b([Mm]i|[Nn]a|trî|[Oo]r|[Pp]en|[Aa]|[Ss]ui|[Dd]ae) \[?(" + "|".join(map(re.escape, M_HEAD)) + r")\b", line):
            print(f"{f}\tm-soft\t{m.group(0)} (m → v after a soft trigger)")
        # A known b/d/g base form right after a verb is an unmutated object (gerir gaes → gerir 'aes).
        for m in re.finditer(VERBS + r"\s+(" + "|".join(BASE) + r")\b", line):
            print(f"{f}\tobj-base\t{m.group(0)} (object after verb: soften)")
        for m in re.finditer(r"(?<![\w'])([\w'âêîôûŷ]+)ad\b", line):
            st = m.group(1).lower()
            if any(st.startswith(x) and y + st[len(x):] in _BASIC for x, y in _UNMUT):
                print(f"{f}\tgerund-ed\t{m.group(0)} (basic verb: gerund in -ed, as cared)")
        # felf is the NS coinage 'feeling'; 'wave(s)' is singular falf (plural unattested).
        for m in re.finditer(r"\b[Ff]elf\b", line):
            print(f"{f}\tfelf\t{m.group(0)} (use falf: felf means 'feeling')")
        # nef means 'on this side of', not 'near'; no word for 'near'.
        if re.search(r"\bnef\b", line):
            print(f"{f}\tnef\tnef is 'on this side of', not 'near': rephrase")
        # 'laew' is an adjective placed before its noun: 'ael laew' or 'istar laew:' lack one.
        for m in re.finditer(r"[\wâêîôûŷ']+ laew(?=[.,;:!?)]|$)", line):
            print(f"{f}\tlaew-end\t{m.group(0)} (laew goes before a plural noun)")
        # 'laew' + singular noun (should be plural: laew aelin, laew cîr).
        for m in re.finditer(r"\b[Ll]aew (" + "|".join(LAEW_SG) + r")\b", line):
            print(f"{f}\tlaew-sg\t{m.group(0)}")
        # o/os/egor take no mutation: flag g/b/d words that are softened c/p/t words (o gû → o cû).
        for m in re.finditer(r"(?<![\w'])([Oo]s?|egor) \[?([gbdGBD][\wâêîôûŷ']*)", line):
            w = m.group(2).lower()
            base = {'g': 'c', 'b': 'p', 'd': 't'}[w[0]] + w[1:]
            if base in GOBETH and w not in GOBETH:
                print(f"{f}\to-soft\t{m.group(0)} (→ {base}?)")
        # Words that begin with h- in their own right soften to ch- (a hîn → a chîn, Rem a Chail).
        # Words that could be softened s- words (hîr < sîr, hing < sing) are skipped.
        for m in re.finditer(r"(?<![\w'])(a|mi|na|or|trî|ab|pen|sui|dae|" + VERBS[1:-1] + r") \[?(h[\wâêîôûŷ']*)", line, re.I):
            w = m.group(2).lower()
            if w in H_BASE and ('s' + w[1:] not in GOBETH or 's' + w[1:] in ('sui', 'sîn', 'sen')):
                print(f"{f}\th-soft\t{m.group(0)} (→ ch{w[1:]})")
        # Unattested pasts: cen- 'see' → egin (like men- → evin), ista- 'know' → istas.
        for m in re.finditer(r"\b([cg]enant|istant)\b", line):
            print(f"{f}\tpast\t{m.group(0)} (→ {'istas' if m.group(1) == 'istant' else 'egin'})")
        # Past -ant with unsoftened c/p/t right after a word (Homer teithant → deithant).
        for m in re.finditer(r"(\b[\wâêîôûŷ']+)\s+([cptCPT](?!h)[\wâêîôûŷ']*ant)\b", line):
            if m.group(1).lower() in GEN_SKIP_PREV | NUMS or m.group(2).lower() in ('cenant', 'istant', 'pant'):
                continue
            print(f"{f}\tpast-subj\t{m.group(0)} (soften after the subject)")
        # cuia- 'live' softens to guia; 'uia is a double mutation.
        for m in re.finditer(r"'uiar?\b", line):
            print(f"{f}\tcuia\t{m.group(0)} (cuia- → guia, not 'uia)")
        # Predicate after 'X:' (omitted 'is') takes no mutation: 'Japan: dôr', not 'Japan: nôr'.
        for m in re.finditer(r"\w[*)]*: (nôr|mâr|mair|vath|'alas|'aladh|'aear|garas|gair|vîr|'ond|dhôr)\b", line):
            print(f"{f}\tpred-mut\t{m.group(0)}")
        # [nd-] words soften to n-, not dh- (dôr → nôr, dam → nam, damma- → namma).
        for m in re.finditer(r"(?<![\w'])[Dd]h(ôr|am|amma|âm|orrinc)\b", line):
            print(f"{f}\tnd-word\t{m.group(0)} (→ n-)")
        for m in re.finditer(GEN, line):
            if m.group(1).lower() in GEN_SKIP_PREV or m.group(2).lower() in NOT_VERBS:
                continue
            print(f"{f}\tverb?\t{m.group(0)}")

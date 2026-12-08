# Parf Ist — working guide for Claude

A Jekyll site on GitHub Pages: a small encyclopedia written in Neo-Sindarin about general real-world topics. Language rules are in `style-guide.md` (served at `/paethas/`). **Read it before writing or editing any Sindarin.** This file covers process.

## Writing an article

0. **Check the topic is new**: `python3 scripts/check_duplicates.py` and `grep -h "^english:" pennais/*.md`. Also search the Sindarin word and its plural, `grep -il "^title: \(neleg\|nelig\)" pennais/*.md`: an article may exist under the plural or a near-synonym (Teeth = *nelig*, Ears = *lhaw*). Both were duplicated once by mistake.
1. **Pick the vocabulary first.** Look each concept up in this order and stop at the first hit:
   1. `_data/gobeth.yml` (words this wiki already uses; stay consistent)
   2. Eldamo Neo-Sindarin vocabulary: https://eldamo.org/content/vocabulary-indexes/vocabulary-words-ns.html
   3. Eldamo neologism indexes: https://eldamo.org/content/neologism-indexes/neologisms-ns.html
   4. Coin a word following style-guide §9.1 and tag it **C**.
2. **Write the English first**, in short encyclopedic sentences, then translate sentence by sentence. Rephrase the English when Sindarin lacks a construction (no "is", no "have", no passive voice).
3. **Run the mutation check** on every sentence:
   - article *i* / *in*; relative *i*
   - adjective after noun
   - direct object after verb
   - verb directly after a noun subject (Eldamo 2026 rule)
   - prepositions (*mi na or trî ab pen sui a* soft; *an* nasal; *o os egor* none)
   - predicate after an omitted "is": **no** mutation
   - historically nasal words: *bâr* [mb], *dôr* [nd], *gil* [ñ]
4. **Plural agreement**: plural subject → *-r* verb, plural adjective.
4b. **Run the linter**: `python3 scripts/check_mutations.py pennais/<new>.md`. It flags likely missed soft mutations (object after verb, verb after subject, after prepositions). Hits are only suspects: check each against §3 of the style guide. Careful with *h-*: a hit like *cenif half* or *mi half* is a real error (soft h → ch: *cenif chalf*); only words that are already mutated forms of *s-* (*hîr* from *sîr*) are fine. The `h-soft` check flags words that begin with *h-* in their own right (*hên/hîn*, *hâl/hail*, *hû/hui*, *heleg*, *hîth*) after a soft trigger: *a chîn*, *Rem a Chail*.
4c. **Check links**: `python3 scripts/check_links.py` (link to `../<slug>/`, where `<slug>` is the article's file name, e.g. Snow and Ice is `../loss/`).
4d. **Check the translation lines up**: `python3 scripts/check_parallel.py pennais/<new>.md` (same sections, same sentence count per section).
4e. **Check tags agree**: `<venv>/bin/python scripts/check_tags.py` (a word must carry the same A/E/N/C/? tag in every article; copy the tag from `_data/gobeth.yml`).
4e2. **Check glosses agree**: `<venv>/bin/python scripts/check_glosses.py` flags a word whose English glosses in two articles share no word (it caught *gwaew* used as "wind"; it means "storm", wind is *gwae*). Copy the gloss from `_data/gobeth.yml`. Real double meanings are listed in its `HOMONYMS` (*pant* "full" / "money", *roval* "winged" / "wing").
4f. **Check vocabulary**: `<venv>/bin/python scripts/check_vocab.py pennais/<new>.md` lists words not in the word list (after undoing mutations). Each hit is a typo (*rîw* for *rhîw*), an untagged word, or a loan that should be *italic*.
4g. **Before every commit, run `scripts/check_all.sh`** (no arguments: it checks every article changed since the last commit, including small link sections added to existing articles). It exits 1 on any definite error (*a suithlas* → *a huithlas*, *o vaf*, *laew* misuse...). Edits to existing articles slipped past once when only the new files were checked.
5. **Tag new words** in the article's `words:` front matter and add any new ones to `_data/gobeth.yml`.
6. **The English translation must match the Sindarin**, meaning for meaning. Don't let it smooth over what the Sindarin actually says.

## Article front matter

```yaml
layout: article
title: Anor              # Sindarin title
english: The Sun
icon: "☀️"
category: Menel          # Menel | Amar a Gaear | Galas | Levain | Rhond | Curu ah Ist
level: tithen            # tithen (simple) | beleg (advanced)
facts:                   # infobox rows: [Sindarin label, value]
  - [Eneth, Anor]
words:                   # [sindarin, english, tag A/E/N/C/?, note]
  - [gil, star, A, "[ñ-]"]
```

Body: Sindarin in markdown, then a `<details class="en" markdown="1">` block holding the English translation.

## Known weak points (be careful)

- Numeral placement (we put numbers before nouns; this is a house choice).
- Prepositions' mutations other than *na, mi, an* are inferred, not attested.
- *sui* "as, like" (attested in Tolkien's Sindarin Lord's Prayer), *nad* "thing" (Noldorin, listed in Eldamo NS). Use *ess* "name" (Eldamo NS), not *eneth*. *anann* is an adverb "(for) long": use the adjective *and* "long" after nouns (*râd and*); *lû anann* "for a long time" is fine. "Head" is *doll*, after *mi* → *mi dholl* (pl. *duil*).
- No real word for "have", "become", "because", "near" (*nef* means "on this side of"; *nui* is only "before" in time). "Between" is ***imbe*** (no mutation: *imbe China a Russia*), never *nui*. Rephrase instead. *ab* is "after", never "by". Checked on Eldamo NS (Dec 2026): no word for owl, dolphin, energy, president, because. Available: ***gwista-*** "to change" / *gwist* "change" (NS reconstruction), *hîr* "lord, master", *ach* / *iaeth* "neck".
- "Live" is ***cuia-***: after a subject, relative *i* or *ú-* it becomes *guia* (*Edain guiar*, *ú-guia*). Never *'uia*. No past tense of *cuia-* is attested (only imperative *cuio*): don't write *cuiant/guiant*. Plural past of A-verbs (*-nt*) is unattested: avoid it; *agorer* "(they) made" is attested. ***ista-*** "know" (Noldorin, tag E) has an irregular past ***istas*** (archaic *†sint*), never *istant*.
- ***a/ah* "and" takes soft mutation here (house rule).** Eldamo's own Neo-Sindarin recommendation is *a(h)* with **sibilant** mutation (*a* + p/t/c → ph/th/ch, l/r → lh/rh) and notes Tolkien's *a* had no clear mutation effect. Changing it would touch hundreds of sentences: the owner's decision, not ours. Before consonantal *i-* we write *ah* (*ah iâf*); Eldamo only says "*ah* before vowels".
- **[nd-] words** soften to *n-*, never *dh-*: *dôr* → *nôr*, *dam* "hammer" → *nam*, *damma-* "to hammer" → *namma*. Check Eldamo for [nd-]/[mb-]/[ñ-] before mutating any word starting with *d-*, *b-* or *g-*.
- **"Wave" is *falf*** (N., kept by Eldamo; tag E). No plural is attested; the regular one would be *felf* (a → e before a cluster, as *band* → *bend*), but that clashes with the Neo-Sindarin coinage *felf* "feeling" (Fiona Jallings), so use the singular.
- **Sea names soften after soft triggers** like any Sindarin noun: *mi 'Aearon Pacific*, *or 'Aear Mediterranean*, *na 'Aear Vorn* (foreign second parts stay). Linter rule `gaear-soft`. *ab* + a place noun (*ab ael*) is rule `ab-noun`: *ab* never means "beside".
- **Copper is *rust*** (S., attested); *urun* (David Salo, marked uncertain by Eldamo) was replaced in Dec 2026. Steel is *gaes*, tin *ladog* (both ᴺS. [G.], tag E).
- **North America = *America Forod*; South America = *America Charad*** (*harad* "south", softened after a noun). Edison, Tesla and Cuba once said *Charad* for North America.
- **Regular plural (Eldamo):** non-final *a, o* → *e* (*adan* → *edain*, *onod* → *enyd*); final *a* → *e* (*narn* → *nern*), final *o* → ***y*** (*orch* → *yrch*), so *cabor* → *cebyr*, *magol* → *megyl*, *dagor* → *degyr* (not *-ir*). A cluster blocks the extra *i* (*band* → *bend*).
- **Plurals in word notes must come from Eldamo.** Checked: *cant* "shape" → ***caint*** (VT42/9 *chaint*), not *cent*; *paw* "sickness" has no attested plural (ᴱN. *pauin*), not *poe*.
- ***iaur* "old" has no attested plural** (Eldamo; regular would be *\*ioer*). Don't put it after a plural noun: write *levain o lû iaur* "animals of old time", not *levain iaur*. *Lhŷg Iaur* "Dinosaurs" is kept as a fixed coined name.
- The linter cannot check **attributive adjectives** (*ast garan* "red dust", *gond vorn* "hot stone"). Check every noun + adjective by hand; only a predicate after an omitted "is" stays unmutated (*Mars caran* "Mars is red").

## Local preview

`bundle exec jekyll serve` if Ruby/Jekyll is installed; otherwise push and check GitHub Pages.

## Disclaimers that must stay

The footer and About page say: written by Claude (AI), not reviewed by a fluent Sindarin writer, not affiliated with Wikipedia/Wikimedia or the Tolkien Estate. Keep them.

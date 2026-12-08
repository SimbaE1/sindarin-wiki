#!/bin/sh
# Run every check on the articles changed since the last commit (or on the files given).
# Fails (exit 1) on broken links, misaligned translations, duplicate titles, mixed tags,
# or a definite mutation error. Suspects ('prep', 'verb', 'object') are printed for review only.
# Usage: scripts/check_all.sh [pennais/foo.md ...]
cd "$(dirname "$0")/.." || exit 1
V=${V:-/private/tmp/claude-503/s/103282995124/scratchpad/venv/bin/python}
FILES="$*"
[ -z "$FILES" ] && FILES=$( (git diff --name-only HEAD; git ls-files --others --exclude-standard) | grep '^pennais/.*\.md$' | sort -u)
fail=0
python3 scripts/check_links.py || fail=1
python3 scripts/check_duplicates.py || fail=1
$V scripts/check_tags.py || fail=1
$V scripts/check_glosses.py || fail=1
[ -z "$FILES" ] && { echo "no changed articles"; exit $fail; }
python3 scripts/check_parallel.py $FILES || fail=1
STRICT='^(and|ah|ah-cons|base|h-soft|past|cuia|laew-end|laew-sg|iaur-pl|o-none|o-nomut|o-soft|pl-adj|past-subj|nef|pred-mut|nd-word|adj-soft|felf|a-ph|prep-ptc|m-soft|obj-base|ab-noun|gaear-soft|ab-land|gerund-ed)$'
hits=$(python3 scripts/check_mutations.py $FILES)
sus=$(echo "$hits" | awk -F"\t" -v r="$STRICT" 'NF>2 && $2 !~ r'); [ -n "$sus" ] && { echo "$sus"; echo "(suspects above: review by hand)"; }
err=$(echo "$hits" | awk -F"\t" -v r="$STRICT" 'NF>2 && $2 ~ r')
if [ -n "$err" ]; then echo "DEFINITE MUTATION ERRORS:"; echo "$err"; fail=1; fi
$V scripts/check_vocab.py $FILES
[ $fail = 0 ] && echo "ALL CHECKS PASSED" || echo "CHECKS FAILED"
exit $fail

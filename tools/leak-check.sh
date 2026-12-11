#!/usr/bin/env bash
# Scan for personal traces before committing or publishing. Prints every hit; exit 0 = clean, 1 = hits.
#   tools/leak-check.sh                scan all files git would commit (tracked + untracked, not ignored) and the git history
#   tools/leak-check.sh --skills-only  scan only skills/ (used by pack.sh)
# Built-in patterns are generic shapes. Your own personal words (names, hosts, repo names, ...) are NOT
# written here: put one regex per line in the git-ignored file .leak-local, or pass LEAK_EXTRA='regex1|regex2'.
set -uo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"
self="tools/leak-check.sh"
skills_only=0; [ "${1:-}" = "--skills-only" ] && skills_only=1

pats=(
  '/Users/[A-Za-z]'                       # macOS home paths
  '/home/[a-z][a-z0-9_-]+/'               # Linux home paths
  '[A-Za-z]:\\Users\\'                    # Windows home paths
  '/Volumes/'                             # mounted disks
  '~/repos'                               # personal repo folder
  '\.ts\.net'                             # tailnet host names
  '\b100\.(6[4-9]|[7-9][0-9]|1[01][0-9]|12[0-7])\.[0-9]{1,3}\.[0-9]{1,3}\b'  # Tailscale (CGNAT) addresses
  '\b[0-9]{17,20}\b'                      # Discord-style IDs / long numeric IDs
  '[A-Za-z0-9_-]{24,}\.[A-Za-z0-9_-]{6,}\.[A-Za-z0-9_-]{27,}'  # bot/JWT-like tokens
  '\bsk-[A-Za-z0-9]{20,}'                 # API keys
  '\bghp_[A-Za-z0-9]{20,}|\bgithub_pat_[A-Za-z0-9_]{20,}'
  '\bAKIA[0-9A-Z]{16}\b'
  'BEGIN [A-Z ]*PRIVATE KEY'
  'claude\.ai/code/session_'              # chat session links
)
# e-mail addresses are checked separately so that no-reply addresses can be allowed
email_re='[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}'
email_ok='noreply@anthropic\.com|@users\.noreply\.github\.com'

extra=""
[ -f "$here/.leak-local" ] && extra="$(grep -v '^[[:space:]]*\(#\|$\)' "$here/.leak-local" | paste -sd'|' -)"
[ -n "${LEAK_EXTRA:-}" ] && extra="${extra:+$extra|}$LEAK_EXTRA"

# every regex must compile: a broken one would make grep fail silently and look like "0 hits"
for p in "${pats[@]}" ${extra:+"$extra"}; do
  printf '' | grep -E -e "$p" >/dev/null 2>&1; rc=$?
  if [ $rc -ge 2 ]; then echo "leak-check: ERROR bad regex: $p"; exit 2; fi
done
if [ -f "$here/.leak-local" ]; then
  while IFS= read -r line; do
    printf '' | grep -E -e "$line" >/dev/null 2>&1; rc=$?
    if [ $rc -ge 2 ]; then echo "leak-check: ERROR bad regex in .leak-local: $line"; exit 2; fi
  done < <(grep -v '^[[:space:]]*\(#\|$\)' "$here/.leak-local")
fi

git -C "$here" rev-parse --git-dir >/dev/null 2>&1 || { echo "not a git repository"; exit 2; }
if [ $skills_only = 1 ]; then
  files="$(git -C "$here" ls-files -co --exclude-standard -- skills)"
else
  files="$(git -C "$here" ls-files -co --exclude-standard)"
fi
files="$(printf '%s\n' "$files" | grep -vxF "$self" || true)"

hits=0
report() { echo "HIT [$1] $2"; hits=$((hits+1)); }

while IFS= read -r f; do
  [ -n "$f" ] && [ -f "$here/$f" ] || continue
  for p in "${pats[@]}"; do
    while IFS= read -r line; do [ -n "$line" ] && report "$f" "$line"; done < <(grep -InE -e "$p" "$here/$f" | sed "s|^$here/||" | cut -c1-160)
  done
  while IFS= read -r line; do [ -n "$line" ] && report "$f" "$line"; done < <(grep -InoE "$email_re" "$here/$f" | grep -vE "$email_ok" | sed "s|^$here/||")
  if [ -n "$extra" ]; then
    while IFS= read -r line; do [ -n "$line" ] && report "$f" "$line"; done < <(grep -InE -e "$extra" "$here/$f" | sed "s|^$here/||" | cut -c1-160)
  fi
done <<< "$files"

if [ $skills_only = 0 ] && git -C "$here" rev-parse HEAD >/dev/null 2>&1; then
  # git history: author/committer e-mails, then added lines of every commit
  while IFS= read -r m; do [ -n "$m" ] && ! printf '%s' "$m" | grep -qE "$email_ok" && report "git-log" "author or committer e-mail: $m"; done < <(git -C "$here" log --all --format='%ae%n%ce' | sort -u)
  hist="$(git -C "$here" log --all -p --format='%B' -- . ":(exclude)$self" | grep -E '^\+|^[^ +-@]' || true)"
  for p in "${pats[@]}"; do
    n="$(printf '%s\n' "$hist" | grep -cE -e "$p" || true)"; [ "${n:-0}" -gt 0 ] && report "git-history" "pattern $p ($n lines)"
  done
  if [ -n "$extra" ]; then
    n="$(printf '%s\n' "$hist" | grep -cE -e "$extra" || true)"; [ "${n:-0}" -gt 0 ] && report "git-history" "local word list ($n lines)"
  fi
fi

echo "leak-check: $hits hit(s)"
[ "$hits" -eq 0 ]

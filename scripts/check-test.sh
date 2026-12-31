#!/bin/bash
#  The tests of scripts/check.sh, on a temporary repository that holds
#  the check command and the scripts of its step lint, and no other test
#  script: the steps listed, an unknown step refused, the step lint
#  passed on a clean tree and failed by a broken link and by an em-dash.
#  Run by the lint step of the check command.

set -uo pipefail
cd "$(dirname "$0")/.." || exit 1
T="$(mktemp -d)"
trap 'rm -rf "$T"' EXIT
fail() { echo "check-test: $1" >&2; exit 1; }

R="$T/repo"
mkdir -p "$R/scripts" "$R/docs"
for f in check.sh check-links.py check-links-test.py check-dashes.sh; do
   cp "scripts/$f" "$R/scripts/"
done
#  Every file and directory of the link check's scope, as check.sh names
#  it, exists in the temporary tree.
scope="$(sed -n 's/^ *python3 -I scripts\/check-links.py \(.*\) || return 1$/\1/p' scripts/check.sh)"
[ -n "$scope" ] || fail "no scope found in scripts/check.sh"
for item in $scope; do
   case "$item" in
      *.md) mkdir -p "$R/$(dirname "$item")"; printf '# %s\n' "$item" > "$R/$item" ;;
      *)    mkdir -p "$R/$item"; printf '# %s\n' "$item" > "$R/$item/index.md" ;;
   esac
done
printf '# Readme\n\n[docs](docs/a.md)\n' > "$R/README.md"
printf '# A\n\n[back](../README.md)\n' > "$R/docs/a.md"
git -C "$R" init -q
git -C "$R" add .

#  1. The steps: lint first.
steps="$("$R/scripts/check.sh" --list)" || fail "list: status $?"
[ "$(head -1 <<< "$steps")" = lint ] || fail "list: $steps"

#  2. An unknown step: status 2, nothing run.
out="$("$R/scripts/check.sh" no-such-step 2>&1)"; status=$?
[ "$status" -eq 2 ] || fail "unknown step: status $status"
grep -q 'no step no-such-step' <<< "$out" || fail "unknown step: $out"

#  3. Lint on a clean tree: status 0.
out="$("$R/scripts/check.sh" lint 2>&1)"; status=$?
[ "$status" -eq 0 ] || fail "clean: status $status, $out"

#  4. A broken link in a file of the scope: status 1.
first="$(set -- $scope; echo "$1")"
case "$first" in
   *.md) target="$R/$first" ;;
   *)    target="$R/$first/index.md" ;;
esac
cp "$target" "$T/saved"
printf '[gone](none-at-all.md)\n' >> "$target"
out="$("$R/scripts/check.sh" lint 2>&1)"; status=$?
[ "$status" -eq 1 ] || fail "broken link: status $status, $out"
cp "$T/saved" "$target"

#  5. An em-dash in a tracked file: status 1.
printf 'x \xe2\x80\x94 y\n' > "$R/docs/b.md"
git -C "$R" add docs/b.md
out="$("$R/scripts/check.sh" lint 2>&1)"; status=$?
[ "$status" -eq 1 ] || fail "em-dash: status $status, $out"

echo "check-test: 5 cases passed"

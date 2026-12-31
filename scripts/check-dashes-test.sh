#!/bin/bash
#  The tests of scripts/check-dashes.sh, on temporary repositories: an
#  em-dash in a tracked file is refused, an en-dash and a hyphen are
#  not, a file that is not yet tracked is read, an ignored file is not,
#  and a directory that is not a git work tree is not checked. Run by
#  the lint step of the check command.

set -uo pipefail
cd "$(dirname "$0")/.." || exit 1
T="$(mktemp -d)"
trap 'rm -rf "$T"' EXIT
fail() { echo "check-dashes-test: $1" >&2; exit 1; }

#  A copy of the script in a repository of its own, with the files of
#  one case.
setup() {
   rm -rf "$T/repo"
   mkdir -p "$T/repo/scripts"
   cp scripts/check-dashes.sh "$T/repo/scripts/"
   git -C "$T/repo" init -q
   git -C "$T/repo" add scripts
}
run() { out="$("$T/repo/scripts/check-dashes.sh" 2>&1)"; status=$?; }

#  1. Clean: hyphens and an en-dash only.
setup
printf 'a - b, 2026-12-30, 1\xe2\x80\x932\n' > "$T/repo/a.md"
git -C "$T/repo" add a.md
run
[ "$status" -eq 0 ] || fail "clean: status $status, $out"

#  2. An em-dash in a tracked file: status 1, the file and line named.
setup
printf 'first\nsecond \xe2\x80\x94 line\n' > "$T/repo/b.md"
git -C "$T/repo" add b.md
run
[ "$status" -eq 1 ] || fail "em-dash: status $status"
grep -q '^b.md:2:' <<< "$out" || fail "em-dash: not named, $out"

#  3. An em-dash in a file that is not yet tracked: read, status 1.
setup
printf 'x \xe2\x80\x94 y\n' > "$T/repo/untracked.md"
run
[ "$status" -eq 1 ] || fail "untracked: status $status"
grep -q '^untracked.md:1:' <<< "$out" || fail "untracked: not named, $out"

#  4. An em-dash in a file that .gitignore excludes: not read.
setup
printf 'ignored.md\n' > "$T/repo/.gitignore"
git -C "$T/repo" add .gitignore
printf 'x \xe2\x80\x94 y\n' > "$T/repo/ignored.md"
run
[ "$status" -eq 0 ] || fail "ignored: status $status, $out"

#  5. Not a git work tree: not checked, status 0, said so.
rm -rf "$T/plain"
mkdir -p "$T/plain/scripts"
cp scripts/check-dashes.sh "$T/plain/scripts/"
printf 'x \xe2\x80\x94 y\n' > "$T/plain/c.md"
out="$(GIT_CEILING_DIRECTORIES="$T" "$T/plain/scripts/check-dashes.sh" 2>&1)"; status=$?
[ "$status" -eq 0 ] || fail "no work tree: status $status"
grep -q 'not a git work tree' <<< "$out" || fail "no work tree: $out"

echo "check-dashes-test: 5 cases passed"

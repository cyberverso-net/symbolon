#!/bin/bash
#  check-dashes.sh: no em-dash in any tracked file, or in any file not
#  yet tracked that .gitignore does not exclude, the step of the lint of
#  the check command that refuses long dashes.
#
#     scripts/check-dashes.sh
#
#  Exit status: 0 clean, 1 an em-dash found, each printed as
#  file:line:text.

set -uo pipefail
cd "$(dirname "$0")/.." || exit 2

#  git grep --untracked searches the tracked files and the untracked
#  files that are not ignored, in one process, and exits 0 exactly when
#  something matched. The untracked files are read so that the check
#  holds before the first commit, while the tree is adapted.
#  Outside a git work tree git grep fails and would read as clean.
if ! git rev-parse --is-inside-work-tree > /dev/null 2>&1; then
   echo "lint: not a git work tree, not run here"
   exit 0
fi
#  U+2014 (em-dash).
if git grep --untracked -n -I -e $'\xe2\x80\x94' -- .; then
   echo "lint: em-dash found" >&2
   exit 1
fi
echo "lint: no em-dash"

#!/bin/bash
#  The tests of the step prove of scripts/check.sh with the prover of the
#  pinned toolchain. Each directory beside this script holds small units.
#  For each directory, the step runs in a temporary directory, with the
#  project file, and with those units in the place of the sources of the
#  library. The proof of the library never reads them, and the library is
#  not proved again here.
#
#  GNATprove accepts every one of these units: a unit that it refused by
#  itself would not test what the step adds. The step must then accept
#  "clean", and refuse each of the others for the failures expected and
#  no other.
#
#  Run by the step prover of the check command.

set -uo pipefail
cd "$(dirname "$0")/../.." || exit 1
T="$(mktemp -d)" && [ -n "$T" ] || exit 1
trap 'rm -rf "$T"' EXIT
failed=0
count=0

mkdir "$T/scripts" && cp symbolon.gpr alire.toml "$T/" \
   && cp scripts/check.sh scripts/check-proof.py "$T/scripts/" || exit 1

#  try UNIT [FAILURE ...]: the step on the unit. Each FAILURE is a line
#  that check-proof.py must print, in order; with none, the step must
#  pass.
try() {
   local unit="$1" out status expected found
   shift
   expected="$([ "$#" -eq 0 ] || printf '%s\n' "$@")"
   rm -rf "$T/src" "$T/obj" "$T/lib"
   cp -R "tests/prover/$unit" "$T/src"
   out="$("$T/scripts/check.sh" prove 2>&1)"
   status=$?
   count=$((count + 1))
   #  What GNATprove prints ends with the place of its summary, and what
   #  follows is the output of check-proof.py.
   found="$(sed '1,/^Summary logged in /d' <<< "$out" | grep -vE '^(proof|check): ')"
   if grep -q '^Success: all checks proved' <<< "$out" && [ "$found" = "$expected" ] \
      && [ "$status" -eq "$(($# > 0))" ]; then
      return
   fi
   printf 'prover-tests: %s: expected:\n%s\nstatus %s and:\n%s\n' \
      "$unit" "${expected:-a pass}" "$status" "$out" >&2
   failed=1
}

#  results UNIT FAILURE ...: check-proof.py on the results of the last
#  call of try, with its search of the source text for what it refuses
#  turned off. The search and the results both show a pragma Assume, so
#  the step alone would not show that the results are read as the prover
#  writes them.
results() {
   local unit="$1" found expected
   shift
   expected="$(printf '%s\n' "$@")"
   found="$(cd "$T" && python3 -I -c '
import importlib.util
import sys
spec = importlib.util.spec_from_file_location("proof", "scripts/check-proof.py")
proof = importlib.util.module_from_spec(spec)
spec.loader.exec_module(proof)
proof.REFUSED.clear()
sys.exit(proof.main())' 2>&1)"
   [ "$found" != "$expected" ] || return
   printf 'prover-tests: %s, results only: expected:\n%s\nand:\n%s\n' \
      "$unit" "$expected" "$found" >&2
   failed=1
}

#  When this fails, as with no toolchain, the others would say no more.
try clean
[ "$failed" -eq 0 ] || exit 1
try assume "src/sample.adb:4: pragma Assume"
results assume "src/sample.adb:4: pragma Assume"
#  The check, and the pragma that justifies it.
try justified "src/sample.adb:4: a justified check" \
   "src/sample.adb:6: a justified check"
results justified "src/sample.adb:4: a justified check"
try outside "src/left_out.ads:1: the unit itself is not in SPARK: outside the proof" \
   "src/left_out.ads:4: Left_Out.Next is not in SPARK, or its body is not: outside the proof"

#  A unit added beside these is not forgotten here.
units="$(find tests/prover -mindepth 1 -maxdepth 1 -type d | wc -l)"
if [ "$units" -ne "$count" ]; then
   echo "prover-tests: $units units, $count tried" >&2
   failed=1
fi
[ "$failed" -eq 0 ] || exit 1
echo "prover-tests: $count units, the prover and the step agree"

#!/bin/bash
#  check.sh: the check command. It runs every check, with the same steps
#  on the developer's machine and in continuous integration.
#
#     scripts/check.sh            every step, in order
#     scripts/check.sh STEP ...   the steps named, in the order given
#     scripts/check.sh --list     the steps, one per line
#
#  Each job of continuous integration runs one or more steps. Exit
#  status: 0 every step passed, 1 a step failed, 2 a step is unknown.

set -uo pipefail
cd "$(dirname "$0")/.." || exit 2

#  The step lint: the tests of the link check, then the link check over
#  its scope, the long dashes, and the tests of every other script.
step_lint() {
   local t failed=0
   python3 -I scripts/check-links-test.py || return 1
   python3 -I scripts/check-links.py README.md CONTRIBUTING.md GOVERNANCE.md SECURITY.md CODE_OF_CONDUCT.md CHANGELOG.md changelog.d docs || return 1
   scripts/check-dashes.sh || return 1
   for t in scripts/*-test.sh scripts/*-test.py; do
      [ -e "$t" ] || continue
      [ "$t" = scripts/check-links-test.py ] && continue
      case "$t" in
         *.py) python3 -I "$t" || failed=1 ;;
         *)    bash "$t" || failed=1 ;;
      esac
   done
   return "$failed"
}

#  The step matrix: the format of the requirements matrix. Its tests run
#  in the step lint.
step_matrix() { python3 -I scripts/check-matrix.py; }

#  The steps of the stack, and STACK_STEPS, their names in order.
#  The steps of the Ada/SPARK stack, with the toolchain that alire.toml
#  pins, provisioned by Alire.
STACK_STEPS="build test prove prover"
step_build() { alr -n build; }
step_test() {
   alr -n exec -- gprbuild -P tests/symbolon_tests.gpr -p || return 1
   tests/bin/symbolon_tests
}
#  The prover configuration (provers, step budget, safety timeout) lives
#  in package Prove of symbolon.gpr, so that a plain gnatprove -P run
#  and this check prove the same thing. Every proof starts from a clean
#  session. The step builds first: the build writes the project file of
#  config/ and creates the library directories of the dependencies, and
#  GNATprove stops if either is missing. GNATprove accepts a pragma
#  Assume, a justified check and a unit outside the proof, so
#  check-proof.py looks for them after it.
step_prove() {
   alr -n build || return 1
   alr -n exec -- gnatprove -P symbolon.gpr --clean > /dev/null || return 1
   alr -n exec -- gnatprove -P symbolon.gpr -j0 --checks-as-errors=on || return 1
   python3 -I scripts/check-proof.py
}
#  The step prover: the step prove on small units, with the prover itself.
#  The tests of the step prove with a stub run in the step lint.
step_prover() { tests/prover/run.sh; }

STEPS="lint matrix $STACK_STEPS"

if [ "${1:-}" = --list ]; then
   printf '%s\n' $STEPS
   exit 0
fi
[ "$#" -gt 0 ] || set -- $STEPS
for step in "$@"; do
   case " $STEPS " in
      *" $step "*) ;;
      *) echo "check: no step $step; the steps are: $STEPS" >&2; exit 2 ;;
   esac
done
for step in "$@"; do
   echo "check: $step"
   if ! "step_$step"; then
      echo "check: $step failed" >&2
      exit 1
   fi
done
echo "check: passed ($*)"

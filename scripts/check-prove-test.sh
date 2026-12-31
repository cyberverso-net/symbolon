#!/bin/bash
#  The tests of the step prove of scripts/check.sh, with a stub in place
#  of alr that records each call and fails the one it is told to: the
#  build comes before GNATprove, which starts from a clean session and
#  turns unproved checks into errors; a failed build, a failed cleaning
#  and a failed proof each fail the step at once; and so does a fault that
#  only check-proof.py sees. Run by the lint step of the check command.

set -uo pipefail
cd "$(dirname "$0")/.." || exit 1
T="$(mktemp -d)"
trap 'rm -rf "$T"' EXIT
fail() { echo "check-prove-test: $1" >&2; exit 1; }

R="$T/repo"
mkdir -p "$R/scripts" "$R/src" "$R/obj/development/gnatprove" "$T/bin"
cp scripts/check.sh scripts/check-proof.py "$R/scripts/"
#  A unit in the proof, and its result.
printf 'package Lib with SPARK_Mode is\nend Lib;\n' > "$R/src/lib.ads"
cat > "$R/obj/development/gnatprove/lib.spark" <<'RESULT'
{"progress": "PROGRESS_PROOF", "stop_reason": "STOP_REASON_NONE", "spark": {" 1": "all"},
 "proof": [], "flow": [], "pragma_assume": [], "skip_proof": [], "skip_flow_proof": [],
 "entities": {" 1": {"name": "Lib", "sloc": [{"file": "lib.ads", "line": 1, "column": 9}]}}}
RESULT
cat > "$T/bin/alr" <<'STUB'
#!/bin/bash
case " $* " in
   *" build "*)   call=build ;;
   *" --clean "*) call=clean ;;
   *gnatprove*" --checks-as-errors=on "*) call=proof ;;
   *)             call="unexpected: $*" ;;
esac
echo "$call" >> "$CALLS"
[ "$call" != "$FAILS" ]
STUB
chmod +x "$T/bin/alr"

#  run FAILS: the step prove, with the call FAILS failing. Sets status,
#  out, its output, and calls, the calls made, in order.
run() {
   : > "$T/calls"
   out="$(CALLS="$T/calls" FAILS="$1" PATH="$T/bin:$PATH" \
      "$R/scripts/check.sh" prove 2>&1)"
   status=$?
   calls="$(tr '\n' ' ' < "$T/calls")"
}

#  1. Every call succeeds: the build first, then the proof from a clean
#  session.
run none
[ "$status" -eq 0 ] || fail "success: status $status, $out"
[ "$calls" = "build clean proof " ] || fail "success: calls $calls"

#  2. The build fails: status 1, and GNATprove is not called.
run build
[ "$status" -eq 1 ] || fail "failed build: status $status"
[ "$calls" = "build " ] || fail "failed build: calls $calls"

#  3. The cleaning fails: status 1, and nothing is proved.
run clean
[ "$status" -eq 1 ] || fail "failed cleaning: status $status"
[ "$calls" = "build clean " ] || fail "failed cleaning: calls $calls"

#  4. The proof fails: status 1.
run proof
[ "$status" -eq 1 ] || fail "failed proof: status $status"

#  5. GNATprove succeeds on a unit with a pragma Assume: status 1, the
#  file and line named.
printf 'package body Lib with SPARK_Mode is\nbegin\n   pragma Assume (False);\nend Lib;\n' \
   > "$R/src/lib.adb"
run none
[ "$status" -eq 1 ] || fail "pragma Assume: status $status"
grep -q '^src/lib.adb:3: ' <<< "$out" || fail "pragma Assume: not named, $out"

echo "check-prove-test: 5 cases passed"

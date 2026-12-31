#!/bin/bash
#  The tests of the step prove of scripts/check.sh, with a stub in place
#  of alr that records each call and fails the one it is told to: the
#  build comes before GNATprove, a failed build stops the step before
#  GNATprove runs, and a failed proof fails the step. Run by the lint step
#  of the check command.

set -uo pipefail
cd "$(dirname "$0")/.." || exit 1
T="$(mktemp -d)"
trap 'rm -rf "$T"' EXIT
fail() { echo "check-prove-test: $1" >&2; exit 1; }

mkdir -p "$T/repo/scripts" "$T/bin"
cp scripts/check.sh "$T/repo/scripts/"
cat > "$T/bin/alr" <<'STUB'
#!/bin/bash
case " $* " in
   *" build "*)   call=build ;;
   *" --clean "*) call=clean ;;
   *gnatprove*)   call=proof ;;
   *)             call="unexpected: $*" ;;
esac
echo "$call" >> "$CALLS"
[ "$call" != "$FAILS" ]
STUB
chmod +x "$T/bin/alr"

#  run FAILS: the step prove, with the call FAILS failing. Sets status,
#  and calls, the calls made, in order.
run() {
   : > "$T/calls"
   CALLS="$T/calls" FAILS="$1" PATH="$T/bin:$PATH" \
      "$T/repo/scripts/check.sh" prove > /dev/null 2>&1
   status=$?
   calls="$(tr '\n' ' ' < "$T/calls")"
}

#  1. Every call succeeds: the build first, then the proof from a clean
#  session.
run none
[ "$status" -eq 0 ] || fail "success: status $status"
[ "$calls" = "build clean proof " ] || fail "success: calls $calls"

#  2. The build fails: status 1, and GNATprove is not called.
run build
[ "$status" -eq 1 ] || fail "failed build: status $status"
[ "$calls" = "build " ] || fail "failed build: calls $calls"

#  3. The proof fails: status 1.
run proof
[ "$status" -eq 1 ] || fail "failed proof: status $status"

echo "check-prove-test: 3 cases passed"

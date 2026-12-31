#!/usr/bin/env python3
"""The tests of scripts/check-matrix.py, on temporary trees.

Each case writes the files of a small matrix, runs the checker on it
and compares the places and the rules it reports with those expected,
so that a valid matrix that is refused fails as surely as a broken row
that is let through. Run by the lint step of the check command; needs
only Python 3.
"""

import os
import subprocess
import sys
import tempfile

CHECKER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "check-matrix.py")

COLUMNS = ("id,source,clause,level,role,flow,summary,status,reason,confirmed,"
           "implemented_by,verified_by,class")
ONE = "VP-8.3-01,OpenID4VP 1.0,8.3,must,holder,all,One.,applicable,,2026-12-31,,,"
TWO = 'VP-8.3-02,OpenID4VP 1.0,8.3,,verifier,redirect,"Two, and ""more"" (VP-8.3-01).",applicable,,,,,'
OUT = "VP-10-01,OpenID4VP 1.0,10,may,,,Three.,not-concerned,An issuer.,,,,"
ANNEX = "VP-B.2-01,OpenID4VP 1.0,B.2,must-not,both,all,Four.,excluded,ADR-0002,,,,"
ISO5 = ("ISO5-9.1-01,ISO/IEC 18013-5:2021,9.1,should,both,redirect;dc-api-openid4vp,Five.,"
        "applicable,,,Symbolon.A;Symbolon.B,proof of the code;test,proved;tested")
HAIP = "HAIP-5-01,HAIP 1.0,5,should-not,verifier,all,Seven.,applicable,,,C,,trusted"
HAIP2 = "HAIP-5-02,HAIP 1.0,5,,both,dc-api-openid4vp,Eight.,applicable,,,A;B,,trusted;out-of-scope"
ISO7 = "ISO7-C.1-01,ISO/IEC TS 18013-7:2025,C.1,must,holder,dc-api-iso,Six.,applicable,,,,,"

HEAD = "| Section | Rows | State | Note |\n| --- | --- | --- | --- |\n"
VP_ENTRIES = ["| 8.3 | 2 | partial | |", "| 10 | 1 | complete | |", "| B.2 | 1 | complete | |",
              "| C | 0 | excluded | ADR-0002 |"]
RETIRED = ("| Identifier | Date | Reason | Replaced by |\n| --- | --- | --- | --- |\n")


def matrix(*rows):
    return "\n".join((COLUMNS,) + rows) + "\n"


def coverage(entries=None, retired="None.\n", more=""):
    """Entries start at line 7 of the file."""
    return ("# Coverage\n\n## OpenID4VP 1.0\n\n" + HEAD
            + "\n".join(VP_ENTRIES if entries is None else entries) + "\n" + more
            + "\n## Retired identifiers\n\n" + retired)


def vp(*rows, **files):
    """The valid matrix of OpenID4VP, with other rows when given."""
    tree = {"openid4vp.csv": matrix(*(rows or (ONE, TWO, OUT, ANNEX))), "coverage.md": coverage()}
    tree.update({name.replace("__", "."): body for name, body in files.items()})
    return tree


def changed(row, old, new):
    """The matrix with one text of one of its rows changed."""
    assert row.count(old) >= 1, (row, old)
    return vp(*(r.replace(old, new, 1) if r == row else r for r in (ONE, TWO, OUT, ANNEX)))


#  Each case: its name, the files, and the failures expected, each as
#  file:line and the rule.
CASES = [
    ("a valid matrix of three sources, and a file of the system",
     dict(vp(), **{
         ".DS_Store": "x",
         "iso-18013-5.csv": matrix(ISO5), "iso-18013-7.csv": matrix(ISO7),
         "coverage.md": coverage(more="\n## ISO/IEC 18013-5:2021\n\n" + HEAD
                                 + "| 9.1 | 1 | partial | |\n\n## ISO/IEC TS 18013-7:2025\n\n"
                                 + HEAD + "| C.1 | 1 | partial | |\n")}),
     []),
    ("a valid file of HAIP, and the retired identifiers of another source",
     dict(vp(), **{
         "haip.csv": matrix(HAIP, HAIP2),
         "coverage.md": coverage(
             VP_ENTRIES + ["| D | 0 | not-concerned | An issuer \\| a wallet |"],
             more="\n## HAIP 1.0\n\n" + HEAD + "| 5 | 2 | complete ||\n",
             retired=RETIRED + "| VP-8.3-03 | 2027-01-02 | Split. | VP-8.3-04 |\n"
             + "| VP-8.3-04 | 2027-01-03 | Removed. | |\n")}),
     []),
    ("a clause whose number starts as that of an excluded one",
     vp(coverage__md=coverage(VP_ENTRIES + ["| 1 | 0 | excluded | ADR-0002 |"])), []),
    ("a header with quoted names",
     vp(openid4vp__csv='"id","source"' + matrix(ONE, TWO, OUT, ANNEX)[len("id,source"):]), []),
    ("a header with a quote that does not end",
     vp(openid4vp__csv=matrix(ONE).replace("id", '"id', 1)), ["openid4vp.csv:1 columns"]),
    ("a missing column",
     vp(openid4vp__csv=matrix(ONE).replace("level,", "", 1)), ["openid4vp.csv:1 columns"]),
    ("a column out of order",
     vp(openid4vp__csv=matrix(ONE).replace("level,role", "role,level", 1)),
     ["openid4vp.csv:1 columns"]),
    ("a row with a field too few", changed(TWO, ",,,,,", ",,,,"), ["openid4vp.csv:3 columns"]),

    ("a row with a field too many", changed(ONE, "One.", "One, two."), ["openid4vp.csv:2 columns"]),
    ("a level outside the set", changed(ONE, ",must,", ",shall,"), ["openid4vp.csv:2 level"]),
    ("a role outside the set", changed(ONE, ",holder,", ",wallet,"), ["openid4vp.csv:2 role"]),
    ("a status outside the set", changed(ONE, "applicable", "open"), ["openid4vp.csv:2 status"]),
    ("a class outside the set", changed(ONE, "12-31,,,", "12-31,A,t,checked"),
     ["openid4vp.csv:2 class"]),
    ("fewer classes than units", changed(ONE, "12-31,,,", "12-31,A;B,t,proved"),
     ["openid4vp.csv:2 class"]),
    ("a unit and no class", changed(ONE, "12-31,,,", "12-31,A,t,"), ["openid4vp.csv:2 class"]),
    ("a class and no unit", changed(ONE, "12-31,,,", "12-31,,,proved"),
     ["openid4vp.csv:2 class"]),
    ("the source of another file", changed(ONE, "OpenID4VP 1.0", "HAIP 1.0"),
     ["openid4vp.csv:2 source"]),
    ("a flow of another source", changed(ONE, ",all,", ",dc-api-iso,"), ["openid4vp.csv:2 flow"]),
    ("every flow named, in place of all",
     changed(ONE, ",all,", ",redirect;dc-api-openid4vp,"), ["openid4vp.csv:2 flow"]),
    ("flows out of order",
     dict(vp(), **{
         "iso-18013-5.csv": matrix(ISO5.replace("redirect;dc-api-openid4vp",
                                                "dc-api-openid4vp;redirect")),
         "coverage.md": coverage(more="\n## ISO/IEC 18013-5:2021\n\n" + HEAD
                                 + "| 9.1 | 1 | partial | |\n")}),
     ["iso-18013-5.csv:2 flow"]),
    ("all, for a source with one flow",
     dict(vp(), **{
         "iso-18013-7.csv": matrix(ISO7.replace("dc-api-iso", "all")),
         "coverage.md": coverage(more="\n## ISO/IEC TS 18013-7:2025\n\n" + HEAD
                                 + "| C.1 | 1 | partial | |\n")}),
     ["iso-18013-7.csv:2 flow"]),
    ("an applicable row without a role", changed(ONE, ",holder,", ",,"), ["openid4vp.csv:2 role"]),
    ("an applicable row without a flow", changed(ONE, ",all,", ",,"), ["openid4vp.csv:2 flow"]),
    ("a summary of spaces", changed(ONE, "One.", "  "), ["openid4vp.csv:2 summary"]),
    ("a space after a separator", changed(ONE, "12-31,,,", "12-31,A; B,t,proved;tested"),
     ["openid4vp.csv:2 implemented_by"]),
    ("an empty summary", changed(ONE, "One.", ""), ["openid4vp.csv:2 summary"]),
    ("a list with an empty value", changed(ONE, "12-31,,,", "12-31,,t;,"),
     ["openid4vp.csv:2 verified_by"]),

    ("an identifier used twice", changed(TWO, "VP-8.3-02", "VP-8.3-01"),
     ["openid4vp.csv:3 duplicate identifier"]),
    ("the prefix of another source", changed(OUT, "VP-10-01", "HAIP-10-01"),
     ["openid4vp.csv:4 identifier"]),
    ("a sequence number of one digit", changed(OUT, "VP-10-01", "VP-10-1"),
     ["openid4vp.csv:4 identifier"]),
    ("a sequence number 00", changed(OUT, "VP-10-01", "VP-10-00"), ["openid4vp.csv:4 identifier"]),
    ("the clause of the identifier is not that of the row", changed(OUT, "VP-10-01", "VP-11-01"),
     ["openid4vp.csv:4 identifier"]),
    ("a clause in the wrong form",
     changed(OUT, "VP-10-01,OpenID4VP 1.0,10,", "VP-10.-01,OpenID4VP 1.0,10.,"),
     ["openid4vp.csv:4 clause", "coverage.md:8 coverage"]),
    ("a number passed over and not retired", changed(TWO, "VP-8.3-02", "VP-8.3-03"),
     ["openid4vp.csv:3 identifier"]),
    ("a row that names no row", changed(TWO, "(VP-8.3-01)", "(VP-8.3-09)"),
     ["openid4vp.csv:3 summary"]),
    ("two rows named", changed(OUT, "Three.", '"Three (VP-8.3-01, VP-8.3-02)."'), []),
    ("two rows named with another separator",
     changed(OUT, "Three.", "Three (VP-8.3-01; VP-8.3-02)."), ["openid4vp.csv:4 summary"]),
    ("a row named with more after its identifier",
     changed(TWO, "(VP-8.3-01)", "(VP-8.3-01-extra)"), ["openid4vp.csv:3 summary"]),
    ("a row named before the end", changed(OUT, "Three.", "Three (VP-8.3-01) and more."),
     ["openid4vp.csv:4 summary"]),
    ("a row named without parentheses", changed(OUT, "Three.", "Three VP-8.3-01"),
     ["openid4vp.csv:4 summary"]),
    ("a reason that names no row", changed(ANNEX, "ADR-0002", "See VP-8.3-09."),
     ["openid4vp.csv:5 reason"]),
    ("rows out of order", vp(ONE, TWO, ANNEX, OUT), ["openid4vp.csv:5 order"]),

    ("an excluded row without a reason", changed(ANNEX, "ADR-0002", ""),
     ["openid4vp.csv:5 reason"]),
    ("a not-concerned row without a reason", changed(OUT, "An issuer.", ""),
     ["openid4vp.csv:4 reason"]),
    ("a reason of spaces", changed(ANNEX, "ADR-0002", "  "), ["openid4vp.csv:5 reason"]),
    ("an applicable row with a reason", changed(ONE, "applicable,", "applicable,Why"),
     ["openid4vp.csv:2 reason"]),

    ("a date in another form", changed(ONE, "2026-12-31", "31/12/2026"),
     ["openid4vp.csv:2 confirmed"]),
    ("a date without hyphens", changed(ONE, "2026-12-31", "20261231"),
     ["openid4vp.csv:2 confirmed"]),
    ("a day that does not exist", changed(ONE, "2026-12-31", "2026-02-30"),
     ["openid4vp.csv:2 confirmed"]),

    ("a clause with rows and no coverage entry",
     vp(coverage__md=coverage(VP_ENTRIES[1:])),
     ["openid4vp.csv:2 coverage", "openid4vp.csv:3 coverage"]),
    ("a source with rows and no coverage table",
     dict(vp(), **{"iso-18013-7.csv": matrix(ISO7)}), ["coverage.md:1 coverage"]),
    ("a wrong number of rows",
     vp(coverage__md=coverage(["| 8.3 | 3 | partial | |"] + VP_ENTRIES[1:])),
     ["coverage.md:7 coverage"]),
    ("an entry used twice",
     vp(coverage__md=coverage(VP_ENTRIES + ["| 10 | 1 | complete | |"])),
     ["coverage.md:11 coverage"]),
    ("a state outside the set",
     vp(coverage__md=coverage(["| 8.3 | 2 | open | |"] + VP_ENTRIES[1:])),
     ["coverage.md:7 coverage"]),
    ("an entry with no rows and no reason",
     vp(coverage__md=coverage(VP_ENTRIES[:3] + ["| C | 0 | complete | |"])),
     ["coverage.md:10 coverage"]),
    ("a row in a subsection of an excluded entry",
     vp(coverage__md=coverage(VP_ENTRIES + ["| B | 0 | excluded | ADR-0002 |"])),
     ["openid4vp.csv:5 coverage", "coverage.md:9 coverage"]),
    ("a row in the clause of a not-concerned entry",
     vp(coverage__md=coverage(VP_ENTRIES[:2] + ["| B.2 | 1 | not-concerned | An issuer |"])),
     ["coverage.md:9 coverage"]),
    ("a row in a subsection of a not-concerned entry",
     vp(coverage__md=coverage(VP_ENTRIES[:2] + ["| B | 0 | not-concerned | An issuer |"])),
     ["openid4vp.csv:5 coverage"]),
    ("an entry that another entry covers",
     vp(coverage__md=coverage(VP_ENTRIES + ["| C.1 | 0 | complete | None. |"])),
     ["coverage.md:11 coverage"]),
    ("an excluded entry with no reason",
     vp(coverage__md=coverage(VP_ENTRIES[:3] + ["| C | 0 | excluded | |"])),
     ["coverage.md:10 coverage"]),
    ("a section in the wrong form",
     vp(coverage__md=coverage(VP_ENTRIES + ["| Annex D | 0 | complete | None. |"])),
     ["coverage.md:11 coverage"]),
    ("a coverage row with a cell too few",
     vp(coverage__md=coverage(["| 8.3 | 2 | partial |"] + VP_ENTRIES[1:])),
     ["coverage.md:7 coverage"]),
    ("a coverage row that is indented",
     vp(coverage__md=coverage(VP_ENTRIES + [" | 77 | 0 | complete | None. |"])),
     ["coverage.md:11 coverage"]),
    ("a coverage row without its first pipe",
     vp(coverage__md=coverage(VP_ENTRIES + ["77 | 9 | complete | |"])),
     ["coverage.md:11 coverage"]),
    ("a coverage row below a blank line",
     vp(coverage__md=coverage(VP_ENTRIES + ["", "| 77 | 0 | complete | None. |"])),
     ["coverage.md:12 coverage"]),
    ("a table before the first heading",
     vp(coverage__md=coverage().replace("# Coverage\n", "# Coverage\n" + HEAD, 1)),
     ["coverage.md:2 coverage", "coverage.md:3 coverage"]),
    ("a coverage table without its line of hyphens",
     vp(coverage__md=coverage(["| C | 0 | excluded | ADR-0002 |"] + VP_ENTRIES[:3])
        .replace("| --- | --- | --- | --- |\n", "", 1)), ["coverage.md:6 coverage"]),
    ("a line of hyphens with a cell too few",
     vp(coverage__md=coverage().replace("| --- | --- | --- | --- |", "| --- |", 1)),
     ["coverage.md:6 coverage"]),
    ("a line of hyphens with a cell too few, for the retired identifiers",
     vp(coverage__md=coverage(retired=RETIRED.replace("| --- | --- | --- | --- |", "| --- |"))),
     ["coverage.md:15 coverage"]),
    ("a coverage document with no table, and an identifier used twice",
     dict(changed(TWO, "VP-8.3-02", "VP-8.3-01"), **{"coverage.md": "# Coverage\n"}),
     ["openid4vp.csv:3 duplicate identifier", "coverage.md:1 coverage", "coverage.md:1 coverage"]),
    ("a coverage document with carriage returns",
     vp(coverage__md=coverage().replace("| 8.3 | 2 | partial | |", "| 8.3 | 2 | partial | |\r")),
     ["coverage.md:7 form"]),
    ("a coverage table inside a comment",
     vp(coverage__md=coverage().replace(HEAD, "<!--\n" + HEAD, 1)), ["coverage.md:5 coverage"]),
    ("a heading that is there twice",
     vp(coverage__md=coverage(more="\n## OpenID4VP 1.0\n\n" + HEAD + "\n".join(VP_ENTRIES) + "\n")),
     ["coverage.md:12 coverage"]),
    ("no heading for the retired identifiers",
     vp(coverage__md=coverage().split("\n## Retired")[0]), ["coverage.md:1 coverage"]),
    ("a coverage table for no matrix file",
     vp(coverage__md=coverage(more="\n## HAIP 1.0\n\n" + HEAD)), ["coverage.md:12 coverage"]),
    ("a coverage table with other columns",
     vp(coverage__md=coverage().replace("| State |", "| Status |", 1)),
     ["coverage.md:5 coverage"]),
    ("no coverage document, and an identifier used twice", {"openid4vp.csv": matrix(ONE, ONE)},
     ["coverage.md:1 coverage", "openid4vp.csv:3 duplicate identifier"]),

    ("a number passed over because it is retired",
     dict(changed(TWO, "VP-8.3-02", "VP-8.3-03"), **{"coverage.md": coverage(
         retired=RETIRED + "| VP-8.3-02 | 2027-01-02 | Split. | VP-8.3-03, VP-10-01 |\n")}),
     []),
    ("a retired identifier in use",
     vp(coverage__md=coverage(retired=RETIRED + "| VP-8.3-01 | 2027-01-02 | Removed. | |\n")),
     ["openid4vp.csv:2 retired identifier"]),
    ("a retired identifier with no date and no reason",
     vp(coverage__md=coverage(retired=RETIRED + "| VP-8.3-03 | | | |\n")),
     ["coverage.md:16 retired identifier", "coverage.md:16 retired identifier"]),
    ("a retired identifier with the number 00",
     vp(coverage__md=coverage(retired=RETIRED + "| VP-8.3-00 | 2027-01-02 | Removed. | |\n")),
     ["coverage.md:16 retired identifier"]),
    ("a retired identifier that is there twice",
     vp(coverage__md=coverage(retired=RETIRED + "| VP-8.3-03 | 2027-01-02 | Removed. | |\n" * 2)),
     ["coverage.md:17 retired identifier"]),
    ("a retired identifier replaced by itself",
     vp(coverage__md=coverage(
         retired=RETIRED + "| VP-8.3-03 | 2027-01-02 | Split. | VP-8.3-03 |\n")),
     ["coverage.md:16 retired identifier"]),
    ("a retired identifier after a number passed over",
     vp(coverage__md=coverage(retired=RETIRED + "| VP-8.3-09 | 2027-01-02 | Removed. | |\n")),
     ["coverage.md:16 identifier"]),
    ("a retired identifier replaced by no row",
     vp(coverage__md=coverage(
         retired=RETIRED + "| VP-8.3-03 | 2027-01-02 | Split. | VP-8.3-04 |\n")),
     ["coverage.md:16 retired identifier"]),

    ("a quote that is not doubled", changed(TWO, '""more""', '"more"'), ["openid4vp.csv:3 form"]),
    ("a line break inside a field", changed(TWO, "Two, and", "Two,\nand"),
     ["openid4vp.csv:3 form", "openid4vp.csv:4 form"]),
    ("lines that end with a carriage return",
     vp(openid4vp__csv=matrix(ONE, TWO, OUT, ANNEX).replace("\n", "\r\n")),
     ["openid4vp.csv:1 form"]),
    ("a byte order mark", vp(openid4vp__csv="\ufeff" + matrix(ONE)), ["openid4vp.csv:1 form"]),
    ("a last line that does not end", vp(openid4vp__csv=matrix(ONE, TWO, OUT, ANNEX)[:-1]),
     ["openid4vp.csv:5 form"]),
    ("a file that is not UTF-8",
     vp(openid4vp__csv=matrix(ONE, TWO, OUT, ANNEX).encode().replace(b"Three", b"Thr\xe9e")),
     ["openid4vp.csv:4 form"]),
    ("a file of no source", dict(vp(), **{"other.csv": matrix(ONE)}), ["other.csv:1 file"]),
    ("a matrix file with no row", dict(vp(), **{
        "haip.csv": matrix(), "coverage.md": coverage(more="\n## HAIP 1.0\n\n" + HEAD)}),
     ["haip.csv:1 file"]),
    ("a matrix file in another directory", dict(vp(), **{"more/haip.csv": matrix(HAIP)}),
     ["more:1 file"]),
    ("a directory with the name of a matrix file", dict(vp(), **{"haip.csv/a": "x\n"}),
     ["haip.csv:1 file"]),
    ("a very long summary, and a clause with a very long number",
     vp(ONE.replace("One.", "x" * 200000), TWO, OUT.replace(",10,", ",%s," % ("1" * 5000)), ANNEX),
     ["openid4vp.csv:4 clause", "coverage.md:8 coverage"]),
    ("no matrix file", {"coverage.md": "# Coverage\n"}, [".:1 file", "coverage.md:1 coverage"]),
]


def run(files):
    with tempfile.TemporaryDirectory() as root:
        for name, body in files.items():
            os.makedirs(os.path.dirname(os.path.join(root, name)), exist_ok=True)
            with open(os.path.join(root, name), "wb") as f:
                f.write(body if isinstance(body, bytes) else body.encode("utf-8"))
        out = subprocess.run([sys.executable, "-I", CHECKER, "."], cwd=root,
                             capture_output=True, text=True)
    reported = [" ".join(line.split(": ")[:2]) for line in out.stdout.splitlines()
                if not line.startswith("matrix:")]
    return out.returncode, reported, out.stdout + out.stderr


def main():
    failed = 0
    for name, files, expected in CASES:
        status, reported, text = run(files)
        if sorted(reported) != sorted(expected) or status != (1 if expected else 0):
            print("check-matrix-test: %s: expected %s, exit %d and:\n%s"
                  % (name, expected, status, text), file=sys.stderr)
            failed = 1
    #  The rows not yet confirmed are counted for each file, and are not
    #  a failure.
    status, _, text = run(vp())
    if status != 0 or "matrix: openid4vp.csv: 4 rows, 3 not confirmed\n" not in text:
        print("check-matrix-test: rows not confirmed: exit %d, %s" % (status, text),
              file=sys.stderr)
        failed = 1
    if failed:
        return 1
    print("check-matrix-test: %d cases passed" % (len(CASES) + 1))
    return 0


if __name__ == "__main__":
    sys.exit(main())

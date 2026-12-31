#!/usr/bin/env python3
"""The tests of scripts/check-matrix.py, on temporary trees.

Each case writes the files of a small matrix, runs the checker on it
and compares the places and the rules it reports with those expected,
so that a valid matrix that is refused fails as surely as a broken row
that is let through. Run by the lint step of the check command; needs
only Python 3.
"""

import importlib.util
import os
import re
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
SECTIONS = "sections/openid4vp.txt"
RETIRED = ("| Identifier | Date | Reason | Replaced by |\n| --- | --- | --- | --- |\n")


def matrix(*rows):
    return "\n".join((COLUMNS,) + rows) + "\n"


def coverage(entries=None, retired="None.\n", more=""):
    """Entries start at line 7 of the file."""
    return ("# Coverage\n\n## OpenID4VP 1.0\n\n" + HEAD
            + "\n".join(VP_ENTRIES if entries is None else entries) + "\n" + more
            + "\n## Retired identifiers\n\n" + retired)


def indexes(files):
    """An index for each source: the sections that its coverage table
    names, so that a case about another rule meets this one."""
    made = {}
    for name, source in (("openid4vp", "OpenID4VP 1.0"), ("haip", "HAIP 1.0"),
                         ("iso-18013-5", "ISO/IEC 18013-5:2021"),
                         ("iso-18013-7", "ISO/IEC TS 18013-7:2025")):
        if name + ".csv" in files:
            _, _, table = files.get("coverage.md", "").partition("\n## %s\n" % source)
            found = re.findall(r"^[ |]*((?:[0-9]+|[A-Z])(?:\.[0-9]+)*) \|",
                               table.partition("\n## ")[0], re.M)
            made["sections/%s.txt" % name] = "".join(
                section + "\n" for section in sorted(set(found or ["1"]), key=lambda section: [
                    (part.isalpha(), int(part) if part.isdigit() else 0, part)
                    for part in section.split(".")]))
    return made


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
        "haip.csv": matrix(),
        "coverage.md": coverage(more="\n## HAIP 1.0\n\n" + HEAD + "| 1 | 0 | complete | None. |\n")}),
     ["haip.csv:1 file"]),
    ("a matrix file in another directory", dict(vp(), **{"more/haip.csv": matrix(HAIP)}),
     ["more:1 file"]),
    ("a directory with the name of a matrix file", dict(vp(), **{"haip.csv/a": "x\n"}),
     ["haip.csv:1 file"]),
    ("a very long summary, and a clause with a very long number",
     vp(ONE.replace("One.", "x" * 200000), TWO, OUT.replace(",10,", ",%s," % ("1" * 5000)), ANNEX),
     ["openid4vp.csv:4 clause", "coverage.md:8 coverage"]),
    ("an index that the coverage table follows, with sections that an entry covers",
     vp(**{SECTIONS: "8.3\n10\nB.2\nC\nC.1\nC.1.2\nC.2\n"}), []),
    ("a section of the index with no coverage entry",
     vp(**{SECTIONS: "8\n8.3\n8.3.1\n10\nB\nB.2\nC\n"}),
     [SECTIONS + ":1 index", SECTIONS + ":3 index", SECTIONS + ":5 index"]),
    ("a section of the index whose number starts as that of an excluded entry",
     vp(coverage__md=coverage(["| 1 | 0 | excluded | ADR-0002 |"] + VP_ENTRIES),
        **{SECTIONS: "1\n1.1\n8.3\n10\n11\nB.2\nC\n"}), [SECTIONS + ":5 index"]),
    ("a coverage entry that the index lacks", vp(**{SECTIONS: "8.3\nB.2\nC\n"}),
     ["coverage.md:8 index"]),
    ("a source with no index", vp(**{"sections/.DS_Store": "x"}), [SECTIONS + ":1 index"]),
    ("a line of the index that is not a number, one that is empty, and one with a title",
     vp(**{SECTIONS: "8.3\n\n10 Title\nB.2\nAnnex C\n"}),
     [SECTIONS + ":2 index", SECTIONS + ":3 index", SECTIONS + ":5 index"]),
    ("an index out of order", vp(**{SECTIONS: "10\n8.3\nB.2\nC\n"}), [SECTIONS + ":2 index"]),
    ("a section that the index has twice", vp(**{SECTIONS: "8.3\n8.3\n10\nB.2\nC\n"}),
     [SECTIONS + ":2 index"]),
    ("an index with carriage returns", vp(**{SECTIONS: "8.3\r\n10\nB.2\nC\n"}),
     [SECTIONS + ":1 form"]),
    ("an index of a source with no matrix file",
     vp(**{SECTIONS: "8.3\n10\nB.2\nC\n", "sections/haip.txt": "1\n"}),
     ["sections/haip.txt:1 index"]),
    ("a file beside the index with its name and no extension",
     vp(**{SECTIONS: "8.3\n10\nB.2\nC\n", "sections/openid4vp": "8.3\n"}),
     ["sections/openid4vp:1 index"]),
    ("the note of an analysis that has not started, on other entries",
     vp(coverage__md=coverage(VP_ENTRIES + ["| D | 0 | complete | Not analysed yet |",
                                            "| E | 0 | partial | Not analysed yet |"])),
     ["coverage.md:11 coverage"]),
    ("that note on an entry that has rows",
     vp(coverage__md=coverage(["| 8.3 | 2 | partial | Not analysed yet |"] + VP_ENTRIES[1:])),
     ["coverage.md:7 coverage"]),
    ("a directory in place of an index", vp(**{SECTIONS + "/a": "8.3\n"}),
     [SECTIONS + ":1 index"]),
    ("a file in place of the directory of the indexes", vp(sections="8.3\n"),
     ["sections:1 file"]),
    ("no matrix file", {"coverage.md": "# Coverage\n"}, [".:1 file", "coverage.md:1 coverage"]),
]


def run(files, *options):
    if not any(name.startswith("sections") for name in files):
        files = dict(files, **indexes(files))
    with tempfile.TemporaryDirectory() as root:
        for name, body in files.items():
            os.makedirs(os.path.dirname(os.path.join(root, name)), exist_ok=True)
            with open(os.path.join(root, name), "wb") as f:
                f.write(body if isinstance(body, bytes) else body.encode("utf-8"))
        out = subprocess.run([sys.executable, "-I", CHECKER, *options, "."], cwd=root,
                             capture_output=True, text=True)
    reported = [" ".join(line.split(": ")[:2]) for line in out.stdout.splitlines()
                if not line.startswith("matrix:")]
    return out.returncode, reported, out.stdout + out.stderr


def sources_of_the_format():
    """The table of files of docs/specification/README.md, as the checker
    writes it."""
    path = os.path.join(os.path.dirname(CHECKER), "..", "docs", "specification", "README.md")
    with open(path, encoding="utf-8") as f:
        section = f.read().partition("\n## Files\n")[2].partition("\n## ")[0]
    rows = [[re.findall(r"`([^`]+)`", cell) for cell in line.split("|")[1:-1]]
            for line in section.split("\n") if line.startswith("|")][2:]
    return {file[0]: (source[0], prefix[0], flows) for source, file, prefix, flows in rows}


def main():
    failed = 0
    spec = importlib.util.spec_from_file_location("check_matrix", CHECKER)
    checker = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(checker)
    if checker.SOURCES != sources_of_the_format():
        print("check-matrix-test: SOURCES is not the table of files of the format",
              file=sys.stderr)
        failed = 1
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
    #  At the gate of a phase, an entry that is partial and a row that is
    #  not confirmed are failures, and so is a source of the format with
    #  no matrix file. Nothing else changes.
    absent = ["haip.csv:1 gate", "iso-18013-5.csv:1 gate", "iso-18013-7.csv:1 gate"]
    done = [row.replace("applicable,,,", "applicable,,2026-12-31,", 1) for row in (TWO,)]
    done += [OUT.replace("issuer.,,", "issuer.,2026-12-31,"),
             ANNEX.replace("ADR-0002,,", "ADR-0002,2026-12-31,")]
    ready = coverage([VP_ENTRIES[0].replace("partial", "complete")] + VP_ENTRIES[1:])
    date = "2026-12-31"
    others = {"haip.csv": matrix(HAIP.replace("applicable,,", "applicable,," + date)),
              "iso-18013-5.csv": matrix(ISO5.replace("applicable,,", "applicable,," + date)),
              "iso-18013-7.csv": matrix(ISO7.replace("applicable,,", "applicable,," + date))}
    tables = "".join("\n## %s\n\n%s| %s | 1 | complete | |\n" % (source, HEAD, section)
                     for source, section in (("HAIP 1.0", "5"), ("ISO/IEC 18013-5:2021", "9.1"),
                                             ("ISO/IEC TS 18013-7:2025", "C.1")))
    gates = [("a matrix that is ready",
              dict(vp(ONE, *done, coverage__md=ready.replace(
                  "\n## Retired", tables + "\n## Retired")),
                   **others), []),
             ("a source with no matrix file",
              dict(vp(ONE, *done, coverage__md=ready.replace(
                  "\n## Retired", tables.partition("\n## ISO/IEC TS")[0] + "\n\n## Retired")),
                   **{name: others[name] for name in ("haip.csv", "iso-18013-5.csv")}),
              ["iso-18013-7.csv:1 gate"]),
             ("an entry that is partial", vp(ONE, *done), ["coverage.md:7 gate"] + absent),
             ("rows not confirmed", vp(coverage__md=ready),
              ["openid4vp.csv:%d gate" % line for line in (3, 4, 5)] + absent)]
    for name, files, expected in gates:
        status, reported, text = run(files, "--gate")
        if sorted(reported) != sorted(expected) or status != (1 if expected else 0):
            print("check-matrix-test: gate: %s: expected %s, exit %d and:\n%s"
                  % (name, expected, status, text), file=sys.stderr)
            failed = 1
    #  An option that does not exist is not taken for a directory.
    if run(vp(), "--gates")[0] != 2:
        print("check-matrix-test: an unknown option is accepted", file=sys.stderr)
        failed = 1
    if failed:
        return 1
    print("check-matrix-test: %d cases passed" % (len(CASES) + len(gates) + 3))
    return 0


if __name__ == "__main__":
    sys.exit(main())

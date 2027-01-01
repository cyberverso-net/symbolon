#!/usr/bin/env python3
"""The tests of scripts/matrix-changes.py, on a temporary repository.

Each case makes two commits of a small matrix and compares the lines of
the three tables with those expected, and the identifiers that the script
refuses, so that a change that is not listed fails as surely as a line
that should not be there. Run by the lint step of the check command;
needs only Python 3 and git.
"""

import concurrent.futures
import os
import subprocess
import sys
import tempfile

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "matrix-changes.py")
DIRECTORY = "docs/specification/requirements/"

COLUMNS = ("id,source,clause,level,role,flow,summary,status,reason,confirmed,"
           "implemented_by,verified_by,class")
ONE = "VP-8.3-01,OpenID4VP 1.0,8.3,must,holder,all,One.,applicable,,2026-12-31,,,"
TWO = 'VP-8.3-02,OpenID4VP 1.0,8.3,,verifier,redirect,"Two, too.",excluded,ADR-0002,,,,'
HAIP = "HAIP-5-01,HAIP 1.0,5,should,verifier,all,Three.,applicable,,,,,"
RETIRED = "| Identifier | Date | Reason | Replaced by |\n| --- | --- | --- | --- |\n"
OLD = "| VP-9-01 | 2026-12-30 | Split. | VP-9-02, VP-9-03 |\n"


def tree(*rows, retired="", **files):
    """The files of a matrix, with these rows for OpenID4VP."""
    made = {"openid4vp.csv": "\n".join((COLUMNS,) + rows) + "\n",
            "coverage.md": "# Coverage\n\n## OpenID4VP 1.0\n\n| Section | Rows | State | Note |\n"
                           "| --- | --- | --- | --- |\n| 8.3 | 2 | partial | |\n\n"
                           "## Retired identifiers\n\n"
                           + (RETIRED + retired if retired else "None.\n")}
    made.update({name.replace("__", "."): text for name, text in files.items()})
    return made


def entries(*lines):
    """The files of a matrix, with these entries in the coverage table."""
    made = tree(ONE, TWO)
    made["coverage.md"] = made["coverage.md"].replace(
        "| 8.3 | 2 | partial | |\n", "".join("| %s |\n" % line for line in lines))
    return made


BOTH = tree(ONE, TWO)
EMPTY = "(empty)"
HEAD = ["| Identifier | Field | Before | After |", "| --- | --- | --- | --- |"]
COVERAGE_HEAD = ["| Source | Section | State before | Note before | State after | Note after |",
                 "| --- | --- | --- | --- | --- | --- |"]
TEXT_HEAD = ["| Identifier | Summary before | Summary after | Confirmed before | Confirmed after |",
             "| --- | --- | --- | --- | --- |"]
VP = "OpenID4VP 1.0"
DATE = "2026-12-31"

#  Each case: its name, the files before, the files after, and the lines
#  of the list as identifier, field, before, after.
CASES = [
    ("no change", BOTH, BOTH, []),
    ("a status, with its reason", BOTH, tree(ONE.replace("applicable,", "excluded,ADR-0002"), TWO),
     [("VP-8.3-01", "status", "applicable", "excluded"),
      ("VP-8.3-01", "reason", EMPTY, "ADR-0002")]),
    ("a reason", BOTH, tree(ONE, TWO.replace("ADR-0002", "ADR-0006")),
     [("VP-8.3-02", "reason", "ADR-0002", "ADR-0006")]),
    ("a level", BOTH, tree(ONE.replace("must", "should"), TWO),
     [("VP-8.3-01", "level", "must", "should")]),
    ("a level that is given", BOTH, tree(ONE, TWO.replace("8.3,,", "8.3,may,")),
     [("VP-8.3-02", "level", EMPTY, "may")]),
    ("a role", BOTH, tree(ONE.replace("holder", "both"), TWO),
     [("VP-8.3-01", "role", "holder", "both")]),
    ("a flow", BOTH, tree(ONE.replace(",all,", ",redirect,"), TWO),
     [("VP-8.3-01", "flow", "all", "redirect")]),
    ("a row that is removed", BOTH, tree(ONE),
     [("VP-8.3-02", "row", "excluded", "removed")]),
    ("a row that is removed and retired", tree(ONE, TWO, retired=OLD),
     tree(ONE, retired=OLD + "| VP-8.3-02 | 2026-12-31 | Not a statement. | |\n"),
     [("VP-8.3-02", "row", "excluded", "removed"),
      ("VP-8.3-02", "identifier", "not retired", "retired: Not a statement.")]),
    ("a row that two others replace", BOTH,
     tree(ONE, TWO.replace("-02", "-03"), TWO.replace("-02", "-04"),
          retired="| VP-8.3-02 | 2026-12-31 | Split. | VP-8.3-03, VP-8.3-04 |\n"),
     [("VP-8.3-02", "row", "excluded", "removed"),
      ("VP-8.3-02", "identifier", "not retired",
       "retired: Split. Replaced by VP-8.3-03, VP-8.3-04")]),
    ("one retirement of two", BOTH,
     tree(retired="| VP-8.3-02 | 2026-12-31 | Not a statement. | |\n"),
     [("VP-8.3-01", "row", "applicable", "removed"),
      ("VP-8.3-02", "row", "excluded", "removed"),
      ("VP-8.3-02", "identifier", "not retired", "retired: Not a statement.")]),
    ("a retirement that is removed", tree(ONE, TWO, retired=OLD), BOTH,
     [("VP-9-01", "identifier", "retired: Split. Replaced by VP-9-02, VP-9-03", "not retired")]),
    ("an identifier that is retired and replaced", BOTH,
     tree(ONE, TWO, retired=OLD),
     [("VP-9-01", "identifier", "not retired", "retired: Split. Replaced by VP-9-02, VP-9-03")]),
    ("a retired identifier that is used again", tree(ONE, retired=OLD.replace("9-01", "8.3-02")),
     BOTH, [("VP-8.3-02", "identifier", "retired: Split. Replaced by VP-9-02, VP-9-03",
             "not retired")]),
    ("a retired identifier that is used again and stays in the table",
     tree(ONE, retired=OLD.replace("9-01", "8.3-02")),
     tree(ONE, TWO, retired=OLD.replace("9-01", "8.3-02")), []),
    ("two retired identifiers that are used again",
     tree(HAIP, retired=OLD.replace("9-01", "8.3-01") + OLD.replace("9-01", "8.3-02")),
     tree(ONE, TWO, HAIP),
     [("VP-8.3-01", "identifier", "retired: Split. Replaced by VP-9-02, VP-9-03",
       "not retired"),
      ("VP-8.3-02", "identifier", "retired: Split. Replaced by VP-9-02, VP-9-03",
       "not retired")]),
    ("an identifier that stays retired", tree(ONE, retired=OLD), tree(ONE, TWO, retired=OLD), []),
    ("a retired identifier that is used again, and a row that is removed",
     tree(ONE, retired=OLD.replace("9-01", "8.3-02")), tree(TWO),
     [("VP-8.3-01", "row", "applicable", "removed"),
      ("VP-8.3-02", "identifier", "retired: Split. Replaced by VP-9-02, VP-9-03",
       "not retired")]),
    ("another reason for a retired identifier", tree(ONE, TWO, retired=OLD),
     tree(ONE, TWO, retired=OLD.replace("Split.", "Moved \\| merged.")),
     [("VP-9-01", "reason retired", "Split.", "Moved \\| merged.")]),
    ("another replacement, which the reason names",
     tree(ONE, TWO, retired=OLD.replace("VP-9-02, VP-9-03", "VP-9-02")),
     tree(ONE, TWO, retired=OLD.replace("Split. | VP-9-02, VP-9-03",
                                        "Split. Replaced by VP-9-02 | ")),
     [("VP-9-01", "reason retired", "Split.", "Split. Replaced by VP-9-02"),
      ("VP-9-01", "replaced by", "VP-9-02", EMPTY)]),
    ("a heading with a space after it, as the check of the matrix allows", BOTH,
     dict(BOTH, **{"coverage.md": BOTH["coverage.md"].replace("identifiers\n", "identifiers \n")}),
     []),
    ("a table after that of the retired", BOTH,
     dict(BOTH, **{"coverage.md": BOTH["coverage.md"]
                           + "\n## More\n\n| Section | Rows | State | Note |\n"
                           "| --- | --- | --- | --- |\n| 1 | 0 | partial | New. |\n"}), []),
    ("a file that is removed", dict(BOTH, **{"haip.csv": COLUMNS + "\n" + HAIP + "\n"}), BOTH,
     [("HAIP-5-01", "row", "applicable", "removed")]),
    ("what is not a change of applicability",
     BOTH, dict(tree(ONE.replace("2026-12-31", ""), TWO, TWO.replace("-02", "-03")),
                **{"haip.csv": COLUMNS + "\n" + HAIP + "\n"}), []),
    ("rows in another order", BOTH, tree(TWO, ONE), []),
    ("a matrix that is new", {}, BOTH, []),
    ("a matrix that is removed", BOTH, {},
     [("VP-8.3-01", "row", "applicable", "removed"), ("VP-8.3-02", "row", "excluded", "removed")]),
    ("a column that is new", BOTH,
     dict(BOTH, **{"openid4vp.csv": "\n".join((COLUMNS + ",more", ONE + ",x",
                                               TWO.replace("ADR-0002", "None") + ",y")) + "\n"}),
     [("VP-8.3-02", "reason", "ADR-0002", "None")]),
    ("a value that would break the table or hide a text", BOTH,
     tree(ONE, TWO.replace("ADR-0002", "a|b <!-- c & d")),
     [("VP-8.3-02", "reason", "ADR-0002", "a\\|b &lt;!-- c &amp; d")]),
    ("a value with a line of a table in it", BOTH, tree(ONE, TWO.replace("ADR-0002", '"a\n| b"')),
     [("VP-8.3-02", "reason", "ADR-0002", "a\\\\n\\| b")]),
    ("a value with a link that shows nothing", BOTH, tree(ONE, TWO.replace("ADR-0002", "[](`x`)")),
     [("VP-8.3-02", "reason", "ADR-0002", "\\[\\](\\`x\\`)")]),
    ("a value with markup and spaces", BOTH, tree(ONE, TWO.replace("ADR-0002", " a  *b* _c_ ~$d")),
     [("VP-8.3-02", "reason", "ADR-0002",
       "\\\\x20a\\\\x20 \\*b\\* \\_c\\_ \\~\\$d")]),
    ("a value with the text that stands for a line end", BOTH,
     tree(ONE, TWO.replace("ADR-0002", "a\\nb")),
     [("VP-8.3-02", "reason", "ADR-0002", "a" + "\\" * 4 + "nb")]),
    ("values that look the same", BOTH, tree(ONE, TWO.replace("ADR-0002", "ADR-0002\u200b ")),
     [("VP-8.3-02", "reason", "ADR-0002", "ADR-0002\\\\u200b\\\\x20")]),
]

#  The same for the entries of the coverage table, with the lines as
#  source, section, and the state and the note before and after.
ENTRIES = [
    ("an entry that becomes excluded", entries("5 | 0 | partial | Not yet"),
     entries("5 | 0 | excluded | ADR-0002"),
     [(VP, "5", "partial", "Not yet", "excluded", "ADR-0002")]),
    ("an entry that becomes not-concerned", entries("5 | 1 | complete |"),
     entries("5 | 0 | not-concerned | Issuers."),
     [(VP, "5", "complete", EMPTY, "not-concerned", "Issuers.")]),
    ("an entry that is no longer excluded", entries("5 | 0 | excluded | ADR-0002"),
     entries("5 | 1 | complete |"),
     [(VP, "5", "excluded", "ADR-0002", "complete", EMPTY)]),
    ("an entry that is no longer not-concerned", entries("5 | 0 | not-concerned | Issuers."),
     entries("5 | 0 | partial | Not yet"),
     [(VP, "5", "not-concerned", "Issuers.", "partial", "Not yet")]),
    ("an entry that goes from one state to the other, with the same note",
     entries("5 | 0 | excluded | Both."), entries("5 | 0 | not-concerned | Both."),
     [(VP, "5", "excluded", "Both.", "not-concerned", "Both.")]),
    ("another note for an excluded entry", entries("5 | 0 | excluded | ADR-0002"),
     entries("5 | 0 | excluded | a \\| b"),
     [(VP, "5", "excluded", "ADR-0002", "excluded", "a \\| b")]),
    ("another note for a not-concerned entry", entries("5 | 0 | not-concerned | One."),
     entries("5 | 0 | not-concerned | Two."),
     [(VP, "5", "not-concerned", "One.", "not-concerned", "Two.")]),
    ("an excluded entry that is added, in place of its subsections",
     entries("5 | 0 | partial | x", "5.1 | 0 | partial | x"),
     entries("5 | 0 | partial | x", "5.1 | 0 | excluded | y", "5.2 | 0 | excluded | z"),
     [(VP, "5.1", "partial", "x", "excluded", "y"),
      (VP, "5.2", "no entry", EMPTY, "excluded", "z")]),
    ("a not-concerned entry that is removed",
     entries("5 | 0 | partial | x", "6 | 0 | not-concerned | y"), entries("5 | 0 | partial | x"),
     [(VP, "6", "not-concerned", "y", "no entry", EMPTY)]),
    ("the same section of another source", entries("5 | 0 | excluded | x"),
     dict(BOTH, **{"coverage.md": entries("5 | 0 | excluded | x")["coverage.md"].replace(
         "## OpenID4VP 1.0", "## HAIP 1.0")}),
     [(VP, "5", "excluded", "x", "no entry", EMPTY),
      ("HAIP 1.0", "5", "no entry", EMPTY, "excluded", "x")]),
    ("a coverage table that is new", {}, entries("5 | 0 | excluded | x", "6 | 0 | partial | y"),
     [(VP, "5", "no entry", EMPTY, "excluded", "x")]),
    ("the progress of an analysis",
     entries("5 | 0 | partial | x", "6 | 1 | complete |", "7 | 0 | partial | x",
             "8 | 1 | partial |"),
     entries("5 | 1 | complete |", "6 | 1 | partial | y", "7 | 0 | partial | z",
             "9 | 1 | complete |"),
     []),
    ("entries in another order",
     entries("5 | 0 | excluded | x", "6 | 0 | not-concerned | y"),
     entries("6 | 0 | not-concerned | y", "5 | 0 | excluded | x"), []),
]

#  The same for the text of a confirmed row, with the lines as
#  identifier, and the summary and the date before and after.
TEXTS = [
    ("a summary that is the same, with another date", BOTH,
     tree(ONE.replace(DATE, "2027-01-01"), TWO), []),
    ("a meaning that is reversed, with the same date", BOTH,
     tree(ONE.replace("One.", "Not one."), TWO),
     [("VP-8.3-01", "One.", "Not one.", DATE, DATE)]),
    ("a text that changes, with the date emptied", BOTH,
     tree(ONE.replace("One.", "Uno.").replace(DATE, ""), TWO),
     [("VP-8.3-01", "One.", "Uno.", DATE, EMPTY)]),
    ("a text that changes, with a new date", BOTH,
     tree(ONE.replace("One.", "Uno.").replace(DATE, "2027-01-01"), TWO),
     [("VP-8.3-01", "One.", "Uno.", DATE, "2027-01-01")]),
    ("a text that differs by a space", BOTH, tree(ONE.replace("One.", "One. "), TWO),
     [("VP-8.3-01", "One.", "One.\\\\x20", DATE, DATE)]),
    ("the text of a row that was not confirmed", BOTH,
     tree(ONE, TWO.replace("Two, too.", "Deux.")), []),
    ("the text of a row that is confirmed by the same change", BOTH,
     tree(ONE, TWO.replace("Two, too.", "Deux.").replace("ADR-0002,", "ADR-0002," + DATE)), []),
    ("a new row that is excluded, and one that is not-concerned", tree(ONE),
     tree(ONE, TWO, TWO.replace("-02", "-03").replace("excluded", "not-concerned")), []),
]

#  The identifiers that leave the matrix with no retirement: the script
#  names them, makes the list and fails.
GONE = {
    "a row that is removed": ["VP-8.3-02"],
    "a file that is removed": ["HAIP-5-01"],
    "a matrix that is removed": ["VP-8.3-01", "VP-8.3-02"],
    "a row and an entry": ["VP-8.3-02"],
    "a retirement that is removed": ["VP-9-01"],
    "one retirement of two": ["VP-8.3-01"],
    "a retired identifier that is used again, and a row that is removed": ["VP-8.3-01"],
}

#  The retired identifiers that a row has again: the same.
AGAIN = {
    "a retired identifier that is used again": ["VP-8.3-02"],
    "a retired identifier that is used again and stays in the table": ["VP-8.3-02"],
    "two retired identifiers that are used again": ["VP-8.3-01", "VP-8.3-02"],
    "a retired identifier that is used again, and a row that is removed": ["VP-8.3-02"],
}

#  Files that cannot be compared: the script fails and gives no list.
BROKEN = [
    ("a row with a field too few", tree(ONE, TWO[:-1])),
    ("a row with a field too many", tree(ONE, TWO + ",")),
    ("an identifier that two rows have", tree(ONE, ONE)),
    ("a column that is missing",
     dict(BOTH, **{"openid4vp.csv": "id,status\nVP-8.3-01,excluded\n"})),
    ("no column summary",
     dict(BOTH, **{"openid4vp.csv": BOTH["openid4vp.csv"].replace("summary", "text")})),
    ("no column confirmed",
     dict(BOTH, **{"openid4vp.csv": BOTH["openid4vp.csv"].replace("confirmed", "date")})),
    ("a file that is not UTF-8", dict(BOTH, **{"openid4vp.csv": b"\xff\n"})),
    ("a file that is empty", dict(BOTH, **{"openid4vp.csv": ""})),
    ("a text after the closing quote", tree(ONE, TWO.replace('too."', 'too."x'))),
    ("a quote left open", tree(ONE, '"' + TWO)),
    ("a coverage table with no heading for the retired",
     dict(BOTH, **{"coverage.md": "# Coverage\n"})),
    ("a matrix with no coverage table", {"openid4vp.csv": BOTH["openid4vp.csv"]}),
    ("a retired identifier with a cell too few", tree(ONE, TWO, retired="| VP-9-01 | Split. |\n")),
    ("a retired identifier with a cell too many",
     tree(ONE, TWO, retired=OLD.replace("Split.", "Split. | x"))),
    ("a table of the retired with no head",
     dict(BOTH, **{"coverage.md": BOTH["coverage.md"].replace("None.\n", OLD + OLD)})),
    ("a table of the retired with other columns",
     dict(BOTH, **{"coverage.md": BOTH["coverage.md"].replace(
         "None.\n", RETIRED.replace("Date | Reason", "Reason | Date") + OLD)})),
    ("a table of the retired with no line of hyphens",
     dict(BOTH, **{"coverage.md": BOTH["coverage.md"].replace(
         "None.\n", RETIRED.partition("\n")[0] + "\n" + OLD)})),
    ("a table of the retired with a line that is no row",
     dict(BOTH, **{"coverage.md": BOTH["coverage.md"].replace(
         "None.\n", RETIRED.partition("\n")[0] + "\nVP-9-01 | x\n")})),
    ("a table of the retired with the names only",
     dict(BOTH, **{"coverage.md": BOTH["coverage.md"].replace(
         "None.\n", RETIRED.partition("\n")[0] + "\n")})),
    ("a heading that is there twice", dict(BOTH, **{
        "coverage.md": BOTH["coverage.md"] + "\n## OpenID4VP 1.0\n"})),
    ("a section that is there twice",
     entries("5 | 0 | partial | x", "5 | 0 | excluded | x")),
    ("an entry with a cell too few", entries("5 | 0 | excluded")),
    ("an entry with a cell too many", entries("5 | 0 | excluded | x | y")),
    ("a coverage table with other columns", dict(BOTH, **{
        "coverage.md": BOTH["coverage.md"].replace("State | Note", "Note | State")})),
    ("a directory with the name of a matrix file", dict(BOTH, **{"haip.csv/a": "x\n"})),
]


def git(root, *arguments, **options):
    environment = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
    return subprocess.run(["git"] + list(arguments), cwd=root, env=environment, check=True,
                          capture_output=True, **options).stdout


def commits(root, trees):
    """A commit for each tree of files, holding these files only."""
    data = b""
    for mark, files in enumerate(trees, 1):
        data += b"commit refs/heads/%d\nmark :%d\n" % (mark, mark)
        data += b"committer Test <test@example.org> 0 +0000\ndata 0\n"
        for name, text in files.items():
            text = text if isinstance(text, bytes) else text.encode("utf-8")
            data += b"M 100644 inline %s\n" % (DIRECTORY + name).encode()
            data += b"data %d\n%s\n" % (len(text), text)
    git(root, "fast-import", "--quiet", "--export-marks=.git/marks", input=data)
    with open(os.path.join(root, ".git", "marks"), encoding="ascii") as f:
        marks = dict(line.split() for line in f)
    return [marks[":%d" % mark] for mark in range(1, len(trees) + 1)]


def run(root, *commits):
    return subprocess.run([sys.executable, "-I", SCRIPT] + list(commits), cwd=root,
                          capture_output=True, text=True)


def main():
    failed = []
    with tempfile.TemporaryDirectory() as root:
        git(root, "init", "-q")
        every = [(name, before, after, rows, [], []) for name, before, after, rows in CASES]
        every += [(name, before, after, [], rows, []) for name, before, after, rows in ENTRIES]
        every += [(name, before, after, [], [], rows) for name, before, after, rows in TEXTS]
        every.append(("a row and an entry", entries("5 | 0 | partial | x"),
                      dict(entries("5 | 0 | excluded | x"),
                           **{"openid4vp.csv": tree(ONE.replace("One.", "Uno."))["openid4vp.csv"]}),
                      [("VP-8.3-02", "row", "excluded", "removed")],
                      [(VP, "5", "partial", "x", "excluded", "x")],
                      [("VP-8.3-01", "One.", "Uno.", DATE, DATE)]))
        trees = [tree for _, before, after, _, _, _ in every for tree in (before, after)]
        made = commits(root, trees + [files for _, files in BROKEN] + [BOTH, {}, BOTH])
        #  The two last commits differ, for the run from another directory.
        good = made.pop()
        pairs = [(made.pop(0), made.pop(0)) for _ in every]
        broken = [(name, commit) for name, _ in BROKEN for commit in [made.pop(0)] * 2]
        pairs += [pair for _, commit in broken[::2] for pair in ((good, commit), (commit, good))]
        with concurrent.futures.ThreadPoolExecutor(4) as pool:
            outs = list(pool.map(lambda pair: run(root, *pair), pairs))
        for (name, _, _, expected, covered, texts), out in zip(every, outs):
            lines = out.stdout.splitlines()
            rows = ["| %s | %s | %s | %s |" % row for row in expected]
            rows = HEAD + rows if rows else []
            if covered:
                rows += COVERAGE_HEAD + ["| %s |" % " | ".join(line) for line in covered]
            applicability = bool(rows)
            if texts:
                rows += TEXT_HEAD + ["| %s |" % " | ".join(line) for line in texts]
            gone = ["matrix-changes: %s is neither in the matrix nor in the table of retired "
                    "identifiers" % identifier for identifier in GONE.get(name, [])]
            gone += ["matrix-changes: %s was retired and is in the matrix again" % identifier
                     for identifier in AGAIN.get(name, [])]
            #  An empty line sets each table apart from its heading.
            apart = all(not lines[number - 1] for number, line in enumerate(lines)
                        if line in (HEAD[0], COVERAGE_HEAD[0], TEXT_HEAD[0]))
            listed = [line for line in lines if line.startswith("|")]
            if out.returncode != bool(gone) or out.stderr.splitlines() != gone \
                    or listed != rows or not apart \
                    or ("### Entries of the coverage table" in lines) != bool(covered) \
                    or ("### Texts of confirmed rows" in lines) != bool(texts) \
                    or ("No change of applicability." in lines) == applicability:
                failed.append((name, out))
        for (name, commit), out in zip(broken, outs[len(every):]):
            if out.returncode != 1 or out.stdout or commit[:12] not in out.stderr \
                    or (name.startswith("no column ") and "has " + name not in out.stderr):
                failed.append((name, out))
        for name, arguments in (("no such commit", (good, "nothing")), ("one commit", (good,)),
                                ("a commit that is excluded", (good, "^" + good)),
                                ("a tree in place of a commit", (good, good + "^{tree}")),
                                ("an option in place of a commit", (good, "--output=x"))):
            out = run(root, *arguments)
            if out.returncode != 2 or out.stdout:
                failed.append((name, out))
        #  From another directory of the repository, the list is the same.
        os.mkdir(os.path.join(root, "more"))
        out = run(os.path.join(root, "more"), *made)
        if out.returncode != 1 or HEAD[0] not in out.stdout:
            failed.append(("a run from another directory", out))
    for name, out in failed:
        print("matrix-changes-test: %s: exit %d and:\n%s%s"
              % (name, out.returncode, out.stdout, out.stderr), file=sys.stderr)
    if failed:
        return 1
    print("matrix-changes-test: %d cases passed" % (len(every) + len(BROKEN) + 6))
    return 0


if __name__ == "__main__":
    sys.exit(main())

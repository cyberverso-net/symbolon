#!/usr/bin/env python3
"""The tests of scripts/matrix-changes.py, on a temporary repository.

Each case makes two commits of a small matrix and compares the lines of
the list with those expected, so that a change that is not listed fails
as surely as a line that should not be there. Run by the lint step of
the check command; needs only Python 3 and git.
"""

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


BOTH = tree(ONE, TWO)
EMPTY = "(empty)"
HEAD = ["| Identifier | Field | Before | After |", "| --- | --- | --- | --- |"]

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
    ("an identifier that is retired and replaced", BOTH,
     tree(ONE, TWO, retired=OLD),
     [("VP-9-01", "identifier", "not retired", "retired: Split. Replaced by VP-9-02, VP-9-03")]),
    ("a retired identifier that is used again", tree(ONE, retired=OLD.replace("9-01", "8.3-02")),
     BOTH, [("VP-8.3-02", "identifier", "retired: Split. Replaced by VP-9-02, VP-9-03",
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
     dict(BOTH, **{"coverage.md": BOTH["coverage.md"] + "\n## More\n\n" + RETIRED + OLD}), []),
    ("a file that is removed", dict(BOTH, **{"haip.csv": COLUMNS + "\n" + HAIP + "\n"}), BOTH,
     [("HAIP-5-01", "row", "applicable", "removed")]),
    ("what is not a change of applicability",
     BOTH, dict(tree(ONE.replace("One.", "Uno.").replace("2026-12-31", ""), TWO,
                     TWO.replace("-02", "-03")),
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
    ("values that look the same", BOTH, tree(ONE, TWO.replace("ADR-0002", "ADR-0002\u200b ")),
     [("VP-8.3-02", "reason", "ADR-0002", "ADR-0002\\\\u200b\\\\x20")]),
]

#  Files that cannot be compared: the script fails and gives no list.
BROKEN = [
    ("a row with a field too few", tree(ONE, TWO[:-1])),
    ("a row with a field too many", tree(ONE, TWO + ",")),
    ("an identifier that two rows have", tree(ONE, ONE)),
    ("a column that is missing",
     dict(BOTH, **{"openid4vp.csv": "id,status\nVP-8.3-01,excluded\n"})),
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
        trees = [tree for _, before, after, _ in CASES for tree in (before, after)]
        made = commits(root, trees + [files for _, files in BROKEN] + [BOTH, {}, BOTH])
        #  The two last commits differ, for the run from another directory.
        good = made.pop()
        for name, _, _, expected in CASES:
            out = run(root, made.pop(0), made.pop(0))
            lines = out.stdout.splitlines()
            rows = ["| %s | %s | %s | %s |" % row for row in expected]
            listed = [line for line in lines if line.startswith("|")]
            if out.returncode != 0 or listed != (HEAD + rows if rows else []) \
                    or ("No change of applicability." in lines) == bool(rows):
                failed.append((name, out))
        for name, _ in BROKEN:
            broken = made.pop(0)
            for pair in ((good, broken), (broken, good)):
                out = run(root, *pair)
                if out.returncode != 1 or out.stdout or broken[:12] not in out.stderr:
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
        if out.returncode != 0 or HEAD[0] not in out.stdout:
            failed.append(("a run from another directory", out))
    for name, out in failed:
        print("matrix-changes-test: %s: exit %d and:\n%s%s"
              % (name, out.returncode, out.stdout, out.stderr), file=sys.stderr)
    if failed:
        return 1
    print("matrix-changes-test: %d cases passed" % (len(CASES) + len(BROKEN) + 6))
    return 0


if __name__ == "__main__":
    sys.exit(main())

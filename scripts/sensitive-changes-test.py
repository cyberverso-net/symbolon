#!/usr/bin/env python3
"""The tests of scripts/sensitive-changes.py, on a temporary repository.

The classes are those of scripts/sensitive-files.txt. Each case makes two
commits and compares the lines of the list with those expected, so that
a change that is not listed fails as surely as a line that should not be
there. Run by the lint step of the check command; needs only Python 3
and git.
"""

import concurrent.futures
import os
import subprocess
import sys
import tempfile

SCRIPTS = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(SCRIPTS, "sensitive-changes.py")
CLASSES = "scripts/sensitive-files.txt"
with open(os.path.join(SCRIPTS, "sensitive-files.txt"), encoding="utf-8") as f:
    REAL = f.read()

HEAD = ["| Class | Change | File |", "| --- | --- | --- |"]
NONE = "No sensitive file is changed."
REPOSITORY = "Workflows and configuration of the repository"
BUILD = "Build and proof"
TESTS = "Tests and vectors"
GOVERNANCE = "Decisions and governance"

#  Files of each class: at least one for each pattern of the real file.
FILES = [
    (REPOSITORY, ".github/workflows/lint.yml"),
    (REPOSITORY, ".github/CODEOWNERS"),
    (REPOSITORY, ".gitattributes"),
    (REPOSITORY, "src/more/.gitattributes"),
    (REPOSITORY, ".gitignore"),
    (REPOSITORY, "src/.gitignore"),
    (REPOSITORY, ".gitmodules"),
    ("Checks", "scripts/check.sh"),
    ("Checks", "scripts/more/deep.txt"),
    (BUILD, "alire.toml"),
    (BUILD, "more/alire.toml"),
    (BUILD, "alire.lock"),
    (BUILD, "more/alire.lock"),
    (BUILD, "symbolon.gpr"),
    (BUILD, "more/deep/other.gpr"),
    (BUILD, "gnat.adc"),
    (BUILD, "target.cgpr"),
    (BUILD, "config/symbolon_config.ads"),
    (BUILD, "alire/settings.toml"),
    (TESTS, "tests/src/symbolon_tests.adb"),
    (BUILD + "; " + TESTS, "tests/symbolon_tests.gpr"),
    (GOVERNANCE, "docs/design/adr/0001-record.md"),
    (GOVERNANCE, "docs/design/trust-model.md"),
    (GOVERNANCE, "docs/design/trusted-base.md"),
    (GOVERNANCE, "docs/design/architecture.md"),
    (GOVERNANCE, "docs/design/more/model.md"),
    (GOVERNANCE, "docs/specification/README.md"),
    (GOVERNANCE, "docs/specification/requirements/sections/openid4vp.txt"),
    (GOVERNANCE, "docs/project/scope.md"),
    (GOVERNANCE, "docs/development/process.md"),
    (GOVERNANCE, "docs/development/quality-gates.md"),
    (GOVERNANCE, "GOVERNANCE.md"),
    (GOVERNANCE, "SECURITY.md"),
    (GOVERNANCE, "CONTRIBUTING.md"),
    (GOVERNANCE, "LICENSE-APACHE"),
]

#  Files of no class, some with a name close to one that is.
OTHERS = ["src/symbolon.ads", "README.md", "docs/SECURITY.md",
          "docs/design.md", "docs/specification/requirements/openid4vp.csv",
          "docs/specification/requirements/coverage.md", "docs/specification/open-points.md",
          "docs/development/style-guide.md", "docs/scripts/x.md", "scripts.md", "src/gpr",
          "src/alire.toml.md", "github/x.yml", "changelog.d/1.md", "src/tests/x.ads",
          "src/x.gitattributes", "src/.gitmodules"]

#  Git reads this file from the working tree, not from a commit.
MODULES = '[submodule "s"]\n\tpath = tests/s\n\turl = https://example.org\n\tignore = all\n'

TEXT = "".join("line %d\n" % number for number in range(20))


def cases():
    """Each case: its name, the files before, the files after, and the
    lines of the list as class, change, file."""
    #  Every file in one range for each kind of change, with a text of its
    #  own, so that a renamed file is not taken for another.
    texts = {path: path + "\n" + TEXT for _, path in FILES}
    moved = {path: "src/%02d.ads" % number for number, path in enumerate(texts)}
    apart = {moved[path]: text for path, text in texts.items()}
    changed = {path: text + "x\n" for path, text in texts.items()}
    rows = [(kind, path, path.replace("_", "\\_")) for kind, path in FILES]
    ordered = sorted(rows, key=lambda row: row[1])
    for change, before, after in (("added", {}, texts), ("changed", texts, changed),
                                  ("removed", texts, {})):
        yield ("each file " + change, before, after,
               [(kind, change, shown) for kind, _, shown in ordered])
    yield ("each file renamed out of its class", texts, apart,
           [(kind, "renamed", "%s to %s" % (shown, moved[path])) for kind, path, shown in rows])
    yield ("each file renamed into its class", apart, texts,
           [(kind, "renamed", "%s to %s" % (moved[path], shown)) for kind, path, shown in ordered])
    yield ("files of no class", {path: TEXT for path in OTHERS},
           {path: TEXT + "x\n" for path in OTHERS}, [])
    yield "no change", {"scripts/a": TEXT}, {"scripts/a": TEXT}, []
    yield ("a rename inside a class, with a change", {"scripts/a": TEXT},
           {"scripts/b": TEXT + "x\n"},
           [("Checks", "renamed and changed", "scripts/a to scripts/b")])
    lines = TEXT.splitlines(True)
    yield ("a rename with the lines in another order", {"scripts/a": TEXT},
           {"scripts/b": "".join(reversed(lines))},
           [("Checks", "renamed and changed", "scripts/a to scripts/b")])
    yield ("a rename with another mode", {"scripts/a": TEXT}, {"scripts/b": ("100755", TEXT)},
           [("Checks", "renamed and changed", "scripts/a to scripts/b")])
    yield ("a rename from one class to another", {"scripts/a": TEXT}, {"tests/a": TEXT},
           [("Checks; " + TESTS, "renamed", "scripts/a to tests/a")])
    yield ("another mode", {"scripts/a": TEXT}, {"scripts/a": ("100755", TEXT)},
           [("Checks", "changed", "scripts/a")])
    yield ("a link in place of a file", {"scripts/a": TEXT}, {"scripts/a": ("120000", "b")},
           [("Checks", "changed", "scripts/a")])
    for change, before, after in (("added", {}, {"config": ("120000", "src")}),
                                  ("changed", {"config": ("160000", "1" * 40)},
                                   {"config": ("160000", "2" * 40)})):
        yield ("a link or a submodule in place of a directory, " + change, before, after,
               [(BUILD, change, "config")])
    #  MODULES asks not to show this submodule.
    yield ("a submodule that is ignored", {"tests/s": ("160000", "1" * 40)},
           {"tests/s": ("160000", "2" * 40)}, [(TESTS, "changed", "tests/s")])
    yield ("a path that would break the table or hide a text", {}, {"scripts/a|b <!-- & `c`": TEXT},
           [("Checks", "added", "scripts/a\\|b &lt;!-- &amp; \\`c\\`")])
    yield ("a path with a line of a table in it", {}, {"scripts/a\n| b": TEXT},
           [("Checks", "added", "scripts/a\\\\n\\| b")])
    yield ("a path with spaces that would not show", {}, {"scripts/a  b ": TEXT},
           [("Checks", "added", "scripts/a\\\\x20 b\\\\x20")])
    yield ("a path with the text that stands for a line end or a space", {},
           {"scripts/a\\n| b\\x20": TEXT},
           [("Checks", "added", "scripts/a" + "\\" * 4 + "n\\| b" + "\\" * 4 + "x20")])
    yield ("a path that is not UTF-8", {}, {b"scripts/\xff": TEXT},
           [("Checks", "added", "scripts/\\\\udcff")])
    yield ("several files", {"tests/b": TEXT, "src/a": "a\n"},
           {"tests/b": "b\n", "src/a": "b\n", "scripts/c": "c\n"},
           [("Checks", "added", "scripts/c"), (TESTS, "changed", "tests/b")])
    #  A change to the classes is listed, and hides nothing.
    less = "".join(line for line in REAL.splitlines(True) if not line.startswith("Checks: "))
    yield ("a class that is removed", {"scripts/a": TEXT}, {CLASSES: less},
           [("Checks", "removed", "scripts/a"), ("Checks", "changed", CLASSES)])
    yield ("a class that is added", {"src/a": TEXT},
           {"src/a": "x\n", CLASSES: REAL + "More: src/*\n"},
           [("Checks", "changed", CLASSES), ("More", "changed", "src/a")])
    yield ("the first classes", {CLASSES: None}, {"tests/a": TEXT},
           [("Checks", "added", CLASSES), (TESTS, "added", "tests/a")])
    yield ("classes that are removed", {}, {CLASSES: None}, [("Checks", "removed", CLASSES)])


#  Classes that cannot be read: the script fails and gives no list.
BROKEN = [
    ("a line with no class", REAL + "scripts/*\n"),
    ("a line with no pattern", REAL + "Checks: \n"),
    ("a line with a space before it", REAL + " Checks: x\n"),
    ("a line with a space after it", REAL + "Checks: x \n"),
    ("no class", "#  None.\n"),
    ("a file that is not UTF-8", REAL.encode("utf-8") + b"\xff\n"),
]


def git(root, *arguments, **options):
    environment = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
    return subprocess.run(["git"] + list(arguments), cwd=root, env=environment, check=True,
                          capture_output=True, **options).stdout


def commits(root, trees):
    """A commit for each tree of files, with the real classes unless the
    tree has others, or None in their place."""
    data = b""
    for mark, files in enumerate(trees, 1):
        data += b"commit refs/heads/c%d\nmark :%d\n" % (mark, mark)
        data += b"committer Test <test@example.org> 0 +0000\ndata 0\n"
        for name, text in {CLASSES: REAL, **files}.items():
            if text is None:
                continue
            mode, text = text if isinstance(text, tuple) else ("100644", text)
            name = os.fsencode(name).replace(b"\\", b"\\\\").replace(b"\n", b"\\n")
            if mode == "160000":
                data += b'M 160000 %s "%s"\n' % (text.encode(), name)
                continue
            text = text if isinstance(text, bytes) else text.encode("utf-8")
            data += b'M %s inline "%s"\ndata %d\n%s\n' % (mode.encode(), name, len(text), text)
    git(root, "fast-import", "--quiet", "--export-marks=.git/marks", input=data)
    with open(os.path.join(root, ".git", "marks"), encoding="ascii") as f:
        marks = dict(line.split() for line in f)
    return [marks[":%d" % mark] for mark in range(1, len(trees) + 1)]


def run(root, *commits):
    return subprocess.run([sys.executable, "-I", SCRIPT] + list(commits), cwd=root,
                          capture_output=True, text=True)


def main():
    failed = []
    every = list(cases())
    with tempfile.TemporaryDirectory() as root:
        git(root, "init", "-q")
        with open(os.path.join(root, ".gitmodules"), "w", encoding="utf-8") as f:
            f.write(MODULES)
        made = commits(root, [files for _, before, after, _ in every for files in (before, after)]
                       + [{CLASSES: text} for _, text in BROKEN]
                       + [{CLASSES: None}, {CLASSES: None, "src/a": TEXT}, {}, {"tests/a": TEXT}])
        none, still_none, good, other = made[-4:]
        pairs = [(made.pop(0), made.pop(0)) for _ in every]
        with concurrent.futures.ThreadPoolExecutor(4) as pool:
            outs = list(pool.map(lambda pair: run(root, *pair), pairs))
        for (name, _, _, expected), out in zip(every, outs):
            lines = out.stdout.splitlines()
            rows = ["| %s | %s | %s |" % row for row in expected]
            listed = [line for line in lines if line.startswith("|")]
            if out.returncode != 0 or listed != (HEAD + rows if rows else []) \
                    or (NONE in lines) == bool(rows):
                failed.append((name, out))
        for name, _ in BROKEN:
            broken = made.pop(0)
            for pair in ((good, broken), (broken, good)):
                out = run(root, *pair)
                if out.returncode != 1 or out.stdout or broken[:12] not in out.stderr:
                    failed.append((name, out))
        out = run(root, none, still_none)
        if out.returncode != 1 or out.stdout or CLASSES not in out.stderr:
            failed.append(("two commits with no classes", out))
        for name, arguments in (("no such commit", (good, "nothing")), ("one commit", (good,)),
                                ("a commit that is excluded", (good, "^" + good)),
                                ("a tree in place of a commit", (good, good + "^{tree}")),
                                ("an option in place of a commit", (good, "--output=x"))):
            out = run(root, *arguments)
            if out.returncode != 2 or out.stdout:
                failed.append((name, out))
        #  From another directory of the repository, the list is the same.
        os.mkdir(os.path.join(root, "more"))
        out = run(os.path.join(root, "more"), good, other)
        if out.returncode != 0 or "| %s | added | tests/a |" % TESTS not in out.stdout.splitlines():
            failed.append(("a run from another directory", out))
    for name, out in failed:
        print("sensitive-changes-test: %s: exit %d and:\n%s%s"
              % (name, out.returncode, out.stdout, out.stderr), file=sys.stderr)
    if failed:
        return 1
    print("sensitive-changes-test: %d cases passed" % (len(every) + len(BROKEN) + 7))
    return 0


if __name__ == "__main__":
    sys.exit(main())

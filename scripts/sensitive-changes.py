#!/usr/bin/env python3
"""List the sensitive files that a change touches.

Compares two commits and prints, as a table in Markdown, each file of a
class of scripts/sensitive-files.txt that is added, changed, removed or
renamed, with its classes. A renamed file is in the list when either of
its paths is in a class. The classes are those of both commits together,
so that a file that changes is listed even when the same change takes it
out of its class. The list does not say what changed inside a file.

Exit status: 0 with the list, also when it is empty; 1 when the classes
cannot be read, and there is no list; 2 for a wrong use.

Run from the repository:  python3 -I scripts/sensitive-changes.py BEFORE AFTER
"""

import argparse
import re
import subprocess
import sys

CLASSES = "scripts/sensitive-files.txt"
KINDS = {"A": "added", "D": "removed", "M": "changed", "T": "changed"}


class Unreadable(Exception):
    """Classes that cannot be read."""


def git(*arguments):
    return subprocess.run(("git",) + arguments, capture_output=True, check=True).stdout


def read_classes(commit):
    """The pairs of class and pattern of a commit, or none when it does
    not have the file."""
    if not git("ls-tree", "--full-tree", commit, CLASSES):
        return []
    try:
        text = git("cat-file", "blob", "%s:%s" % (commit, CLASSES)).decode("utf-8")
    except (subprocess.CalledProcessError, UnicodeDecodeError):
        raise Unreadable(CLASSES + " is not a file in UTF-8") from None
    classes = []
    for number, line in enumerate(text.split("\n"), 1):
        if not line or line.startswith("#"):
            continue
        found = re.fullmatch(r"(\S[^:]*): (\S|\S.*\S)", line)
        if not found:
            raise Unreadable("%s:%d is not a class and a pattern" % (CLASSES, number))
        classes.append(found.groups())
    if not classes:
        raise Unreadable(CLASSES + " has no class")
    return classes


def matches(pattern, path):
    expression = ".*".join(map(re.escape, pattern.split("*")))
    #  A link or a submodule in place of a directory has no slash.
    return any(re.fullmatch(expression, text, re.DOTALL) for text in (path, path + "/"))


def read_changes(before, after):
    """Each file that differs: the kind of change and its paths, which
    are two for a renamed file."""
    #  A submodule can ask to be ignored, and the option overrides that.
    output = git("diff-tree", "-r", "-z", "--raw", "-M", "--ignore-submodules=none", before, after)
    fields = iter(output.decode("utf-8", "surrogateescape").split("\0")[:-1])
    for entry in fields:
        old_mode, new_mode, old, new, status = entry[1:].split(" ")
        path = next(fields)
        if status[0] != "R":
            yield KINDS[status[0]], [path]
            continue
        #  The score of git is no proof that the contents are the same.
        same = (old_mode, old) == (new_mode, new)
        yield "renamed" if same else "renamed and changed", [path, next(fields)]


def cell(value):
    """A value as the text of a cell, with nothing in it that ends the
    cell, that Markdown reads as markup, or that is not printable. Two
    values never give the same text."""
    text = re.sub(r"^ | (?= )| $", r"\\x20", value.replace("\\", "\\\\"))
    text = "".join(c if c.isprintable() else c.encode("unicode_escape").decode() for c in text)
    text = re.sub(r"([\\`*_~$|\[\]])", r"\\\1", text)
    return text.replace("&", "&amp;").replace("<", "&lt;")


def commit_of(name):
    try:
        found = git("rev-parse", "--verify", "--quiet", name + "^{commit}").decode().strip()
    except subprocess.CalledProcessError:
        found = ""
    if not re.fullmatch("[0-9a-f]+", found):
        raise argparse.ArgumentTypeError("%s is not a commit" % name)
    return found


def main():
    parser = argparse.ArgumentParser(
        description="List the sensitive files that differ between two commits.")
    parser.add_argument("before", type=commit_of)
    parser.add_argument("after", type=commit_of)
    arguments = parser.parse_args()
    classes = []
    for commit in (arguments.before, arguments.after):
        try:
            classes += read_classes(commit)
        except Unreadable as error:
            print("sensitive-changes: commit %s: %s" % (commit[:12], error), file=sys.stderr)
            return 1
    if not classes:
        print("sensitive-changes: neither commit has " + CLASSES, file=sys.stderr)
        return 1
    lines = []
    for kind, paths in read_changes(arguments.before, arguments.after):
        #  The keys of a dictionary keep their order and are there once.
        names = dict.fromkeys(name for name, pattern in classes
                              if any(matches(pattern, path) for path in paths))
        if names:
            lines.append(("; ".join(names), kind, " to ".join(map(cell, paths))))
    print("## Sensitive files that change\n")
    if not lines:
        print("No sensitive file is changed.")
        return 0
    print("| Class | Change | File |\n| --- | --- | --- |")
    for names, kind, paths in lines:
        print("| %s | %s | %s |" % (cell(names), kind, paths))
    return 0


if __name__ == "__main__":
    sys.exit(main())

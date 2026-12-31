#!/usr/bin/env python3
"""List what a change does to the applicability of the requirements.

Compares the requirements matrix of two commits and prints, as a table
in Markdown, each row whose status, reason, level, role or flow is
different, each row that is removed and each identifier that is
retired, is no longer retired, or is retired for another reason or with
another replacement. A row that is added is not in the list, and neither
is a change to any other field. The list has no judgement: whether a
change is right is for the reader.

Exit status: 0 with the list, also when it is empty; 1 when the files
of a commit cannot be read, and there is no list; 2 for a wrong use.

Run from the repository:  python3 -I scripts/matrix-changes.py BEFORE AFTER
"""

import argparse
import csv
import io
import re
import subprocess
import sys

DIRECTORY = "docs/specification/requirements/"
COVERAGE = DIRECTORY + "coverage.md"
RETIRED_HEADING = "Retired identifiers"
RETIRED = ["Identifier", "Date", "Reason", "Replaced by"]
FIELDS = ["status", "reason", "level", "role", "flow"]


class Unreadable(Exception):
    """A file that cannot be compared."""


def git(*arguments):
    return subprocess.run(("git",) + arguments, capture_output=True, check=True).stdout


def read(commit, path):
    try:
        return git("cat-file", "blob", "%s:%s" % (commit, path)).decode("utf-8")
    except UnicodeDecodeError:
        raise Unreadable(path + " is not UTF-8") from None
    except subprocess.CalledProcessError:
        raise Unreadable(path + " is not a file") from None


def read_rows(path, text, rows):
    """Adds to rows the fields of each row of a matrix file, by identifier."""
    lines = csv.reader(io.StringIO(text, newline=""), strict=True)
    try:
        columns = next(lines, [])
        missing = [name for name in ["id"] + FIELDS if name not in columns]
        if missing:
            raise Unreadable("%s has no column %s" % (path, missing[0]))
        for fields in lines:
            if len(fields) != len(columns):
                raise Unreadable("%s:%d has %d fields, not %d"
                                 % (path, lines.line_num, len(fields), len(columns)))
            row = dict(zip(columns, fields))
            if row["id"] in rows:
                raise Unreadable("%s:%d: %s is there twice" % (path, lines.line_num, row["id"]))
            rows[row["id"]] = row
    except csv.Error as error:
        raise Unreadable("%s:%d: %s" % (path, lines.line_num, error)) from None


def read_retired(text):
    """The reason and the replacement of each retired identifier."""
    heading = None
    headings = set()
    table = []
    for line in text.split("\n"):
        if line.startswith("## "):
            heading = line[3:].strip()
            headings.add(heading)
        elif heading == RETIRED_HEADING and "|" in line:
            table.append([cell.strip() for cell in re.split(r"(?<!\\)\|", line)[1:-1]])
    if RETIRED_HEADING not in headings:
        raise Unreadable("%s has no heading %s" % (COVERAGE, RETIRED_HEADING))
    if table and (table[0] != RETIRED or len(table) < 2 or len(table[1]) != len(RETIRED)
                  or not all(re.fullmatch(":?-+:?", cell) for cell in table[1])):
        raise Unreadable("%s: the table of retired identifiers has no head" % COVERAGE)
    retired = {}
    for cells in table[2:]:
        if len(cells) != len(RETIRED):
            raise Unreadable("%s: a retired identifier with %d cells, not %d: %s"
                             % (COVERAGE, len(cells), len(RETIRED), " | ".join(cells)))
        identifier, _, reason, replaced = cells
        retired[identifier] = (reason.replace("\\|", "|"), replaced)
    return retired


def read_matrix(commit):
    """The rows and the retired identifiers of a commit. A commit from
    before the matrix has neither."""
    names = git("ls-tree", "-z", "--full-tree", "--name-only", commit, DIRECTORY).decode("utf-8")
    paths = [path for path in names.split("\0") if path.endswith(".csv")]
    rows = {}
    for path in paths:
        read_rows(path, read(commit, path), rows)
    if COVERAGE in names.split("\0"):
        return rows, read_retired(read(commit, COVERAGE))
    if paths:
        raise Unreadable("no file " + COVERAGE)
    return rows, {}


def state(entry):
    """An entry of the table of retired identifiers, or its absence."""
    if entry is None:
        return "not retired"
    reason, replaced = entry
    return "retired: " + reason + (" Replaced by " + replaced if replaced else "")


def changes(before, after):
    """The lines of the list: identifier, field, value before, value after."""
    (old, retired_before), (new, retired_after) = before, after
    for identifier, row in old.items():
        if identifier not in new:
            yield identifier, "row", row["status"], "removed"
            continue
        for field in FIELDS:
            if row[field] != new[identifier][field]:
                yield identifier, field, row[field], new[identifier][field]
    for identifier in list(retired_before) + [i for i in retired_after if i not in retired_before]:
        first, second = retired_before.get(identifier), retired_after.get(identifier)
        if first is None or second is None:
            yield identifier, "identifier", state(first), state(second)
            continue
        for field, value, other in zip(("reason retired", "replaced by"), first, second):
            if value != other:
                yield identifier, field, value, other


def cell(value):
    """A value as the text of a cell, with nothing in it that ends the
    cell, that Markdown reads as markup, or that is not printable."""
    text = re.sub(r"^ | (?= )| $", r"\\x20", value)
    text = "".join(c if c.isprintable() else c.encode("unicode_escape").decode() for c in text)
    text = re.sub(r"([\\`*_~$|\[\]])", r"\\\1", text)
    return text.replace("&", "&amp;").replace("<", "&lt;") or "(empty)"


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
        description="List the changes of applicability between two commits.")
    parser.add_argument("before", type=commit_of)
    parser.add_argument("after", type=commit_of)
    arguments = parser.parse_args()
    csv.field_size_limit(10 ** 9)
    matrices = []
    for commit in (arguments.before, arguments.after):
        try:
            matrices.append(read_matrix(commit))
        except Unreadable as error:
            print("matrix-changes: commit %s: %s" % (commit[:12], error), file=sys.stderr)
            return 1
    lines = list(changes(*matrices))
    print("## Changes of applicability in the requirements matrix\n")
    if not lines:
        print("No change of applicability.")
        return 0
    print("| Identifier | Field | Before | After |\n| --- | --- | --- | --- |")
    for line in lines:
        print("| %s |" % " | ".join(cell(value) for value in line))
    return 0


if __name__ == "__main__":
    sys.exit(main())

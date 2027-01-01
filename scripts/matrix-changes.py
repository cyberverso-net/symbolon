#!/usr/bin/env python3
"""List what a change does to the applicability of the requirements.

Compares the requirements matrix of two commits and prints, as a table
in Markdown, each row whose status, reason, level, role or flow is
different, each row that is removed and each identifier that is
retired, is no longer retired, or is retired for another reason or with
another replacement. A row that is added is not in the list, and neither
is a change to any other field. A second table has each entry of the
coverage table that is excluded or not-concerned in one of the commits,
and whose state or note is different or that only one of them has. The
list has no judgement: whether a change is right is for the reader.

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
ENTRY = ["Section", "Rows", "State", "Note"]
#  The states of an entry that take a whole subsection out of the matrix.
COVERING = ["excluded", "not-concerned"]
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


def read_tables(text):
    """The rows of the table under each heading of the coverage table,
    each as a list of cells."""
    tables = {}
    table = []
    for line in text.split("\n"):
        if line.startswith("## "):
            heading = line[3:].strip()
            if heading in tables:
                raise Unreadable("%s has the heading %s twice" % (COVERAGE, heading))
            table = tables[heading] = []
        elif "|" in line:
            table.append([cell.strip().replace("\\|", "|")
                          for cell in re.split(r"(?<!\\)\|", line)[1:-1]])
    for heading, table in tables.items():
        columns = RETIRED if heading == RETIRED_HEADING else ENTRY
        if table and (table[0] != columns or len(table) < 2 or len(table[1]) != len(columns)
                      or not all(re.fullmatch(":?-+:?", cell) for cell in table[1])):
            raise Unreadable("%s: the table under %s has no head" % (COVERAGE, heading))
        del table[:2]
        for cells in table:
            if len(cells) != len(columns):
                raise Unreadable("%s: a row under %s with %d cells, not %d: %s"
                                 % (COVERAGE, heading, len(cells), len(columns), " | ".join(cells)))
    return tables


def read_coverage(text):
    """The reason and the replacement of each retired identifier, and the
    state and the note of each entry, by source and section."""
    tables = read_tables(text)
    if RETIRED_HEADING not in tables:
        raise Unreadable("%s has no heading %s" % (COVERAGE, RETIRED_HEADING))
    retired = {identifier: (reason, replaced)
               for identifier, _, reason, replaced in tables.pop(RETIRED_HEADING)}
    entries = {}
    for source, table in tables.items():
        for section, _, state, note in table:
            if (source, section) in entries:
                raise Unreadable("%s: %s, %s is there twice" % (COVERAGE, source, section))
            entries[source, section] = (state, note)
    return retired, entries


def read_matrix(commit):
    """The rows, the retired identifiers and the entries of the coverage
    table of a commit. A commit from before the matrix has none."""
    names = git("ls-tree", "-z", "--full-tree", "--name-only", commit, DIRECTORY).decode("utf-8")
    paths = [path for path in names.split("\0") if path.endswith(".csv")]
    rows = {}
    for path in paths:
        read_rows(path, read(commit, path), rows)
    if COVERAGE in names.split("\0"):
        return (rows,) + read_coverage(read(commit, COVERAGE))
    if paths:
        raise Unreadable("no file " + COVERAGE)
    return rows, {}, {}


def state(entry):
    """An entry of the table of retired identifiers, or its absence."""
    if entry is None:
        return "not retired"
    reason, replaced = entry
    return "retired: " + reason + (" Replaced by " + replaced if replaced else "")


def changes(before, after):
    """The lines of the list: identifier, field, value before, value after."""
    (old, retired_before, _), (new, retired_after, _) = before, after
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


def entry_changes(before, after):
    """The lines of the list for the coverage table: source, section, and
    the state and the note before and after."""
    old, new = before[2], after[2]
    for key in list(old) + [key for key in new if key not in old]:
        first, second = (entries.get(key, ("no entry", "")) for entries in (old, new))
        if first != second and (first[0] in COVERING or second[0] in COVERING):
            yield key + first + second


def cell(value):
    """A value as the text of a cell, with nothing in it that ends the
    cell, that Markdown reads as markup, or that is not printable. Two
    values that are not empty never give the same text."""
    text = re.sub(r"^ | (?= )| $", r"\\x20", value.replace("\\", "\\\\"))
    text = "".join(c if c.isprintable() else c.encode("unicode_escape").decode() for c in text)
    text = re.sub(r"([\\`*_~$|\[\]])", r"\\\1", text)
    return text.replace("&", "&amp;").replace("<", "&lt;") or "(empty)"


def print_table(columns, lines):
    print("\n| %s |\n|%s" % (" | ".join(columns), " --- |" * len(columns)))
    for line in lines:
        print("| %s |" % " | ".join(cell(value) for value in line))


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
    entries = list(entry_changes(*matrices))
    print("## Changes of applicability in the requirements matrix")
    if not lines and not entries:
        print("\nNo change of applicability.")
    if lines:
        print_table(["Identifier", "Field", "Before", "After"], lines)
    if entries:
        print("\n### Entries of the coverage table")
        print_table(["Source", "Section", "State before", "Note before",
                     "State after", "Note after"], entries)
    return 0


if __name__ == "__main__":
    sys.exit(main())

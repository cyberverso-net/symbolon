#!/usr/bin/env python3
"""Check the requirements matrix (the step matrix of scripts/check.sh).

Reads every CSV file, coverage.md and the indexes of sections/ in the
directory given on the command line, or in
docs/specification/requirements, and checks them against the format that
docs/specification/README.md sets. It cannot
tell whether a row says what its source says: a reader checks that, and
the field confirmed records it.

Each failure is printed as file:line: rule: reason. The number of rows
not yet confirmed is printed for each file, and is not a failure. The
exit status is 1 when there is a failure, 0 otherwise.

With --gate, for the gate of a phase, an analysis that is not finished,
a row not yet confirmed and a source with no matrix file are failures
too.

Run from the repository root:  python3 -I scripts/check-matrix.py [--gate]
"""

import argparse
import csv
import datetime
import os
import re
import sys

DIRECTORY = "docs/specification/requirements"

#  The directory of the indexes, in that of the matrix.
INDEXES = "sections"

COLUMNS = ["id", "source", "clause", "level", "role", "flow", "summary", "status", "reason",
           "confirmed", "implemented_by", "verified_by", "class"]

#  For each file: the source, the prefix of its identifiers, its flows.
SOURCES = {
    "openid4vp.csv": ("OpenID4VP 1.0", "VP", ["redirect", "dc-api-openid4vp"]),
    "haip.csv": ("HAIP 1.0", "HAIP", ["redirect", "dc-api-openid4vp"]),
    "iso-18013-5.csv": ("ISO/IEC 18013-5:2021", "ISO5",
                        ["redirect", "dc-api-openid4vp", "dc-api-iso"]),
    "iso-18013-7.csv": ("ISO/IEC TS 18013-7:2025", "ISO7", ["dc-api-iso"]),
}

LEVELS = ["", "must", "must-not", "should", "should-not", "may"]
ROLES = ["", "holder", "verifier", "both"]
STATUSES = ["applicable", "excluded", "not-concerned"]
CLASSES = ["proved", "tested", "trusted", "out-of-scope"]
#  A state of COVERING stands for a whole subsection, which has no rows.
COVERING = ["excluded", "not-concerned"]
STATES = ["complete", "partial"] + COVERING
#  The note of a section whose analysis has not started.
NOT_STARTED = "Not analysed yet"

COVERAGE = ["Section", "Rows", "State", "Note"]
RETIRED = ["Identifier", "Date", "Reason", "Replaced by"]
RETIRED_HEADING = "Retired identifiers"

LINE = re.compile(r'(?:"(?:[^"]|"")*"|[^",]*)(?:,(?:"(?:[^"]|"")*"|[^",]*))*')
CLAUSE = r"(?:[1-9][0-9]{0,2}|[A-Z])(?:\.[1-9][0-9]{0,2})*"
PREFIXES = "|".join(prefix for _, prefix, _ in SOURCES.values())
IDENTIFIER = re.compile(r"(%s)-(%s)-(?!00)([0-9]{2})" % (PREFIXES, CLAUSE))
SEPARATOR = re.compile(r"\|(?: *:?-+:? *\|)+")
#  What looks like an identifier in a text, and the rows that a summary
#  names at its end.
NAMED = re.compile(r"\b(?:%s)-[0-9A-Z](?:[\w.-]*\w)?" % PREFIXES)
ROWS_NAMED = re.compile(r"\(([^()]+)\)\.?$")


class Report:
    """The failures found, printed in the order of the files and lines."""

    def __init__(self):
        self.failures = []

    def add(self, path, line, rule, reason):
        self.failures.append((path, line, rule, reason))


def index_path(matrix_path):
    """The index of the source of a matrix file."""
    directory, name = os.path.split(matrix_path)
    return os.path.join(directory, INDEXES, name.removesuffix(".csv") + ".txt")


def is_date(text):
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", text):
        return False
    try:
        datetime.date.fromisoformat(text)
    except ValueError:
        return False
    return True


def clause_key(clause):
    """The order of the clauses in a source: numbers, then the letters
    of the annexes, each part by its value."""
    return [(0, int(part), "") if part.isdigit() else (1, 0, part) for part in clause.split(".")]


def within(clause, parent):
    return clause.startswith(parent + ".")


def read_lines(path, report):
    """The lines of a file, or None when it cannot be read as lines."""
    with open(path, "rb") as f:
        data = f.read()
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as error:
        report.add(path, data.count(b"\n", 0, error.start) + 1, "form", "not UTF-8")
        return None
    if text.startswith("\ufeff"):
        report.add(path, 1, "form", "a byte order mark before the first line")
        return None
    if "\r" in text:
        report.add(path, text.count("\n", 0, text.index("\r")) + 1, "form",
                   "a carriage return; a line ends with a line feed only")
        return None
    if not text.endswith("\n"):
        report.add(path, text.count("\n") + 1, "form", "the last line has no line feed")
    return text.removesuffix("\n").split("\n")


def read_rows(path, whole, report):
    """The rows of a matrix file, as (line, fields by column). Adds the
    path to whole when every line of the file is a row."""
    lines = read_lines(path, report)
    if lines is None:
        return None
    header = next(csv.reader([lines[0]]), []) if LINE.fullmatch(lines[0]) else []
    if header != COLUMNS:
        missing = [c for c in COLUMNS if c not in header]
        report.add(path, 1, "columns", "missing: " + ", ".join(missing) if missing
                   else "the columns are, in order: " + ",".join(COLUMNS))
        return None
    if len(lines) == 1:
        report.add(path, 1, "file", "no row; a file is created with its first row")
    rows = []
    for number, line in enumerate(lines[1:], 2):
        if not LINE.fullmatch(line):
            report.add(path, number, "form", "not a line of comma-separated fields, quoted as "
                       "the format sets; a field holds no line break")
            continue
        fields = next(csv.reader([line]), [])
        if len(fields) != len(COLUMNS):
            report.add(path, number, "columns", "%d fields, not %d" % (len(fields), len(COLUMNS)))
            continue
        rows.append((number, dict(zip(COLUMNS, fields))))
    if len(rows) == len(lines) - 1:
        whole.add(path)
    return rows


def check_flow(value, flows):
    """The reason why a flow is refused, or None."""
    if len(flows) == 1:
        allowed = flows
    else:
        if value == "all":
            return None
        if value.split(";") == flows:
            return "every flow of the source is written all"
        allowed = flows
    named = value.split(";")
    if any(flow not in allowed for flow in named):
        return "%s is not a flow of the source" % value
    if named != [flow for flow in flows if flow in named]:
        return "%s: each flow once, in the order of the format" % value
    return None


def check_row(path, number, row, report):
    """The rules on the fields of one row."""
    source, prefix, flows = SOURCES[os.path.basename(path)]

    def fail(rule, reason):
        report.add(path, number, rule, reason)

    if row["source"] != source:
        fail("source", "%s, not %s" % (row["source"] or "empty", source))
    if not re.fullmatch(CLAUSE, row["clause"]):
        fail("clause", "%s is not the number of a clause" % (row["clause"] or "empty"))
    else:
        match = IDENTIFIER.fullmatch(row["id"])
        if not match or match[1] != prefix or match[2] != row["clause"]:
            fail("identifier", "%s is not %s-%s- and two digits from 01"
                 % (row["id"] or "empty", prefix, row["clause"]))
    for column, allowed in (("level", LEVELS), ("role", ROLES), ("status", STATUSES)):
        if row[column] not in allowed:
            fail(column, "%s is not one of: %s"
                 % (row[column] or "empty", ", ".join(v for v in allowed if v)))
    if row["flow"]:
        reason = check_flow(row["flow"], flows)
        if reason:
            fail("flow", reason)
    if not row["summary"].strip():
        fail("summary", "empty")
    if row["status"] == "applicable":
        for column in ("role", "flow"):
            if not row[column]:
                fail(column, "empty in a row that is applicable")
        if row["reason"]:
            fail("reason", "given for a row that is applicable")
    elif row["status"] in STATUSES and not row["reason"].strip():
        fail("reason", "none for a row that is " + row["status"])
    if row["confirmed"] and not is_date(row["confirmed"]):
        fail("confirmed", "%s is not a date in the form 2026-12-31" % row["confirmed"])
    for column in ("implemented_by", "verified_by", "class"):
        values = row[column].split(";") if row[column] else []
        if any(value != value.strip() or not value for value in values):
            fail(column, "values are separated by a semicolon with no space")
        elif column == "class" and any(value not in CLASSES for value in values):
            fail("class", "%s: each value is one of: %s" % (row["class"], ", ".join(CLASSES)))
    units, classes = (len(row[c].split(";")) if row[c] else 0 for c in ("implemented_by", "class"))
    if classes != units:
        fail("class", "%d values for %d units" % (classes, units))


def cells(line):
    """The cells of a table row. A pipe inside a cell is escaped."""
    return [cell.strip() for cell in re.split(r"(?<!\\)\|", line)[1:-1]]


def read_tables(path, report):
    """The tables of coverage.md, whose only pipes are those of its
    tables, and the headings whose table could not be read whole. A
    table is given by its heading: the line of the heading, and the rows
    as (line, cells). Gives None for a file that cannot be read."""
    lines = read_lines(path, report)
    if lines is None:
        return None, set()
    tables = {}
    broken = set()
    heading = None
    expected = 0
    for number, line in enumerate(lines, 1):

        def fail(reason):
            report.add(path, number, "coverage", reason)
            broken.add(heading)

        if line.startswith("## "):
            heading = line[3:].strip()
            if heading in tables:
                fail("the heading %s is there twice" % heading)
            tables[heading] = (number, [])
            expected = 0
            continue
        if re.match(r" *(?:<!--|```|~~~)", line):
            fail("a comment or a block of code, which hides what follows it from the reader")
            continue
        if "|" not in line:
            continue
        columns = RETIRED if heading == RETIRED_HEADING else COVERAGE
        first = expected == 0
        if heading is None or not re.fullmatch(r"\|.*(?<!\\)\|", line) \
                or not first and number != expected:
            fail("a line outside a table; a row follows the row above it, and starts and ends "
                 "with a pipe")
            continue
        expected = number + 1
        if first:
            start = number
            if cells(line) != columns:
                fail("the columns are, in order: " + ", ".join(columns))
        elif number == start + 1:
            if not SEPARATOR.fullmatch(line) or len(cells(line)) != len(columns):
                fail("no line of hyphens, one cell for each column, below their names")
        elif len(cells(line)) != len(columns):
            fail("%d cells, not %d" % (len(cells(line)), len(columns)))
        else:
            tables[heading][1].append((number, cells(line)))
    return tables, broken


def check_retired(path, rows, used, report):
    """The table of retired identifiers. Returns the line of each."""
    retired = {}
    for number, (identifier, date, reason, _) in rows:

        def fail(reason):
            report.add(path, number, "retired identifier", reason)

        if not IDENTIFIER.fullmatch(identifier):
            fail("%s is not an identifier" % (identifier or "empty"))
        elif identifier in retired:
            fail(identifier + " is there twice")
        else:
            retired[identifier] = number
        if not is_date(date):
            fail("no date in the form 2026-12-31")
        if not reason:
            fail("no reason")
    for number, (identifier, _, _, replaced) in rows:
        for name in filter(None, replaced.split(", ")):
            if name == identifier or name not in used and name not in retired:
                report.add(path, number, "retired identifier",
                           "replaced by %s, which is no other row" % name)
    return retired


def check_identifiers(coverage, matrix, every, retired, used, report):
    """The rules on identifiers that concern more than one row: none used
    twice or after it is retired, the order, and the rows that a row
    names."""
    for path, rows in matrix.items():
        previous = None
        for number, row in rows:
            for column in ("summary", "reason"):
                names = NAMED.findall(row[column])
                at_end = ROWS_NAMED.search(row[column])
                if column == "summary" and names \
                        and (not at_end or at_end[1].split(", ") != names):
                    report.add(path, number, column, "rows are named at the end, in parentheses, "
                               "separated by a comma and a space")
                    continue
                for name in names:
                    if name not in used and every:
                        report.add(path, number, column, "names %s, which is no row" % name)
            identifier = row["id"]
            match = IDENTIFIER.fullmatch(identifier)
            if not match:
                continue
            if used[identifier] != (path, number):
                report.add(path, number, "duplicate identifier",
                           "%s is also at %s:%d" % ((identifier,) + used[identifier]))
                continue
            if identifier in retired:
                report.add(path, number, "retired identifier", "%s is retired at %s:%d"
                           % (identifier, coverage, retired[identifier]))
            key = (clause_key(match[2]), int(match[3]))
            if previous and key < previous:
                report.add(path, number, "order", identifier + " comes before the row above it")
            previous = key


def check_numbers(coverage, retired, used, report):
    """No number of a clause is passed over: each one below the highest
    is a row or is retired."""
    places = {identifier: (coverage, line) for identifier, line in retired.items()}
    places.update(used)
    for identifier, (path, number) in places.items():
        value = int(identifier[-2:])
        before = "%s%02d" % (identifier[:-2], value - 1)
        if value > 1 and before not in places:
            report.add(path, number, "identifier", before + " is neither a row nor retired")


def read_index(path, source, report):
    """The sections of a source, each with its line, or None when the
    index cannot be compared with the coverage table."""
    if not os.path.isfile(path):
        report.add(path, 1, "index", "no index of the sections of " + source)
        return None
    lines = read_lines(path, report)
    if lines is None:
        return None
    index = {}
    previous = None
    whole = True
    for number, section in enumerate(lines, 1):
        reason = None
        if not re.fullmatch(CLAUSE, section):
            reason = "%s is not the number of a clause" % (section or "empty")
        elif previous and clause_key(section) <= clause_key(previous):
            reason = "%s does not come after %s" % (section, previous)
        else:
            previous = section
            index[section] = number
        if reason:
            report.add(path, number, "index", reason)
            whole = False
    return index if whole else None


def check_index(path, source, coverage, entries, covering, report):
    """Every section of the index has an entry, or one that covers it,
    and every entry is a section of the index."""
    index = read_index(path, source, report)
    if index is None:
        return
    for section, number in index.items():
        if section not in entries and not any(within(section, parent) for parent in covering):
            report.add(path, number, "index", "%s has no entry in %s, and none covers it"
                       % (section, os.path.basename(coverage)))
    for section, (number, _) in entries.items():
        if section not in index:
            report.add(coverage, number, "index", "%s is not in %s" % (section, path))


def check_coverage(path, tables, broken, matrix, whole, gate, report):
    """One entry for each clause that has rows and for each section of the
    index, and true counts."""
    by_source = {SOURCES[os.path.basename(p)][0]: (p, rows) for p, rows in matrix.items()}
    for heading, (number, _) in tables.items():
        if heading != RETIRED_HEADING and heading not in by_source:
            report.add(path, number, "coverage", "%s is not the source of a matrix file" % heading)
    for source, (matrix_path, rows) in by_source.items():
        if source not in tables:
            report.add(path, 1, "coverage", "no table for " + source)
            continue
        entries = {}
        for number, (section, count, state, note) in tables[source][1]:

            def fail(reason):
                report.add(path, number, "coverage", reason)

            if not re.fullmatch(CLAUSE, section):
                fail("%s is not the number of a clause" % (section or "empty"))
                continue
            if section in entries:
                fail("%s is there twice" % section)
                continue
            entries[section] = (number, state)
            if gate and state == "partial":
                report.add(path, number, "gate", "the analysis of %s is not finished" % section)
            if state not in STATES:
                fail("the state %s is not one of: %s" % (state or "empty", ", ".join(STATES)))
            found = sum(1 for _, row in rows if row["clause"] == section)
            if state in COVERING and count != "0":
                fail("%s is %s, and has %s rows, not 0" % (section, state, count or "empty"))
            elif matrix_path in whole and count != str(found):
                fail("%s has %d rows, not %s" % (section, found, count or "empty"))
            elif count == "0" and not note:
                fail("%s has no rows and no reason" % section)
            if note == NOT_STARTED and (state, count) != ("partial", "0"):
                fail("%s has the note of an analysis that has not started" % section)
        covering = [s for s, (_, state) in entries.items() if state in COVERING]
        if source not in broken:
            check_index(index_path(matrix_path), source, path, entries, covering, report)
        for section, (number, _) in entries.items():
            for parent in covering:
                if within(section, parent):
                    report.add(path, number, "coverage", "%s is covered by the entry %s"
                               % (section, parent))
        for number, row in rows:
            clause = row["clause"]
            if not re.fullmatch(CLAUSE, clause):
                continue
            parent = next((s for s in covering if within(clause, s)), None)
            if parent:
                report.add(matrix_path, number, "coverage", "%s has a row, and the entry %s is %s"
                           % (clause, parent, entries[parent][1]))
            elif clause not in entries and source not in broken:
                report.add(matrix_path, number, "coverage", "%s has no entry in %s"
                           % (clause, os.path.basename(path)))


def main():
    parser = argparse.ArgumentParser(description="Check the requirements matrix.")
    parser.add_argument("--gate", action="store_true",
                        help="fail on an entry that is partial, on a row not confirmed and on "
                             "a source with no matrix file")
    parser.add_argument("directory", nargs="?", default=DIRECTORY)
    arguments = parser.parse_args()
    directory = arguments.directory
    csv.field_size_limit(10 ** 9)
    report = Report()
    #  A name that starts with a dot is a file of the system, not ours.
    names = sorted(n for n in (os.listdir(directory) if os.path.isdir(directory) else [])
                   if not n.startswith(".") and n != "coverage.md"
                   and not (n == INDEXES and os.path.isdir(os.path.join(directory, n))))
    if not names:
        report.add(directory, 1, "file", "no matrix file")
    if arguments.gate:
        for name, (source, _, _) in SOURCES.items():
            if name not in names:
                report.add(os.path.normpath(os.path.join(directory, name)), 1, "gate",
                           "no matrix file for " + source)
    matrix = {}
    whole = set()
    for name in names:
        path = os.path.normpath(os.path.join(directory, name))
        if name not in SOURCES or not os.path.isfile(path):
            report.add(path, 1, "file", "not the file of a source that the format names")
            continue
        rows = read_rows(path, whole, report)
        if rows is None:
            continue
        for number, row in rows:
            check_row(path, number, row, report)
            if arguments.gate and not row["confirmed"]:
                report.add(path, number, "gate", "%s is not confirmed" % row["id"])
        matrix[path] = rows

    indexes = os.path.normpath(os.path.join(directory, INDEXES))
    expected = [name.removesuffix(".csv") + ".txt" for name in names]
    for name in sorted(os.listdir(indexes) if os.path.isdir(indexes) else []):
        if not name.startswith(".") and name not in expected:
            report.add(os.path.join(indexes, name), 1, "index",
                       "not the index of a source that has a matrix file")

    #  The first row that has each identifier in the right form.
    used = {}
    for path, rows in matrix.items():
        for number, row in rows:
            if IDENTIFIER.fullmatch(row["id"]):
                used.setdefault(row["id"], (path, number))

    coverage = os.path.normpath(os.path.join(directory, "coverage.md"))
    tables, broken = None, set()
    if os.path.isfile(coverage):
        tables, broken = read_tables(coverage, report)
    else:
        report.add(coverage, 1, "coverage", "no such file")
    retired = {}
    if tables is not None and RETIRED_HEADING in tables:
        retired = check_retired(coverage, tables[RETIRED_HEADING][1], used, report)
    elif tables is not None:
        report.add(coverage, 1, "coverage", "no heading " + RETIRED_HEADING)
    #  A file that cannot be read whole has its own failure. The rules
    #  that need every row wait until it is mended.
    every = len(whole) == len(names)
    check_identifiers(coverage, matrix, every, retired, used, report)
    if tables is not None and len(matrix) == len(names):
        if every and not broken:
            check_numbers(coverage, retired, used, report)
        check_coverage(coverage, tables, broken, matrix, whole, arguments.gate, report)

    for path, line, rule, reason in sorted(report.failures):
        print("%s:%d: %s: %s" % (path, line, rule, reason))
    for path, rows in matrix.items():
        print("matrix: %s: %d rows, %d not confirmed"
              % (path, len(rows), sum(1 for _, row in rows if not row["confirmed"])))
    return 1 if report.failures else 0


if __name__ == "__main__":
    sys.exit(main())

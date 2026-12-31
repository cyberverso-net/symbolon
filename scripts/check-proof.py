#!/usr/bin/env python3
"""Refuse a proof that leaves something out (the step prove of scripts/check.sh).

GNATprove exits with success when a check is justified, when a pragma
Assume supplies a fact, and when a unit is not analysed at all. This
script runs after it and reports each of them as file:line: reason.
docs/development/quality-gates.md lists what it refuses.

It reads the sources under src/, because some of it leaves no trace in
the results: a nested package or a private part with SPARK_Mode Off, an
assertion policy that removes a contract, a generic. It reads the
results under obj/, because only they say that a unit was analysed to
the end of the proof. What it does not understand is a failure. The exit
status is 1 when there is a failure, 0 otherwise.

Run from the repository root:  python3 -I scripts/check-proof.py
"""

import glob
import json
import os
import re
import sys

SOURCES = "src"
OBJECTS = "obj"
#  Where the build writes a project file, and a unit of constants with
#  the same name.
GENERATED = "config"
#  The crate, whose settings and environment reach the compiler, and the
#  variable that the project file of the build reads switches from.
MANIFEST = "alire.toml"
SWITCHES = "ADAFLAGS"
#  The generics of the library, each with an instance that proves it.
PROVED = "scripts/proved-generics.txt"

TOKEN = re.compile(r"\"(?:[^\"\n]|\"\")*\"|--[^\n]*|\w+|[^\w\s]")
#  After a reserved word a tick starts a character literal; after a name
#  it does not. The word all ends a name.
RESERVED = set("""abort abs abstract accept access aliased and array at begin body case constant
    declare delay delta digits do else elsif end entry exception exit for function generic goto if
    in interface is limited loop mod new not null of or others out overriding package parallel
    pragma private procedure protected raise range record rem renames requeue return reverse select
    separate some subtype synchronized tagged task terminate then type until use when while with
    xor""".split())
#  Characters that end a line for the compiler and not for this script.
LINE_ENDS = re.compile("[\v\f\x85\u2028\u2029]")

REFUSED = [
    (re.compile(r"\bpragma\s+Assume\b", re.I), "pragma Assume"),
    (re.compile(r"\bGNATprove\s*,\s*(?:False_Positive|Intentional)\b", re.I), "a justified check"),
    (re.compile(r"\bGNATprove\s*,\s*Skip_(?:Flow_And_)?Proof\b", re.I), "a proof that is skipped"),
    (re.compile(r"\bSPARK_Mode\s*(?:=>|\()[\s(]*(?:Mode\s*=>[\s(]*)?Off\b", re.I),
     "SPARK_Mode Off: outside the proof"),
    (re.compile(r"\b(?:Assertion|Check)_Policy\b[^;]*\bDisable\b", re.I),
     "an assertion policy that hides contracts from the proof"),
    (re.compile(r"\bpragma\s+Ignore_Pragma\b", re.I),
     "pragma Ignore_Pragma, which hides contracts from the proof"),
]
#  Settings that change what the compiler reads, or how much of it is
#  proved, from outside the sources.
CONFIGURATION = re.compile(r"\w*Configuration_Pragmas\b|-gnate[cDp]|--limit-|--mode(?!=all\b)",
                           re.I)
JOINED = re.compile(r"\"[^\"\n]*\"(?:\s*&\s*\"[^\"\n]*\")+")
#  A string of the crate file, or a comment.
TOML = re.compile(r"(\"{3}.*?\"{3}|'{3}.*?'{3}|\"(?:\\.|[^\"\\\n])*\"|'[^'\n]*')|#[^\n]*", re.S)
HIDDEN = ("a file of configuration pragmas, a switch of the preprocessor, or a limit on what is "
          "proved")

SUBUNIT = re.compile(r"\s*(?:(?:(?:limited\s+|private\s+)*with|use|pragma)\b[^;]*;\s*)*"
                     r"separate\s*\(\s*([\w.]+)\s*\)\s*(?:overriding\s+|not\s+)*"
                     r"(?:procedure|function|(?:package|task|protected)\s+body)\s+(\w+)", re.I)
#  A name or a reserved word, or a sign that matters to the extent of a
#  declaration.
WORD = re.compile(r"\b[^\W\d]\w*(?:\.\w+)*|[();]")
#  The words that follow "end" at the end of a statement or of a record.
STATEMENTS = {"if", "loop", "case", "select", "record", "return"}


def line_of(text, offset):
    return text.count("\n", 0, offset) + 1


def code_only(text):
    """The text with its literals and comments blanked out, and the
    offsets of the percent signs, which can delimit a string."""
    pieces = []
    percents = []
    position = 0
    after_name = after_tick = False
    while True:
        token = TOKEN.search(text, position)
        if not token:
            return "".join(pieces) + text[position:], percents
        pieces.append(text[position:token.start()])
        start, word = token.start(), token.group(0)
        position = token.end()
        tick = False
        if word.startswith("--"):
            pieces.append(" " * len(word))
            continue
        if len(word) > 1 and word[0] == '"':
            pieces.append(" " * len(word))
            after_name = True
        elif word == "'" and not after_name and text[start + 2:start + 3] == "'":
            position = start + 3
            pieces.append("   ")
            after_name = True
        else:
            pieces.append(word)
            if word == "%":
                percents.append(start)
            tick = word == "'"
            after_name = word in ")]@" or bool(re.match(r"\w", word)) and (
                after_tick or word.lower() not in RESERVED)
        after_tick = tick


def stem_of(path):
    return os.path.basename(path)[:-4]


def read_sources(fail):
    """The sources of the library: path, and text with only its code."""
    sources = {}
    names = {}
    for root, dirs, files in os.walk(SOURCES):
        dirs.sort()
        for name in sorted(files):
            path = os.path.join(root, name)
            if not name.endswith((".ads", ".adb")):
                continue
            if name in names:
                fail(path, 1, "the same name as %s: only one of them is analysed" % names[name])
            names[name] = path
            try:
                with open(path, encoding="utf-8-sig") as f:
                    text = f.read()
            except UnicodeDecodeError:
                fail(path, 1, "not UTF-8")
                continue
            for match in LINE_ENDS.finditer(text):
                fail(path, line_of(text, match.start()),
                     "a line that does not end with a line feed")
            sources[path], percents = code_only(text)
            for offset in percents:
                fail(path, line_of(text, offset), "a percent sign outside a string")
    return sources


def declarations(code, unit):
    """The generics and the instances that a source declares, each with
    its full name in lower case and its offset. The names of the
    packages, bodies and tasks that are open give the full name; unit
    is the parent of a subunit, or empty. Raises SyntaxError, with the
    offset, for a nesting that it cannot follow."""
    words = [(match[0].lower(), match.start()) for match in WORD.finditer(code)]
    words += [("", len(code))] * 3
    generics, instances = [], []
    opened = []  # for each: its name, or none for a block, and whether "begin" was read
    generic = accept = None
    depth = at = 0

    def full(name):
        return ".".join(part for part in [unit] + [o[0] for o in opened] + [name] if part)

    while words[at][0]:
        word, offset = words[at]
        before = words[at - 1][0] if at else ""
        after = words[at + 1][0]
        at += 1
        depth += (word == "(") - (word == ")")
        if depth:
            continue
        if word == "generic":
            generic = offset
        elif word in ("package", "procedure", "function", "task", "protected", "entry") \
                and before not in ("with", "access", "protected"):
            at += words[at][0] in ("body", "type")
            name = words[at][0]
            if name in RESERVED or name in "();":
                name = ""
            #  To the word that says what kind of declaration it is.
            while words[at][0] and (depth or words[at][0] not in ("is", "renames", ";")):
                depth += (words[at][0] == "(") - (words[at][0] == ")")
                at += 1
            kind, following = words[at][0], words[at + 1][0]
            if not kind:
                raise SyntaxError(offset)
            at += 1
            if generic is not None:
                if kind != "renames":
                    generics.append((full(name), generic))
                generic = None
            if kind != "is" or following in ("separate", "abstract", "null", "("):
                continue
            if following == "new" and word in ("package", "procedure", "function"):
                #  The list cannot name an instance whose name is an operator.
                if name:
                    instances.append((full(name), offset))
            else:
                opened.append([name, False])
        elif word == "begin":
            if opened and not opened[-1][1]:
                opened[-1][1] = True
            else:
                opened.append(["", True])
        elif word in ("accept", "return"):
            accept = word == "accept"
        elif word == "do" and accept:
            opened.append(["", True])
        elif word == "end":
            if after in STATEMENTS:
                at += 1
                continue
            if not opened:
                raise SyntaxError(offset)
            name = opened.pop()[0]
            if name and after != ";" and after != name:
                raise SyntaxError(offset)
    if opened or depth:
        raise SyntaxError(0)
    return generics, instances


def read_list(fail):
    """The lines of the list of proved generics: the generic and the
    instance of each, by the number of the line."""
    lines = {}
    if os.path.exists(PROVED):
        with open(PROVED, encoding="utf-8") as f:
            for number, line in enumerate(f, 1):
                names = line.lower().split()
                if len(names) != 2:
                    fail(PROVED, number, "not the name of a generic and that of an instance")
                elif names[0] in [generic for generic, _ in lines.values()]:
                    fail(PROVED, number, "%s is on a line before" % names[0])
                else:
                    lines[number] = names
    return lines


def check_generics(sources, units, complete, fail):
    """GNATprove analyses a generic through its instances only. A list
    names one instance for each generic, and the maintainer reads that
    it is an instance of that generic. This checks that the list leaves
    no generic out, and that the unit of each instance was proved."""
    generics, instances = {}, {}
    for path, code in sources.items():
        subunit = SUBUNIT.match(code)
        try:
            found = declarations(code, subunit[1].lower() if subunit else "")
        except SyntaxError as error:
            fail(path, line_of(code, error.args[0]), "declarations that the script cannot follow")
            continue
        for name, offset in found[0]:
            line = line_of(code, offset)
            if name in generics:
                fail(path, line, "%s has the full name of the generic at %s:%d"
                     % ((name,) + generics[name]))
            generics[name] = (path, line)
        #  A subunit belongs to the unit that its parents lead to.
        stem = stem_of(path)
        while stem not in units and "-" in stem:
            stem = stem.rpartition("-")[0]
        for name, offset in found[1]:
            line = line_of(code, offset)
            if name in instances:
                fail(path, line, "%s has the full name of the instance at %s:%d"
                     % ((name,) + instances[name][1:]))
            instances[name] = (stem, path, line)
    lines = read_list(fail)
    listed = {generic for generic, _ in lines.values()}
    for name, (path, line) in generics.items():
        if name not in listed:
            fail(path, line, "%s is generic, and %s does not list it: outside the proof"
                 % (name, PROVED))
    for number, (generic, instance) in lines.items():
        if generic not in generics:
            fail(PROVED, number, "no generic of the library has the name %s" % generic)
        if instance not in instances:
            fail(PROVED, number, "no instance in the library has the name %s" % instance)
        elif instances[instance][0] not in complete:
            fail(PROVED, number, "the unit of %s has no complete result of GNATprove" % instance)


def check_sources(sources, fail):
    for path, code in sources.items():
        for pattern, reason in REFUSED:
            for match in pattern.finditer(code):
                fail(path, line_of(code, match.start()), reason)
    if CONFIGURATION.search(os.environ.get(SWITCHES, "")):
        fail(SWITCHES, 1, HIDDEN)
    for path in glob.glob("*.gpr") + glob.glob(os.path.join(GENERATED, "*.gpr")) \
            + glob.glob(MANIFEST):
        with open(path, encoding="utf-8") as f:
            text = f.read()
        if path == MANIFEST:
            text = TOML.sub(lambda m: m[1] or "", text)
            #  An escape sequence can spell a switch in another way.
            for match in re.finditer(r"\\", text):
                fail(path, line_of(text, match.start()), "a backslash in a string")
        else:
            text = re.sub(r"(\"[^\"\n]*\")|--[^\n]*", lambda m: m[1] or "", text)
        #  A switch can be written as strings joined by an ampersand.
        text = JOINED.sub(lambda m: re.sub(r"\"\s*&\s*\"", "", m[0]) + "\n" * m[0].count("\n"),
                          text)
        for match in CONFIGURATION.finditer(text):
            fail(path, line_of(text, match.start()), HIDDEN)


def library_units(sources, fail):
    """The units of the library, by file name without its extension. A
    subunit belongs to its parent, whose body must have its stub."""
    units = {}
    codes = {}
    for path, code in sources.items():
        codes.setdefault(stem_of(path), []).append(code)
    for path, code in sources.items():
        subunit = SUBUNIT.match(code)
        if not subunit:
            #  The specification, when there is one, stands for the unit.
            if stem_of(path) not in units or path.endswith(".ads"):
                units[stem_of(path)] = path
            continue
        parent = subunit[1].lower().replace(".", "-")
        stub = re.compile(r"\b%s\b(?:\s*\((?:[^()]|\([^()]*\))*\))?[^;()]*\bis\s+separate\b"
                          % subunit[2], re.I)
        if stem_of(path) != "%s-%s" % (parent, subunit[2].lower()) \
                or not any(stub.search(c) for c in codes.get(parent, [])):
            fail(path, 1, "a subunit that its parent does not name: outside the proof")
    return units


class Result:
    """A result file of GNATprove, or an error for one in another form."""

    def __init__(self, path):
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        self.progress, self.stop = data["progress"], data["stop_reason"]
        self.generic = self.stop == "STOP_REASON_GENERIC_UNIT"
        self.complete = (self.progress, self.stop) == ("PROGRESS_PROOF", "STOP_REASON_NONE")
        names = {int(key): (entity["name"], entity["sloc"][0]["file"], entity["sloc"][0]["line"])
                 for key, entity in data["entities"].items()}
        self.states = [(names[int(key)], state) for key, state in data["spark"].items()]
        self.faults = []
        if self.complete:
            self.faults = [(a["file"], a["line"], "pragma Assume") for a in data["pragma_assume"]]
            self.faults += [(c["file"], c["line"], "a justified check")
                            for c in data["proof"] + data["flow"] if "suppressed" in c]
            self.faults += [names[key][1:] + ("a proof that is skipped",)
                            for key in data["skip_proof"] + data["skip_flow_proof"]]


def check_results(directory, sources, units, fail):
    """Reports the faults of the results, and returns the units that have
    a complete one."""
    by_name = {os.path.basename(path): path for path in sources}
    generated = {stem_of(p) for p in glob.glob(os.path.join(GENERATED, "*.gpr"))}
    seen = set()
    complete = set()
    for path in sorted(glob.glob(os.path.join(directory, "*.spark"))):
        stem = os.path.basename(path)[:-len(".spark")]
        seen.add(stem)
        try:
            result = Result(path)
        except (ValueError, KeyError, TypeError, AttributeError, IndexError) as error:
            fail(path, 1, "not a result in the form expected: %r" % error)
            continue
        if stem not in units and stem not in generated:
            fail(path, 1, "the result of a unit that is not a source under src/")
            continue
        for (name, file, line), state in result.states:
            if state != "all":
                fail(by_name.get(file, file), line,
                     "%s is not in SPARK, or its body is not: outside the proof" % name)
        for file, line, reason in result.faults:
            fail(by_name.get(file, file), line, reason)
        if stem not in units:
            continue
        if result.complete:
            complete.add(stem)
        unit = stem.replace("-", ".")
        if result.generic:
            if not any(re.search(r"\bgeneric\b", code, re.I) for source, code in sources.items()
                       if stem_of(source) == stem):
                fail(units[stem], 1, "not analysed, as if it were generic: outside the proof")
        elif not result.complete:
            fail(units[stem], 1, "the analysis stopped before the end of the proof: %s, %s"
                 % (result.progress, result.stop))
        elif not any(name.lower() == unit for (name, _, _), _ in result.states):
            fail(units[stem], 1, "the unit itself is not in SPARK: outside the proof")
    for stem, path in units.items():
        if stem not in seen:
            fail(path, 1, "GNATprove has no result for this unit: outside the proof")
    return complete


def main():
    failures = set()

    def fail(path, line, reason):
        failures.add((path, line, reason))

    sources = read_sources(fail)
    units = library_units(sources, fail)
    if not units:
        fail(SOURCES, 1, "no source of the library")
    check_sources(sources, fail)
    #  The results of another build profile could hide a missing one.
    directories = glob.glob(os.path.join(OBJECTS, "*", "gnatprove"))
    complete = set()
    if len(directories) == 1:
        complete = check_results(directories[0], sources, units, fail)
    else:
        fail(OBJECTS, 1, "%d directories of results of GNATprove, not 1; remove those of the "
             "other build profiles" % len(directories))
    check_generics(sources, units, complete, fail)

    for path, line, reason in sorted(failures):
        print("%s:%d: %s" % (path, line, reason))
    if failures:
        return 1
    print("proof: every unit is in the proof (%d); no pragma Assume, no justified check"
          % len(units))
    return 0


if __name__ == "__main__":
    sys.exit(main())

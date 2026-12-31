#!/usr/bin/env python3
"""The tests of scripts/check-proof.py, on temporary trees.

Each case writes the sources of a small library and synthetic result
files, with the fields that the checker reads in the form that GNATprove
16.1.0 gives them. GNATprove does not run, and the sources need not
compile. The case runs the checker and compares the places it reports
with those expected, so that a library that is refused without cause
fails as surely as a fault that is let through. Run by the lint step of
the check command; needs only Python 3.
"""

import json
import os
import subprocess
import sys
import tempfile

CHECKER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "check-proof.py")
RESULTS = "obj/development/gnatprove/"
LIST = "scripts/proved-generics.txt"

SPEC = "package Lib with SPARK_Mode is\n   function F (X : Integer) return Integer;\nend Lib;\n"
BODY = ("package body Lib with SPARK_Mode is\n"
        "   function F (X : Integer) return Integer is\n"
        "   begin\n%s"
        "      return X;\n"
        "   end F;\n"
        "end Lib;\n")
USES_GEN = ("with Root.Gen;\n"
            + SPEC.replace("end Lib", "   package P is new Root.Gen;\nend Lib"))


def result(*entities, progress="PROGRESS_PROOF", stop="STOP_REASON_NONE", **more):
    """A result file. Each entity is its name, its state and its places."""
    fields = {"proof": [], "flow": [], "pragma_assume": [], "skip_proof": [], "skip_flow_proof": []}
    fields.update(more)
    return json.dumps({
        **({} if stop == "STOP_REASON_GENERIC_UNIT" else fields),
        "progress": progress, "stop_reason": stop,
        "spark": {" %d" % i: state for i, (_, state, *_) in enumerate(entities, 1)},
        "entities": {" %d" % i: {"name": name, "sloc": [
            {"file": f, "line": line, "column": 1} for f, line in places]}
            for i, (name, _, *places) in enumerate(entities, 1)}})


F = ("Lib.F", "all", ("lib.ads", 2))
UNIT = ("Lib", "all", ("lib.ads", 1))
LIB = result(F, UNIT)
GENERIC = result(progress="PROGRESS_NONE", stop="STOP_REASON_GENERIC_UNIT")
GEN = {"root___gen__spark": GENERIC, "root___gen__ads":
       "generic\npackage Root.Gen with SPARK_Mode is\n   function G return Integer;\nend Root.Gen;\n"}


def lib(line="", spec=SPEC, body=None, proved=None, **more):
    """The valid library, with a line added to its body, with a list of
    proved generics or with other files."""
    tree = {"src/lib.ads": spec, "src/lib.adb": body or BODY % (line and line + "\n"),
            RESULTS + "lib.spark": LIB, "config/lib_config.gpr": "",
            RESULTS + "lib_config.spark": result(), "lib.gpr": "project Lib is\nend Lib;\n", LIST: proved}
    for name, text in more.items():
        name = name.replace("___", "-").replace("__", ".")
        tree[(RESULTS if name.endswith(".spark") else "" if name.endswith(".gpr") else "src/")
             + name] = text
    return {name: text for name, text in tree.items() if text is not None}



#  A generic in a nested package, beside another package, and an instance
#  in a function.
NESTED = """package body Lib with SPARK_Mode is
   package M is
   end M;
   package N is
      type T is new Integer;
      --  The generic.
      generic
      procedure Z;
   end N;
   package body N is
      procedure Z is
      begin
         null;
      end Z;
   end N;
   function F (X : Integer; B : Boolean) return Integer is
      procedure Y is new N.Z;
   begin
      return X;
   end F;
end Lib;
"""
#  Two subprograms of one name, each with a generic and a place for an
#  instance.
OVERLOADED = """package body Lib with SPARK_Mode is
   procedure F (X : Boolean) is
      generic
      procedure Z;
      procedure Z is null;
%s   begin
      null;
   end F;
   procedure F (X : Integer) is
      generic
      procedure Z;
      procedure Z is null;
%s   begin
      null;
   end F;
end Lib;
"""
#  Declarations and statements that open something, or only seem to.
FORMS = """package body Lib with SPARK_Mode is
   type R (B : Boolean) is record
      case B is
         when True => null;
         when False => C : Integer;
      end case;
   end record;
   type A is access protected procedure (X : Integer);
   type E is access function (X : Integer) return Integer;
   protected type P (N : Integer) with Priority => 1 is
      procedure Q;
      entry W (1 .. 2) (X : Integer);
   end P;
   protected body P is
      procedure Q is null;
      entry W (for I in 1 .. 2) (X : Integer) when True is
      begin
         null;
      end W;
   end P;
   task T;
   task body T is
   begin
      select
         accept W (X : Integer) do
            null;
         end W;
      or
         accept V;
      end select;
   end T;
   function "+" (X : R) return Integer is
   begin
      return Y : Integer do
         Y := (if X.B then 1 else 2);
      end return;
   end "+";
   function G (X : Integer) return Integer is (case X is when 1 => 2, when others => 3)
     with Pre => (for all I in 1 .. 2 => (if X = I then X'End /= 1));
   function H (X : Integer) return Integer is (declare Y : Integer := X; begin Y);
   procedure S (X : Integer; Y : Integer)
     with Import, Pre => (case X is when 1 => Y = 1, when others => True);
   procedure K renames S;
   function L return Integer is separate;
   package O is new Q.R (S => S);
   function F (X : Integer) return Integer is
   begin
      declare
         Y : Integer;
      begin
         Named : for I in A'Range loop
            begin
               if X = 1 then
                  Y := 1;
               end if;
            end;
         end loop Named;
      end;
      case X is
         when others => null;
      end case;
      return X;
   end F;
   generic
   procedure Z;
   procedure Z is null;
   procedure Y is new Z;
begin
   null;
end Lib;
"""


CASES = [
    ("a library in the proof", lib(), []),
    ("a unit that holds types only",
     lib(types__ads="package Types with SPARK_Mode is\nend Types;\n",
         types__spark=result(("Types", "all", ("types.ads", 1)))), []),

    ("a pragma Assume", lib("      pragma Assume (X > 0);"), ["src/lib.adb:4"]),
    ("a pragma Assume over two lines, in capitals",
     lib("      PRAGMA -- why\n        ASSUME (X > 0);"), ["src/lib.adb:4"]),
    ("a pragma Assume after a quote as a character",
     lib("      C := T'('\"'); pragma Assume (X > 0); D := '\"';"), ["src/lib.adb:4"]),
    ("a pragma Assume after a quote that follows a reserved word",
     lib("      case C is when'\"'=> pragma Assume (False); --  \"\n         when others => null;"),
     ["src/lib.adb:4"]),
    ("a pragma Assume after an attribute, a tick and a quote",
     lib("      C := X.all'Image & Y'Range'(\"'\"); pragma Assume (X > 0);"), ["src/lib.adb:4"]),
    ("quotes as characters in qualified expressions",
     lib("      C := X'Range'('\"'); pragma Assume (A); --  \"\n"
         "      C := [1]'('\"'); pragma Assume (B); --  \"\n"
         "      C := @'('\"'); pragma Assume (C); --  \""),
     ["src/lib.adb:4", "src/lib.adb:5", "src/lib.adb:6"]),
    ("a pragma Assume after a form feed in a comment",
     lib("      null; -- x\f pragma Assume (False);"), ["src/lib.adb:4"]),
    ("the other characters that end a line",
     lib("      null; -- \v\n      null; -- \x85\n      null; -- \u2028\n      null; -- \u2029"),
     ["src/lib.adb:%d" % line for line in (4, 5, 6, 7)]),
    ("a string between percent signs", lib("      S := %\"%; -- \""), ["src/lib.adb:4"]),
    ("a source that is not UTF-8", lib(spec=SPEC.encode() + b"--  \xe9\n"), ["src/lib.ads:1"]),
    ("a pragma Assume in a comment and in a string",
     lib("      --  No pragma Assume here.\n      Log (\"pragma Assume\"\"\");"), []),
    ("a pragma with a longer name", lib("      pragma Assume_No_Invalid_Values (On);"), []),

    ("a check justified as intentional",
     lib('      pragma Annotate (GNATprove, Intentional, "overflow", "why");'),
     ["src/lib.adb:4"]),
    ("a check justified as a false positive",
     lib('      pragma Annotate (GNATprove, False_Positive, "overflow", "why");'),
     ["src/lib.adb:4"]),
    ("a justification as an aspect",
     lib(spec=SPEC.replace("Integer;", 'Integer\n     with Annotate =>\n       (GNATprove,\n'
                                       '        Intentional, "overflow", "why");')),
     ["src/lib.ads:4"]),
    ("a subprogram whose proof is skipped",
     lib(spec=SPEC.replace("Integer;", "Integer\n     with Annotate => (GNATprove, Skip_Proof);")),
     ["src/lib.ads:3"]),
    ("a subprogram whose flow analysis and proof are skipped",
     lib("      pragma Annotate (GNATprove, Skip_Flow_And_Proof, F);"), ["src/lib.adb:4"]),
    ("an annotation that hides nothing",
     lib(spec=SPEC.replace("Integer;", "Integer\n     with Annotate => (GNATprove, Inline_For_Proof);")),
     []),

    ("SPARK_Mode Off in an aspect, on a nested package",
     lib(spec=SPEC.replace("end Lib", "   package P with SPARK_Mode => Off is\n   end P;\nend Lib")),
     ["src/lib.ads:3"]),
    ("SPARK_Mode Off in a pragma, in the private part",
     lib(spec=SPEC.replace("end Lib", "private\n   pragma SPARK_Mode (Off);\nend Lib")),
     ["src/lib.ads:4"]),

    ("SPARK_Mode Off between parentheses, with the name of the parameter",
     lib(spec=SPEC.replace("end Lib", "private\n   pragma SPARK_Mode (Mode => (Off));\nend Lib")),
     ["src/lib.ads:4"]),
    ("a policy that disables a contract",
     lib(spec="pragma Assertion_Policy (Pre => Check,\n  Post => Disable);\n" + SPEC),
     ["src/lib.ads:1"]),
    ("a check policy that disables a contract",
     lib("      pragma Check_Policy (Assert, DISABLE);"), ["src/lib.adb:4"]),
    ("a pragma that hides an assertion", lib("      pragma IGNORE_Pragma (Assert);"),
     ["src/lib.adb:4"]),
    ("a policy that disables nothing", lib("      pragma Assertion_Policy (Check);"), []),
    ("a file of configuration pragmas",
     lib(lib__gpr="project Lib is\n   --  No Local_Configuration_Pragmas.\n   package Compiler is\n"
         "      for Local_Configuration_Pragmas use \"x.adc\";\n   end Compiler;\nend Lib;\n"),
     ["lib.gpr:4"]),
    ("a file of configuration pragmas for every project",
     lib(lib__gpr='project Lib is\n   for Global_Configuration_Pragmas use "x.adc";\nend Lib;\n'),
     ["lib.gpr:2"]),
    ("a proof limited to one line",
     lib(lib__gpr='for S use (\n  "--steps=1", "--limit-line=lib.adb:4");\n'), ["lib.gpr:2"]),
    ("a proof in one mode",
     lib(lib__gpr='for S use (\n  "--mode=prove",\n  "--mode=" & "flow",\n  "--mode=all_x");\n'),
     ["lib.gpr:2", "lib.gpr:3", "lib.gpr:4"]),
    ("a proof in every mode", lib(lib__gpr='for S use ("--steps=1", "--mode=all");\n'), []),
    ("a proof in one mode, in the environment that the crate sets",
     dict(lib(), **{"alire.toml": 'ADAFLAGS.append = "--mode=all --mode=prove"\n'}),
     ["alire.toml:1"]),
    ("a switch written in two parts",
     lib(lib__gpr='for S use (\n  "-gnate" &\n  "c=x.adc",\n  "-gnatep=y");\n'),
     ["lib.gpr:2", "lib.gpr:4"]),
    ("a symbol of the preprocessor", lib(lib__gpr='for S use ("-gnateDM=Off");\n'), ["lib.gpr:1"]),
    ("a file of configuration pragmas, in the project file that the build writes",
     dict(lib(), **{"config/lib_config.gpr": 'S := ("-gnat2022", "-gnatec=x.adc");\n'}),
     ["config/lib_config.gpr:1"]),
    ("a file of configuration pragmas in the environment that the crate sets",
     dict(lib(), **{"alire.toml": '[environment]\nADAFLAGS.append = "-gnatec=x.adc"\n'}),
     ["alire.toml:2"]),
    ("a backslash in a string of the crate",
     dict(lib(), **{"alire.toml": 'a = "x"\nADAFLAGS.append = "-gnat\\u0065c=x.adc"\n'}),
     ["alire.toml:2"]),
    ("comments and strings of the crate",
     dict(lib(), **{"alire.toml": '#  Not -gnatec, nor "a\\b".\na = "x" # -gnatep\n'
                                  "b = \"it's\" # don't: -gnatec\n"}), []),
    ("a switch after a hash in a string of the crate",
     dict(lib(), **{"alire.toml": 'a = "# -gnatec=x"\nb = \'# -gnatep\'\nc = """\n# -gnateDM=1\n"""\n'}),
     ["alire.toml:1", "alire.toml:2", "alire.toml:4"]),
    ("another unit beside the one that the build writes",
     lib(more__spark=result(("More", "all", ("more.ads", 1)))), [RESULTS + "more.spark:1"]),
    ("a pragma Assume in the unit that the build writes",
     lib(lib_config__spark=result(pragma_assume=[{"file": "lib_config.ads", "line": 3}])),
     ["lib_config.ads:3"]),
    ("a switch that names a file of configuration pragmas, after two hyphens in a string",
     lib(lib__gpr='project Lib is\n   for S use ("-fmap=a--b", "-gnatec=x.adc");\nend Lib;\n'),
     ["lib.gpr:2"]),

    ("a unit without SPARK_Mode, with a subprogram",
     lib(plain__ads="package Plain is\n   function P return Integer is (1);\nend Plain;\n",
         plain__spark=result(("Plain.P", "no", ("plain.ads", 2)))),
     ["src/plain.ads:1", "src/plain.ads:2"]),
    ("a unit without SPARK_Mode, with a part that has it",
     lib(plain__ads="package Plain is\n   function P return Integer is (1) with SPARK_Mode;\nend;\n",
         plain__spark=result(("Plain.P", "all", ("plain.ads", 2)))), ["src/plain.ads:1"]),
    ("a unit without SPARK_Mode, with nothing to analyse",
     lib(plain__ads="package Plain is\nend Plain;\n", plain__spark=result()), ["src/plain.ads:1"]),
    ("a body outside SPARK",
     lib(lib__spark=result(F, ("Lib", "spec", ("lib.ads", 1)))), ["src/lib.ads:1"]),
    ("a unit that has no result", lib(other__adb="procedure Other is null;\n"),
     ["src/other.adb:1"]),
    ("a subunit, analysed with its parent",
     lib(body="package body Lib with SPARK_Mode is\n   function F (X : Integer := (1); Y : T) return Integer"
         " is separate;\nend Lib;\n",
         lib___f__adb="pragma Ada_2022;\nwith Ada.Text_IO;\nseparate (Lib)\nfunction F (X : Integer)"
         " return Integer is\nbegin\n   return X;\nend F;\n"), []),
    ("a subunit that its parent does not name",
     lib(lib___g__adb="separate (Lib)\nprocedure G is\nbegin\n   null;\nend G;\n"),
     ["src/lib-g.adb:1"]),
    ("a package that is a subunit, with a byte order mark, and a subunit of it, in a child unit",
     lib(lib___c__ads="package Lib.C with SPARK_Mode, Elaborate_Body is\nend Lib.C;\n",
         lib___c__adb="package body Lib.C with SPARK_Mode is\n   package N is\n      procedure P;\n"
         "   end N;\n   package body N is separate;\nend Lib.C;\n",
         lib___c___n__adb="\ufefflimited private with Lib;\nseparate (Lib.C)\npackage body N is\n"
         "   overriding procedure P is separate;\nend N;\n",
         lib___c___n___p__adb="separate (Lib.C.N)\noverriding procedure P is\nbegin\n   null;\nend P;\n",
         lib___c__spark=result(("Lib.C", "all", ("lib-c.ads", 1)))), []),
    ("a subunit in a file of another name",
     lib(body="package body Lib with SPARK_Mode is\n   procedure P is separate;\nend Lib;\n",
         lib___q__adb="separate (Lib)\nprocedure P is\nbegin\n   null;\nend P;\n"),
     ["src/lib-q.adb:1"]),
    ("a source with the name of one that the build writes",
     lib(lib_config__ads="package Lib_Config is\nend Lib_Config;\n"), ["src/lib_config.ads:1"]),
    ("two sources with the same name", dict(lib(), **{"src/old/lib.adb": BODY % ""}),
     ["src/old/lib.adb:1"]),
    ("a result of a unit that is not under src/",
     lib(other__spark=result(("Other", "all", ("other.ads", 1)))), [RESULTS + "other.spark:1"]),
    ("a unit whose analysis stopped before the proof",
     lib(lib__spark=result(F, UNIT, progress="PROGRESS_FLOW")), ["src/lib.ads:1"]),
    ("a unit whose analysis stopped with a reason",
     lib(lib__spark=result(F, UNIT, stop="STOP_REASON_FLOW_ERROR")),
     ["src/lib.ads:1"]),
    ("a unit with no reason and no progress",
     lib(lib__spark=result(F, UNIT, stop=None, progress="")), ["src/lib.ads:1"]),
    ("a unit not analysed as if it were generic", lib(lib__spark=GENERIC), ["src/lib.ads:1"]),

    ("a pragma Assume that only the result shows",
     lib(lib__spark=result(F, UNIT, pragma_assume=[{"file": "lib.adb", "line": 5}])),
     ["src/lib.adb:5"]),
    ("a justified check that only the result shows",
     lib(lib__spark=result(F, UNIT, proof=[{"file": "lib.adb", "line": 5, "suppressed": "why"},
                                           {"file": "lib.adb", "line": 4}])), ["src/lib.adb:5"]),
    ("a justified check of the flow analysis",
     lib(lib__spark=result(F, UNIT, flow=[{"file": "lib.adb", "line": 5, "suppressed": "why"}])),
     ["src/lib.adb:5"]),
    ("a skipped proof that only the result shows", lib(lib__spark=result(F, UNIT, skip_proof=[1])),
     ["src/lib.ads:2"]),
    ("a skipped flow analysis that only the result shows",
     lib(lib__spark=result(F, UNIT, skip_flow_proof=[1])), ["src/lib.ads:2"]),

    ("a generic unit that the list names with an instance",
     lib(spec=USES_GEN, proved="Root.Gen Lib.P\n", **GEN), []),
    ("the names of the list in another case, with more spaces",
     lib(spec=USES_GEN, proved="ROOT.gen   lib.p\n", **GEN), []),
    ("a generic unit that the list does not name", lib(spec=USES_GEN, **GEN),
     ["src/root-gen.ads:1"]),
    ("a generic unit that the list names in part",
     lib(spec=USES_GEN, proved="Gen Lib.P\n", **GEN), ["src/root-gen.ads:1", LIST + ":1"]),
    ("a list with no generic in the library", lib(proved="Root.Gen Lib.F\n"),
     [LIST + ":1", LIST + ":1"]),
    ("an empty list", lib(proved=""), []),
    ("a line of the list with one name",
     lib(spec=USES_GEN, proved="Root.Gen Lib.P\nRoot.Gen\n", **GEN), [LIST + ":2"]),
    ("a line of the list with three names",
     lib(spec=USES_GEN, proved="Root.Gen Lib.P Lib.P\n", **GEN),
     ["src/root-gen.ads:1", LIST + ":1"]),
    ("a generic that the list names twice",
     lib(spec=USES_GEN, proved="Root.Gen Lib.P\nRoot.Gen Lib.P\n", **GEN), [LIST + ":2"]),
    ("a line whose instance is not in the sources",
     lib(spec=USES_GEN, proved="Root.Gen Lib.Q\n", **GEN), [LIST + ":1"]),
    ("a line whose instance is a package that is no instance",
     lib(spec=USES_GEN.replace("end Lib;", "   package Q is\n   end Q;\nend Lib;"),
         proved="Root.Gen Lib.Q\n", **GEN), [LIST + ":1"]),
    ("a line whose instance is a formal package",
     lib(spec=SPEC.replace("end Lib", "   generic\n      with package Q is new Root.Gen (<>);\n"
                           "   package P is\n   end P;\n   package I is new P (J);\nend Lib"),
         proved="Root.Gen Lib.Q\nLib.P Lib.I\n", **GEN), [LIST + ":1"]),
    ("an instance whose unit is generic",
     lib(proved="Root.Gen Root.Gen.I\n", root___gen__spark=GENERIC,
         root___gen__ads=GEN["root___gen__ads"].replace(
             "end Root", "   package I is new Root.Gen;\nend Root")), [LIST + ":1"]),
    ("an instance whose unit has no result",
     lib(proved="Root.Gen Other.I\n", other__ads="package Other is\n   package I is new Root.Gen;\n"
         "end Other;\n", **GEN), ["src/other.ads:1", LIST + ":1"]),
    ("an instance whose unit was not analysed to the end",
     lib(spec=USES_GEN, proved="Root.Gen Lib.P\n",
         lib__spark=result(F, UNIT, progress="PROGRESS_FLOW"), **GEN),
     ["src/lib.ads:1", LIST + ":1"]),
    ("an instance that is a unit",
     lib(proved="Root.Gen Lib.I\n", lib___i__ads="with Root.Gen;\npackage Lib.I is new Root.Gen;\n",
         lib___i__spark=result(("Lib.I", "all", ("lib-i.ads", 2))), **GEN), []),
    ("an instance in a subunit",
     lib(body="package body Lib with SPARK_Mode is\n   procedure P is separate;\nend Lib;\n",
         proved="Root.Gen Lib.P.I\n", lib___p__adb="separate (Lib)\nprocedure P is\n"
         "   package I is new Root.Gen;\nbegin\n   null;\nend P;\n", **GEN), []),
    ("a generic function with formal units",
     lib(spec=SPEC.replace("end Lib", "   function P is new Root.Gen (F, 1);\nend Lib"),
         proved="Root.Gen Lib.P\n",
         root___gen__ads="generic\n   type A is access function return T;\n"
         "   type B is access protected function return T;\n"
         "   with function G return Integer;\n   with package Q is new R (<>);\n"
         "function Root.Gen return Integer with SPARK_Mode;\n", root___gen__spark=GENERIC), []),
    ("a generic of a nested package",
     lib(body=NESTED, proved="Lib.N.Z Lib.F.Y\n"), []),
    ("a generic of a nested package that the list names in another",
     lib(body=NESTED, proved="Lib.M.Z Lib.F.Y\n"), ["src/lib.adb:7", LIST + ":1"]),
    ("a generic of a nested package that the list does not name",
     lib(body=NESTED), ["src/lib.adb:7"]),
    ("two generics with one simple name",
     lib(body=NESTED.replace("   package N is\n", "   package N is\n      procedure Q;\n").replace(
         "   package M is\n", "   package M is\n      generic\n      procedure Z;\n"),
         proved="Lib.N.Z Lib.F.Y\n"), ["src/lib.adb:3"]),
    ("two generics with one full name",
     lib(body=OVERLOADED % ("", "      procedure Y is new Z;\n"), proved="Lib.F.Z Lib.F.Y\n"),
     ["src/lib.adb:10"]),
    ("two instances with one full name",
     lib(body=OVERLOADED.replace("      generic\n      procedure Z;\n      procedure Z is null;\n", "")
         % (("      procedure Y is new Root.Gen;\n",) * 2), proved="Root.Gen Lib.F.Y\n", **GEN),
     ["src/lib.adb:8"]),
    ("two instances with the names of operators",
     lib(spec=USES_GEN.replace("end Lib", "   function \"+\" is new Root.Gen;\n"
                               "   function \"-\" is new Root.Gen;\nend Lib"),
         proved="Root.Gen Lib.P\n", **GEN), []),
    ("a generic after every form that has an end", lib(body=FORMS, proved="Lib.Z Lib.Y\n"), []),
    ("a generic that is renamed",
     lib(spec=USES_GEN.replace("end Lib", "   generic package H renames Root.Gen;\nend Lib"),
         proved="Root.Gen Lib.P\n", **GEN), []),
    ("a declaration cut short", lib(body="package body Lib"), ["src/lib.adb:1"]),
    ("a declaration with no end", lib(body="package body Lib with SPARK_Mode is\n"),
     ["src/lib.adb:1"]),
    ("an end with another name",
     lib(body="package body Lib with SPARK_Mode is\nend Libs;\n"), ["src/lib.adb:2"]),
    ("an end too many",
     lib(body="package body Lib with SPARK_Mode is\nend Lib;\nend;\n"), ["src/lib.adb:3"]),
    ("a fault in an instance is reported in the generic unit",
     lib(spec=USES_GEN, proved="Root.Gen Lib.P\n",
         lib__spark=result(F, UNIT, ("Lib.P.G", "spec", ("root-gen.ads", 3), ("lib.ads", 4))), **GEN),
     ["src/root-gen.ads:3"]),

    ("a result file in another form", lib(lib__spark='{"progress": "PROGRESS_PROOF"}'),
     [RESULTS + "lib.spark:1"]),
    ("a result file that is not JSON", lib(lib__spark="{"), [RESULTS + "lib.spark:1"]),
    ("no results", {"src/lib.ads": SPEC}, ["obj:1"]),
    ("the results of two build profiles",
     dict(lib(), **{"obj/release/gnatprove/lib.spark": LIB}), ["obj:1"]),
    ("no sources", {RESULTS + "lib.spark": LIB}, ["src:1", RESULTS + "lib.spark:1"]),
]

#  Values of ADAFLAGS, and whether each is refused.
SWITCHES = [("-g -gnatec=x.adc", True), ("--mode=prove", True), ("-g --mode=all", False)]


def main():
    failed = 0
    for name, files, expected in CASES:
        with tempfile.TemporaryDirectory() as root:
            for path, body in files.items():
                path = os.path.join(root, path)
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, "wb") as f:
                    f.write(body if isinstance(body, bytes) else body.encode("utf-8"))
            out = subprocess.run([sys.executable, "-I", CHECKER], cwd=root,
                                 capture_output=True, text=True)
        reported = [line.split(": ")[0] for line in out.stdout.splitlines()
                    if not line.startswith("proof:")]
        if sorted(reported) != sorted(expected) or out.returncode != (1 if expected else 0):
            print("check-proof-test: %s: expected %s, exit %d and:\n%s"
                  % (name, expected, out.returncode, out.stdout + out.stderr), file=sys.stderr)
            failed = 1
    #  The switches that the environment gives to the compiler.
    for flags, refused in SWITCHES:
        with tempfile.TemporaryDirectory() as root:
            out = subprocess.run([sys.executable, "-I", CHECKER], cwd=root, capture_output=True,
                                 text=True, env=dict(os.environ, ADAFLAGS=flags))
        if ("ADAFLAGS:1: " in out.stdout) != refused:
            print("check-proof-test: ADAFLAGS=%s: exit %d and:\n%s"
                  % (flags, out.returncode, out.stdout), file=sys.stderr)
            failed = 1
    if failed:
        return 1
    print("check-proof-test: %d cases passed" % (len(CASES) + len(SWITCHES)))
    return 0


if __name__ == "__main__":
    sys.exit(main())

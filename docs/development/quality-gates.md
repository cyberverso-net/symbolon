# Quality gates

Every change must pass the gates below before it is merged. Continuous integration enforces the automated gates; the remainder are checked by the author before review and confirmed by the reviewer.

## Automated gates

| Gate | Command or tool | Requirement |
| --- | --- | --- |
| Build | `scripts/check.sh build` (`alr build`, with the toolchain that `alire.toml` pins) | No error |
| Tests | `scripts/check.sh test`: the harnesses under `tests/`, built with assertions on | All pass |
| Proof | `scripts/check.sh prove` (`gnatprove -j0 --checks-as-errors=on`, with the settings of package `Prove` of `symbolon.gpr`, then `scripts/check-proof.py`) | Every check proved, in every unit of the library; no justification, no `pragma Assume` |
| Proof step | `scripts/check.sh prover`: the units under `tests/prover/`, as described below | The step prove refuses what it must, with the prover of the pinned toolchain |
| Lint | `scripts/check.sh lint` | No long dash in a tracked file, or in an untracked file that `.gitignore` does not exclude; every relative link resolves; the tests of the scripts pass, as described below |
| Requirements matrix | `scripts/check.sh matrix` and, on a pull request, `scripts/matrix-changes.py` | Every file of the matrix, and its coverage table, follows the [format](../specification/README.md). No identifier is removed without its retirement, and none that was retired is used again |
| Sign-off | DCO check | Every commit of the pull request signed off |
| Commit signatures | Verified commit signatures check | Every commit in the pull request has a verified signature |
| Code scanning | CodeQL default setup and the code scanning rule of the ruleset on `main`, as described below | No CodeQL security alert of high or critical severity whose lines are all in the pull request diff |

## The check command

`scripts/check.sh` runs every check that needs only the working tree, with the same steps on the developer's machine and in continuous integration. `scripts/check.sh <step>` runs one step; each job of continuous integration runs one or more steps. Its steps are `lint`, `matrix`, `build`, `test`, `prove` and `prover`; the last four run with the toolchain that `alire.toml` pins, provisioned by Alire.

The step lint holds these rules:

- every relative link of the Markdown files in the link check's scope (`README.md`, `CONTRIBUTING.md`, `GOVERNANCE.md`, `SECURITY.md`, `CODE_OF_CONDUCT.md`, `CHANGELOG.md`, `changelog.d`, `docs`) resolves: the file exists, with the case as written, and an anchor names a heading of the target, as GitHub computes it (`scripts/check-links.py`). Its tests run first (`scripts/check-links-test.py`): broken links it must report, valid ones it must accept;
- no em-dash in any tracked file, or in any untracked file that `.gitignore` does not exclude (`scripts/check-dashes.sh`, after its tests `scripts/check-dashes-test.sh`);
- every script that a gate depends on, that is every script run by a required check or by the check command, is run by at least one test script, and a new script gets a test file of its own name. The step runs each test script of `scripts/`.

The step matrix (`scripts/check-matrix.py`) reports each broken rule with its file and line, and prints the number of rows not yet confirmed in each file, which is not a failure. It also compares the coverage of each source with the index of its sections, and has an option for the gate of a phase, both described in [Coverage](../specification/README.md#coverage). It checks the form of a row. Whether the row says what its source says is checked by a reader.

On a pull request, the job `Requirements matrix` also reports the changes of applicability and the changed texts of confirmed rows that the pull request makes, as the [matrix format](../specification/README.md#changes-of-applicability) describes (`scripts/matrix-changes.py`), in the summary of the job and in its log. GitHub drops a summary above 1 MiB, and the log then has the list. An entry in the report is not a failure: the reviewer reads the list, and compares it with what the pull request says. The list is made after the step matrix passes. The job fails when there is no list, when an identifier has left the matrix and is not in the table of retired identifiers, and when a row has an identifier that was retired. In the last two cases, when the step matrix has passed, the list is still made and the log names each identifier. A retired identifier that is used again and stays in the table already fails the step matrix, which names it. The check command does not make this comparison, which needs two commits.

The step prove builds the library, cleans the proof session and runs GNATprove, which fails on a check that is not proved. GNATprove accepts what the threshold refuses, so `scripts/check-proof.py` then fails the step, with the file and line, for each of these:

- a `pragma Assume`;
- a justified check, or a proof skipped by an annotation;
- a unit of the library, or a part of one, outside the proof: with `SPARK_Mode` off or absent, with no complete result of GNATprove, or generic and not in the list described below;
- what hides a contract from GNATprove: an assertion policy `Disable` or a `pragma Ignore_Pragma`;
- in `symbolon.gpr`, `alire.toml` or the variable `ADAFLAGS`: a file of configuration pragmas, a switch of the preprocessor, or a limit on what is proved (`--limit-line` and the like, and a `--mode` other than `all`).

These count as outside the proof too: an imported subprogram, an instance of `Ada.Unchecked_Conversion` or `Ada.Unchecked_Deallocation`, a library unit that renames another, and an instance of a generic of the SPARK library whose own code is justified or not in SPARK, such as its containers.

A generic of the library is proved only through its instances, and the script does not work out which instance belongs to which generic. The file `scripts/proved-generics.txt` lists each generic of the library on one line, by its full name, with the full name of one instance that proves it. The script fails on a generic of the library that the file does not list, on a line whose generic or instance is not in the sources, and on an instance whose unit has no complete result of GNATprove. That the instance is an instance of that generic is for the maintainer to read, with every change to the file.

The script reads the sources without compiling them, and refuses what it cannot follow: two source files with the same name, two generics or two instances with the same full name, declarations whose nesting it cannot follow, a string between percent signs, a source with a vertical tab, a form feed or a Unicode line terminator (next line, line separator or paragraph separator), a source that is not UTF-8, and a backslash in a string of `alire.toml`.

The script reads text. It finds what the list above names when it is written in the ordinary way, and it fails on what it cannot follow. It does not replace the review of a pull request. A change to `alire.toml`, to a project file, to this script or to a workflow is the maintainer's to read before merging.

The step prover tests the step prove with the prover of the pinned toolchain (`tests/prover/run.sh`). The tests of the step lint replace GNATprove with a stub, or with results written by hand, and do not show what GNATprove does. Each directory under `tests/prover/` holds small units, and the step prove runs in a temporary directory, with these units in the place of the sources of the library. GNATprove accepts each of them. The step prove must then pass on the units of `clean`, and fail on a `pragma Assume`, on a justified check and on a unit left out of the proof, with exactly the failures expected. For the first two, a second run of `scripts/check-proof.py`, with its search of the source text for these constructs turned off, must find them in the results of GNATprove. The units are outside the library, and the proof of the library does not read them. The hosted workflow runs the step in the job `prove`.

## Code scanning merge protection

CodeQL runs through the default setup of code scanning. The ruleset on `main` holds a code scanning rule: a pull request cannot be merged while CodeQL reports a security alert of high or critical severity, while its analysis is in progress, or if CodeQL is not configured. The rule is not a status check, and it has one limit, accepted:

- **Lines in the diff.** The rule considers only an alert whose lines are all in the pull request diff, which means a new finding. An alert that already exists on `main` does not block a pull request. It goes through triage in the code scanning alerts of the repository instead.

The rule also does not apply to Dependabot pull requests analysed by the default setup.

GitHub documents these limits in [Code scanning merge protection](https://docs.github.com/en/code-security/concepts/code-scanning/merge-protection).

## Report of sensitive changes

A change can be small in a diff and large in effect: a step taken out of a workflow, a looser check, a test removed, a setting of the prover. On a pull request, the job `Sensitive changes` lists each file of the classes below that is added, changed, removed or renamed (`scripts/sensitive-changes.py`). The list is in the summary of the job and in its log, and one line says when it is empty.

| Class | Files |
| --- | --- |
| Workflows and configuration of the repository | Everything under `.github/`, every `.gitattributes` and `.gitignore`, and `.gitmodules` |
| Checks | Everything under `scripts/` |
| Build and proof | The manifest and the lock file of Alire, every project file, every file of configuration pragmas (`.adc`) or of configuration of gprbuild (`.cgpr`), `config/` and `alire/` |
| Tests and vectors | Everything under `tests/` |
| Decisions and governance | Everything under `docs/design/`, such as the decision records, the trust model and the trusted base register, the [format](../specification/README.md) of the requirements matrix, the section indexes under `docs/specification/requirements/sections/`, `docs/project/`, the development process, this document, `GOVERNANCE.md`, `SECURITY.md`, `CONTRIBUTING.md` and the licence |

The script reads the classes from `scripts/sensitive-files.txt`, in the version of the base and in that of the pull request. A file that a pull request changes is therefore in the list even when the same pull request takes it out of its class.

The report is not a gate, and an entry in it is not a failure: the maintainer reads the diff of each file listed. The job fails when there is no list. The report has these limits:

- it does not say what changed inside a file;
- the job runs the workflow and the script of the pull request itself, so a change to either can change the list;
- it does not list a change to the contract of a public operation, or a unit that leaves the proof. Both are planned for phase 2, with the engines.

To make the list for a branch: `python3 -I scripts/sensitive-changes.py "$(git merge-base main HEAD)" HEAD`.

## Proof rules

Silver means that every possible run-time error (overflow, index out of range, division by zero, uninitialised read) is proved absent; Gold means that in addition the declared functional contracts are proved.

- No `pragma Assume`, anywhere, ever.
- A contract is not weakened, and the assurance level of a unit is not changed, without the maintainer's explicit agreement, recorded in the record that governs the unit.
- The prover settings (`symbolon.gpr`, package `Prove`) change only with a recorded rationale.
- An unproved check in existing code is reported with a diagnosis before it is touched. Unproved checks in the code a change adds are fixed by the change and listed, with their diagnosis and fix, in the pull request.
- Package headers state the proof status honestly: proved, tested, trusted, and cite the records they implement.

## Author gates

The Ada/SPARK stack has no author gate of its own beyond the automated gates.

Thresholds apply to the change under review. The proof rules admit no shortfall: every check is proved, with no justification and no `pragma Assume`. For any other threshold, a shortfall is acceptable only with a written justification in the pull request, for example code that is unreachable by construction.

## Kinds of test

Every test harness under `tests/` compiles the library with assertions on, so every executable contract and invariant runs; a contract violation is a test failure.

- **Known-answer vectors** from the specification's own examples.
- **Negative vectors**: every refusal status produced by at least one input.

## Review checklist

The reviewer, and the author before requesting review, checks that:

1. Each acceptance criterion is met and has a test that would fail without the change.
1. The implementation follows the cited clauses of the standards; deviations are recorded.
1. Errors are typed and informative, and do not leak secret material.
1. New dependencies are justified.
1. Every new contract is either proved or stated as tested or trusted, in the package header and in the trust model; every new trusted item has its row in the trusted base register.
1. The provenance rule in [CONTRIBUTING.md](../../CONTRIBUTING.md) is respected: no code or test data under incompatible licences.
1. Documentation and comments follow the [style guide](style-guide.md): every statement the change adds is true of the code as changed, and nothing it adds could be removed without loss.

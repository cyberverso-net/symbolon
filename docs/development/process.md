# Development process

This document describes how work is planned, tracked and delivered. It applies to every contributor, including the maintainer.

## Planning structure

| Level | GitHub feature | Purpose |
| --- | --- | --- |
| Phase | Milestone | A roadmap phase with exit criteria, as in [roadmap.md](../project/roadmap.md) |
| Epic | Issue of type *Epic* | A coherent capability; its stories are attached as sub-issues |
| Story | Issue of type *Story* | One user-visible increment that can be implemented, tested and reviewed on its own |
| Task | Issue of type *Task* | Technical work with no direct user-visible effect, for example CI or tooling |
| Bug | Issue of type *Bug* | A defect in released or merged behaviour |

The project board, *Symbolon roadmap*, shows every open item with its status, milestone and area.

## Writing stories

Every story uses the *Story* issue form and contains:

- a user story: "As a … I want … so that …";
- the context and any relevant ADR;
- numbered acceptance criteria, each one testable;
- the normative references (standard and clause) that the implementation must follow;
- the proof obligations: the units and contracts it adds or changes, with the assurance level of each (Gold, Silver, tested, trusted);
- the tests and vectors it adds;
- what is explicitly out of scope for the story.

A story should be small enough to be implemented and reviewed in a few days. A larger story is split before it is started.

## Definition of Ready

A story may move to *Ready* when:

- its acceptance criteria are complete and testable;
- its normative references are identified;
- any decision it depends on is recorded in an accepted ADR;
- the issues it depends on are done;
- it fits within [scope.md](../project/scope.md).

## Workflow

| Status | Meaning |
| --- | --- |
| Backlog | Identified, not yet ready |
| Ready | Meets the Definition of Ready |
| In progress | Being implemented on a branch |
| In review | Pull request open |
| Done | Merged and meets the Definition of Done |

Branches are named `<type>/<issue>-<short-slug>`, for example `story/42-short-slug`. Pull requests reference their issue with `Closes #42` and are merged by squash, with a commit message that follows [CONTRIBUTING.md](../../CONTRIBUTING.md).

`.github/CODEOWNERS` names the maintainer as owner of every file. While there is a single maintainer, the ruleset on `main` must not require code-owner review, because the only code owner cannot approve their own pull requests. The other rules on `main` are listed in [CONTRIBUTING.md](../../CONTRIBUTING.md).

The proof runs in the job `prove` of the hosted workflow, a required check. A project that moves the proof to a status posted from its own machine turns the merge queue off and requires branches to be up to date with `main`.

## Definition of Done

A story is done when:

- every acceptance criterion is met and covered by a test;
- all [quality gates](quality-gates.md) pass;
- the change has been reviewed against the review checklist in [quality-gates.md](quality-gates.md);
- every check in the units it touches is proved, with no justification and no `pragma Assume`;
- the documentation it owes is written: the package headers, the trust model, the trusted base register for an item it adds or discharges;
- any significant decision is recorded in an ADR;
- a changelog fragment is added under `changelog.d/` where one is needed, as described in [changelog.d/README.md](../../changelog.d/README.md).

## Labels

| Label | Use |
| --- | --- |
| `area: specification`, `area: holder`, `area: verifier`, `area: mdoc`, `area: crypto`, `area: interop`, `area: docs`, `area: ci` | The area concerned |
| `priority: high`, `priority: low` | Deviation from normal priority |
| `needs: adr` | A decision must be recorded before work can proceed |
| `needs: discussion` | Scope or approach not yet agreed |
| `blocked` | Waiting on another item, named in the issue |

Issue type, milestone and status are not duplicated as labels.

## The review at the close of a milestone

Before a milestone is closed, the whole repository is reviewed:

- the documents against each other and against the code;
- the integrity of the proofs;
- the commands the documents give for reproducing a result, run as written on a clean clone, with their outputs compared with the text;
- the requirements matrix against the code, the proofs and the tests it links.

The author triages the findings: each is fixed in a pull request of its own before the milestone is closed, recorded as an issue, or answered with the reason.

## Releases

Versions follow Semantic Versioning. Before 1.0, minor versions may contain breaking changes, which are listed in the changelog. A release is tagged `vX.Y.Z` from `main` once its milestone's exit criteria, or the subset planned for that release, are met. When a release is prepared, the changelog fragments in `changelog.d/` are compiled into [CHANGELOG.md](../../CHANGELOG.md).

## Dependency updates

Dependabot proposes version updates weekly, as configured in `.github/dependabot.yml`. Its pull requests pass the same checks as any other.

| Entry | Groups | Review |
| --- | --- | --- |
| `github-actions` | None | The normal checks |

## The watch on upstream

Upstream here means the repository of Multipaz, a similar library that the project watches and does not follow, as [ADR-0003](../design/adr/0003-assign-roles-to-the-external-references.md) sets out. The maintainer reads it at the start of each milestone, and before the planning of interoperability work. The maintainer reads upstream's `main` and tags with `scripts/upstream-watch.sh`. It runs `git ls-remote` on upstream's public repository, with no credential, and compares the result with `scripts/upstream-refs.txt`, the last reading. It prints one line, "unchanged" or what moved, and with `--notify` shows a notification when something moved or upstream could not be read. The record changes only by a pull request, once what moved has been read and its consequences for the pins considered: `scripts/upstream-watch.sh --update` rewrites it.

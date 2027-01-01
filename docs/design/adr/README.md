# Architecture decision records

An architecture decision record (ADR) captures one significant decision: the context, the decision itself, and its consequences. ADRs explain *why* the project is the way it is, so that later contributors can understand a choice before proposing to change it.

## When to write an ADR

Write an ADR for any decision that:

- fixes or changes the version, the edition or the profile of a standard that the project implements;
- adopts a reading of a standard where it is ambiguous, or where two standards conflict;
- adds, removes or changes a role, a flow, a credential format or a supported option;
- changes the class of a claim or a threshold of the quality gates;
- adds an item to the trusted base that is not the update of a tool;
- defines or changes a public interface of the engines, the cryptographic interfaces included;
- chooses a verification tool or a formal model;
- adds a dependency;
- would be costly to reverse.

Routine implementation choices do not need an ADR.

## Process

1. Copy [template.md](template.md) to `NNNN-short-title.md`, using the next free number.
2. Set the status to *Proposed* and open a pull request. Link the issue that prompted the decision.
3. Discussion happens on the pull request. When the maintainer approves, set the status to *Accepted* and merge.
4. An accepted ADR is not edited in substance. To change a decision, write a new ADR that supersedes it, and set the old one's status to *Superseded by ADR-NNNN*.
5. An accepted ADR may be corrected for factual accuracy without a superseding ADR, provided the decision itself does not change. Examples are a version number, a reference or a statement about a third-party project. The pull request states what was corrected and why.
6. A later ADR that changes part of an earlier one adds a dated note to the earlier ADR, under a `## Notes` heading, without editing the record. When the later ADR supersedes part of the record, the status line of the earlier ADR and its index row name that part, for example *Accepted; choice of the parser superseded by ADR-NNNN*.

When the lead maintainer accepts an ADR directly, without a *Proposed* stage, the pull request states this and why. When the ADR also changes the charter, scope or roadmap, the comment period in GOVERNANCE.md applies, and it may be shortened only under the provision there.

## Statuses

| Status | Meaning |
| --- | --- |
| Proposed | Under discussion |
| Accepted | In force |
| Rejected | Considered and not adopted; kept for the record |
| Superseded | Replaced by a later ADR, named in the status |
| Accepted; *part* superseded by ADR-NNNN | In force, except for the named part of the record, which a later ADR replaces; a dated note in the record says how |

## Index

| ADR | Title | Status |
| --- | --- | --- |
| [0001](0001-record-architecture-decisions.md) | Record architecture decisions | Accepted |
| [0002](0002-take-openid4vp-under-haip-as-the-baseline.md) | Take OpenID4VP 1.0 under HAIP 1.0 as the normative baseline | Accepted |
| [0003](0003-assign-roles-to-the-external-references.md) | Treat the standards as the specification and give each external reference a role | Accepted |
| [0004](0004-classify-every-claim.md) | Classify every claim in four classes and name the object of each proof | Accepted |
| [0005](0005-keep-two-presentation-modes.md) | Keep standard mdoc presentation and zero-knowledge presentation as two modes | Accepted |
| [0006](0006-implement-annex-c-on-the-digital-credentials-api.md) | Implement the retrieval of ISO/IEC TS 18013-7 Annex C on the Digital Credentials API | Accepted |
| [0007](0007-keep-the-matrix-as-one-csv-file-for-each-source.md) | Keep the requirements matrix as one CSV file for each source | Accepted |
| [0008](0008-read-each-source-with-the-versions-it-cites.md) | Read each source with the versions it cites, and fix those versions | Proposed |
| [0009](0009-accept-algorithms-by-an-explicit-policy.md) | Accept cryptographic algorithms by an explicit policy, with a strict policy at 384 bits | Accepted |
| [0010](0010-defer-sd-jwt-vc-and-analyse-it-beside-mdoc.md) | Defer the SD-JWT VC format, and analyse it beside mdoc in phases 0 and 1 | Accepted |
| [0011](0011-write-the-engines-in-spark.md) | Write the engines in SPARK, prove them with GNATprove, and try integration at the end of phase 1 | Accepted |

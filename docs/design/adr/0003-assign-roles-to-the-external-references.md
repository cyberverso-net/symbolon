# ADR-0003: Treat the standards as the specification and give each external reference a role

- **Status:** Accepted
- **Date:** 2026-12-30

## Context

Symbolon builds both ends of the protocol. A presentation between its own Holder and Verifier can succeed while both share the same misreading of a standard. The project therefore needs references outside itself, and it needs to know what each of them is evidence of.

Several are at hand: the standards, the conformance suite of the OpenID Foundation, other implementations, and specifications of tests.

## Decision

Each external reference has one role.

| Reference | Role |
| --- | --- |
| The standards: OpenID4VP, HAIP, ISO/IEC 18013-5 and ISO/IEC TS 18013-7 | The specification |
| The conformance suite of the OpenID Foundation | The executable conformance test, for both roles |
| [Multipaz](https://github.com/openwallet-foundation/multipaz), `openwallet-foundation/multipaz` | A similar library, watched from the start, and a peer for interoperability. It is not the specification and not an upstream to follow |
| The [Functional Conformance Assessment Framework](https://conformance.eudi.dev/), `conformance.eudi.dev` | A source of test cases for the Holder, at a version that phase 0 chooses and pins. The project uses it as a reference and does not declare itself there |

When an implementation or a test suite disagrees with a standard, the standard prevails and the divergence is recorded. When two standards conflict, or one is ambiguous, the reading that the project adopts is a decision record.

Symbolon is implemented from the standards. Another implementation may be read to understand a behaviour. No code is copied from it.

## Alternatives considered

| Option | Advantages | Disadvantages |
| --- | --- | --- |
| Follow a reference implementation as the specification | Fast, and interoperable with that implementation | Its misreadings and its choices become the project's, and no requirement traces to a clause |
| Take the conformance suite as the specification | A test decides every question | The suite covers what its authors chose to test, and can itself be wrong |
| The standards alone, with no external check | No dependence on other projects | Nothing reveals a misreading that Holder and Verifier share |

## Consequences

Every requirement traces to a clause of a standard. A test of the suite or the behaviour of a peer is evidence, and never the source of a requirement. The project watches the repository of Multipaz, as the development process describes. Divergences from a peer or from the suite are recorded with their resolution.

## Verification impact

A passed conformance test and a completed presentation with a peer put a claim in the class tested. Neither proves a property. A divergence that traces to an ambiguity of a standard produces a decision record, and the reading it adopts is a trusted item.

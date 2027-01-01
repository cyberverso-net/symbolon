# ADR-0005: Keep standard mdoc presentation and zero-knowledge presentation as two modes

- **Status:** Accepted
- **Date:** 2026-12-30

## Context

A standard mdoc presentation discloses the attributes that the Holder authorises, by selective disclosure. A zero-knowledge proof can instead show a property of a credential without disclosing the attributes it depends on. The two are distinct mechanisms.

OpenID4VP 1.0 and HAIP 1.0 specify the first. No normative specification that applies to the second has been identified and verified.

longfellow-spark, by the same maintainer, generates and verifies zero-knowledge proofs on properties of mdoc credentials. Its own documents, the [trust model](https://github.com/cyberverso-net/longfellow-spark/blob/3a2136f35886bda34166bf23a5dafe977ef4d9ed/docs/guide/trust-model.md) and the [trusted base register](https://github.com/cyberverso-net/longfellow-spark/blob/3a2136f35886bda34166bf23a5dafe977ef4d9ed/docs/guide/trusted-base.md), state the limits of its proofs: some of them rest on two Lean theorems that GNATprove takes as given through the contracts of two bridges, whose bodies are outside SPARK, and the link between the Lean model of the verifier and the code is mostly by reading.

## Decision

Symbolon has two presentation modes.

| Mode | Status | Role |
| --- | --- | --- |
| Standard mdoc presentation | The baseline | The round trip under the normative baseline. It is the object of the verification of the protocol and of the interoperability tests |
| Zero-knowledge presentation, with longfellow-spark | Experimental | It reuses the cryptographic guarantees that exist, and its aim is to verify the composition of protocol, authorisation, session binding and cryptographic proof |

The second mode stays experimental until an applicable normative specification is identified and verified. It must preserve the properties of authentication, trust and session binding that the protocol requires. It is selected explicitly and never changes the first mode.

## Alternatives considered

| Option | Advantages | Disadvantages |
| --- | --- | --- |
| The standard presentation only | A smaller project | It leaves the composition of a zero-knowledge proof with the protocol unexamined |
| Zero-knowledge presentation first | It addresses the newer question first | There is no normative baseline, so nothing anchors the protocol. One candidate peer exists, [Multipaz](https://developer.multipaz.org/docs/guides/zkp/), which integrates Longfellow, the system that longfellow-spark implements. Whether it can work with the experimental profile is not established |
| A separate project for zero-knowledge presentation | A clean separation | The composition with the protocol is the point, and it can be verified only inside the engines |

## Consequences

The standard mode is complete before the experimental one starts. The experimental mode has its own profile, which the project documents and labels as such.

## Verification impact

The assumptions of longfellow-spark become rows of the trusted base register when the dependency enters, the assumed contracts among them. The trust model states which properties of authentication, trust and session binding the experimental mode preserves, and on what basis.

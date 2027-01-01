# Project charter

This document states why Symbolon exists, what it aims to achieve and how each goal is judged. It is for contributors, reviewers and anyone considering the engine. The features are set out in the [scope](scope.md), the phases in the [roadmap](roadmap.md).

## Mission

To build a high-assurance protocol engine for the presentation of mdoc credentials, with OpenID for Verifiable Presentations (OpenID4VP) and with ISO/IEC TS 18013-7 Annex C, as a Holder and a Verifier written in Ada/SPARK. For each of its properties, the project states whether it is proved, tested or assumed.

## Context

OpenID4VP is a protocol by which a Verifier requests credentials and a Holder presents them. The High Assurance Interoperability Profile (HAIP) restricts its options. The mdoc credential format is defined in ISO/IEC 18013-5, and ISO/IEC TS 18013-7, a Technical Specification, covers its presentation over the internet. HAIP 1.0 is the design baseline. The normative analysis of phase 0 fixes the exact versions, the editions and the requirements that apply.

On the W3C Digital Credentials API the engines also implement the retrieval that ISO/IEC TS 18013-7 defines in its Annex C, a second protocol beside OpenID4VP.

In this document, assurance refers to the evidence that supports a property of the engine. It is not a level of assurance of an identity scheme.

A protocol raises questions that a cryptographic primitive does not. Its security also depends on states and transitions, on the authorisation to disclose, and on the binding of each response to its request and session. Correct cryptography does not compensate for a transition that bypasses a check.

A proof about source code is not a proof about the binary that runs. The compiler, the run-time, the external libraries, the operating system and the hardware remain trusted unless something else covers them. The [trust model](../design/trust-model.md) keeps these layers apart.

## Goals

Each goal has a criterion by which it is judged met.

| Id | Goal | Criterion |
| --- | --- | --- |
| G1 | **Traceability.** Every applicable requirement can be followed to what implements and checks it. | The requirements matrix links each applicable requirement to the code and to its proof or test. Each exclusion has a reason. |
| G2 | **Stated assurance.** The reader knows what supports each property. | Every stated property is classified as proved, tested, trusted or out of scope. A proved property names what the proof is about: a formal model or the code. Every trusted item has a row in the [trusted base register](../design/trusted-base.md). |
| G3 | **Protocol security.** The security properties of the interaction are precise and verified. | Phase 1 fixes the set of properties, each with its source, its intended class, and whether it is proved on a model or on the code. At least one property of that set, for each role, is proved on the code. For a property proved on a model, the correspondence between the model and the code is classified as proved, tested or trusted. A property that does not reach its intended class, or that is proved on a model only where phase 1 asked for the code, is restated as what it reached, by a decision record, and the goal is then met in part, which the trust model says. Without one property proved on the code for each role, the goal is not met. |
| G4 | **Proved code.** The SPARK code meets its contracts and has no run-time errors, within the stated assumptions. | Every check in the project's own SPARK code is proved, with no justification and no `pragma Assume`. Every contract that is assumed because its body is outside SPARK has a row in the trusted base register. |
| G5 | **Interoperability.** Holder and Verifier work with implementations that do not share their reading of the standards. | For the supported options, both roles pass the applicable tests of the OpenID Foundation conformance suite, and each role completes a presentation in each flow and with each protocol in scope with at least one independent implementation, one that shares no code with Symbolon and has other authors. Where one of the two does not exist for a role, a flow and a protocol, the goal is met for that combination on the evidence that exists, and the trust model says which is missing. Where neither exists, the trust model names the combination as without evidence from outside the project, and the goal is met in part. Without a presentation completed with an independent implementation for each role, the goal is not met. |
| G6 | **Zero-knowledge presentation, experimental.** The engine can present and verify zero-knowledge proofs on properties of mdoc credentials, using longfellow-spark. | A Holder and Verifier round trip completes under a documented experimental profile. The trust model states which properties of authentication, trust and session binding are preserved, and on what basis. |

The properties considered for G3 are candidates until phase 1 fixes them. They concern authorisation before disclosure, rejection of invalid requests, binding to request, session and destination, nonce handling, and safe behaviour on error and cancellation.

Passing the tests named in G5 is not a certification. Whether to self-certify is a separate decision.

## Guiding principles

1. **No guarantee beyond what is shown.** A property is described by its class and its assumptions. The project does not claim full conformance with HAIP before every applicable requirement is implemented and verified.
2. **The standards are the specification.** Other implementations and test suites serve for comparison and testing. When one of them disagrees with the standard, the standard prevails and the divergence is recorded. When two standards conflict, or one is ambiguous, the reading the project adopts is a decision record.
3. **Analysis before code.** Requirements, state machines, the threat model and the security invariants are written before the implementation that depends on them.
4. **An engine independent of its surroundings.** The engine does not depend on a user interface or on a platform.
5. **A round trip is necessary, not sufficient.** The project's own Holder and Verifier could share the same misreading of a standard. Independent vectors, negative tests and external implementations are also required.
6. **A smaller trusted base, step by step.** Each trusted item is explicit, and the project works to reduce their number and extent.
7. **Experimental work is labelled.** Zero-knowledge presentation stays experimental until an applicable normative specification is identified and verified. It is distinct from the selective disclosure of a standard mdoc.

## Out of scope for the project as a whole

- A wallet application, or the verification of a whole wallet application.
- A user interface for end users.
- A general proof of the compiler, the operating system or the hardware. The project records its reliance on them.

Exclusions that may change, such as credential issuance with OpenID4VCI, are in the [scope](scope.md).

## First user

The project has no external user yet. Its first user will be its own test application, a Holder and a Verifier that complete a standard mdoc presentation through the engine's public interfaces. It will need explicit interfaces, a definite result for every transaction, and errors that disclose nothing without authorisation.

The first reader of the project's assurance claims is a reviewer who checks them against the standards and the evidence. The requirements matrix, the trust model and the trusted base register are written for that reader.

Integration in mobile applications is a direction to be studied, not a commitment to a user or a platform.

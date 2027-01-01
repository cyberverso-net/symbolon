# Roadmap

The project advances in phases. Each phase ends at a gate with explicit exit criteria; the next phase starts only when they are met. No duration is given: a phase lasts until its exit criteria are met.

The goals named below, G1 to G6, are those of the [charter](charter.md).

## Phase 0: Normative analysis

Deliverables:

- A decision record that fixes the version of each specification and the edition of each ISO text.
- The requirements matrix: every requirement of OpenID4VP 1.0, HAIP 1.0, ISO/IEC 18013-5 and Annex C of ISO/IEC TS 18013-7 that concerns the two roles and the flows in scope, with its clause, its role, its flow and its level of obligation. The matrix also holds the requirements of the IETF SD-JWT VC format, which the scope defers.
- The list of supported options and the list of exclusions, each exclusion with its reason.
- The applicable test plans of the OpenID Foundation conformance suite, for each role and flow, and the independent implementations available for each protocol.
- The glossary, with the source of each term.

Exit criteria:

- Every clause of the sections in scope is classified as applicable, excluded or not concerning the two roles.
- Every citation in the matrix is checked against the published text.
- The maintainer has accepted the record of versions and editions.

## Phase 1: Formal specification

Deliverables:

- The state machines of the Holder and of the Verifier, for every flow in scope, with the conditions of acceptance, error and cancellation.
- The threat model.
- The set of security properties, each with its source, its intended class and the object of its proof, as goal G3 requires. A property that does not depend on the credential format is stated without one, with what mdoc and SD-JWT VC each provide for it.
- A decision record on the tools that verify the state machines.
- The specification of the cryptographic interfaces and of the algorithm policy, with the uses that the policy covers, and the decision record on the implementation behind the interfaces.
- The units of the library, in the [architecture](../design/architecture.md).
- A trial of integration in small: one proved unit of the library, exported through a C interface, built for ARM64 on Android and on iOS with freely available tools, and called from a wrapper in another language, as [ADR-0011](../design/adr/0011-write-the-engines-in-spark.md) sets out.

Exit criteria:

- Every requirement of the matrix that concerns behaviour maps to a state, a transition or a condition, or is stated as outside the model.
- Every property whose intended class is proved on the model is proved there, or restated by a decision record.
- The maintainer has accepted the set of properties.
- A decision record says whether the SD-JWT VC format is implemented, and in which phase.
- The matrix, the formal model, the properties and the test vectors name no programming language, with the exception that ADR-0011 states.
- The trial of integration has a recorded result. If it failed, a decision record says whether the implementation language stands.

## Phase 2: Standard implementation

Deliverables:

- The Holder engine and the Verifier engine, in SPARK.
- The encoding and decoding of the messages and of the mdoc structures that the supported options need.
- The test application.
- Positive and negative tests, and test vectors that do not come from the project's own engines.
- For each property proved on the model, the statement of how the code corresponds to the model, with its class.

Exit criteria:

- The test application completes a standard mdoc presentation in each flow and with each protocol in scope, under the policy `baseline`, and under the policy `strict` wherever the sources allow it.
- Where a source fixes an algorithm that the policy `strict` refuses and allows no other, the test application shows the refusal by policy: the engine discloses nothing further, and the result is distinct from that of a signature that is not valid.
- Goal G3 is met, or met in part as the trust model says. Each release names the properties that are not proved.
- Goal G4 is met.
- Every applicable requirement of the matrix links to the code and to its proof or test, as goal G1 requires.
- Every assumed contract has its row in the [trusted base register](../design/trusted-base.md).

## Phase 3: Interoperability

Deliverables:

- The adapters outside the engines that the tests need: HTTP for the flow with redirects, and a harness for the Digital Credentials API.
- The runs of the OpenID Foundation conformance suite, for both roles.
- A presentation completed by each role, in each flow and with each protocol in scope, with at least one independent implementation, or the record that none exists for that role, flow and protocol.
- The record of every divergence found, and of how it was resolved.
- The [trust model](../design/trust-model.md), brought to the state of the code.

Exit criteria:

- Goal G5 is met, or met in part as the trust model says.
- Goal G2 is met.
- No divergence is open without a record, and a divergence of substance that is open suspends the result of the role, the flow and the protocol it concerns. While it is open, the project states no result for that role, flow and protocol. A divergence of substance is one that makes a test fail or a presentation not complete, or that changes what an engine accepts or discloses.

## Phase 4: Zero-knowledge presentation

Deliverables:

- The experimental profile of zero-knowledge presentation, as a document.
- The integration of longfellow-spark behind an interface of the engines.
- The statement, in the trust model, of which properties of authentication, trust and session binding the mode preserves, and on what basis.
- The rows of the trusted base register for what the dependency assumes.

Exit criteria:

- Goal G6 is met.
- The standard presentation of phase 2 is unchanged in its proofs and its tests.

## Phase 5: Mobile integration

This phase is a direction to study. Its deliverables are revised at the end of phase 3.

Deliverables:

- A study of cross-compilation, the run-time, the foreign function interfaces, the propagation of errors, key management and the access to the cryptographic functions of the platform.
- Native libraries of the engines for ARM64.
- A trial integration on Android and on iOS.

Exit criteria:

- A trial integration completes a presentation on each platform.
- The trust model states which proved properties hold across the boundary of the integration, and which become trusted.

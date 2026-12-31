# Architecture

This document gives an overview of the units, their dependencies and the main design choices. The reasoning behind each significant decision is recorded in the [architecture decision records](adr/README.md).

## Units

| Unit | Role |
| --- | --- |
| `Symbolon` | The skeleton unit, which holds no protocol code |

## Structure and dependencies

The library depends on no crate beyond the toolchain and the SPARK library that `alire.toml` pins.

The intended structure is a hypothesis until the formal specification of phase 1 and the records that follow it. It has two engines over explicit cryptographic interfaces.

| Engine | Responsibilities |
| --- | --- |
| Holder | Receives and interprets the request. Verifies the request and its trust context. Manages the authorisation to disclose. Selects the credential. Builds the presentation. Binds the response to the transaction |
| Verifier | Builds the request. Manages the state of the transaction. Generates and manages the nonce. Receives the presentation. Verifies its cryptographic properties and its binding to the session. Evaluates the requirements and produces the result |

Transport, the user interface, the access to the storage of credentials and the functions of the operating system are outside the engines, as the [scope](../project/scope.md) says.

## Design overview

What is proved, tested and trusted is described in the [trust model](trust-model.md), and every trusted item in the [trusted base register](trusted-base.md).

| Topic | Choice | Record |
| --- | --- | --- |
| Normative baseline and flows | OpenID4VP 1.0 under HAIP 1.0, with redirects and with the Digital Credentials API, for mdoc | [ADR-0002](adr/0002-take-openid4vp-under-haip-as-the-baseline.md) |
| External references | The standards are the specification. The conformance suite, the similar library and the test framework each have a role | [ADR-0003](adr/0003-assign-roles-to-the-external-references.md) |
| Assurance | Four classes, and the object of each proof | [ADR-0004](adr/0004-classify-every-claim.md) |
| Presentation modes | Standard mdoc presentation, and zero-knowledge presentation as an experiment | [ADR-0005](adr/0005-keep-two-presentation-modes.md) |
| Second protocol on the Digital Credentials API | The retrieval of ISO/IEC TS 18013-7, Annex C, beside OpenID4VP | [ADR-0006](adr/0006-implement-annex-c-on-the-digital-credentials-api.md) |

### Toolchain

The toolchain is pinned in `alire.toml`.

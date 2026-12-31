# Symbolon

[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/cyberverso-net/symbolon/badge)](https://scorecard.dev/viewer/?uri=github.com/cyberverso-net/symbolon)

A high-assurance protocol engine for the presentation of mdoc credentials, with OpenID for Verifiable Presentations (OpenID4VP) and ISO/IEC TS 18013-7 Annex C: a Holder and a Verifier, written in Ada/SPARK. Each of its properties is stated as proved, tested or assumed.

> **Status: pre-alpha.** No release has been published. The code base is a skeleton and nothing in it is fit for production use. This README describes intent, not capability.

## Why

A verifiable presentation depends on a protocol as well as on cryptography. Its security rests on the states of the two parties, on the authorisation to disclose, and on the binding of each response to its request and session. A correct signature does not help if a transition bypasses a check.

Implementations of these protocols exist, for example [Multipaz](https://github.com/openwallet-foundation/multipaz), in Kotlin. The OpenID Foundation publishes a [conformance suite](https://openid.net/certification/conformance-testing-for-openid-for-verifiable-presentations/) that tests wallets and verifiers. A test shows the behaviour on the cases it runs. Symbolon aims to add proofs, and to state for each property what supports it.

## What Symbolon is

- A protocol engine for the presentation of mdoc credentials, with a Holder and a Verifier, in Ada/SPARK.
- Designed for two protocols: OpenID4VP and, on the Digital Credentials API, also Annex C of ISO/IEC TS 18013-7.
- Independent of the user interface and of the platform.
- Explicit about its assurance: each property is stated as proved, tested or assumed, in the [trust model](docs/design/trust-model.md).

## What Symbolon is not

- Not a wallet.
- Not a user interface.
- Not conformant or certified: it makes no such claim.
- Not for production use.

The full scope, including what is deliberately left out, is set out in [docs/project/scope.md](docs/project/scope.md).

## Documents

The full documentation index is in [docs/README.md](docs/README.md). The main entry points are:

| Document | Purpose |
| --- | --- |
| [Charter](docs/project/charter.md) | Mission, goals and guiding principles |
| [Scope](docs/project/scope.md) | What is in scope, deferred, and excluded |
| [Roadmap](docs/project/roadmap.md) | Phases, deliverables and exit criteria |
| [Architecture](docs/design/architecture.md) | Units and design overview |
| [Architecture decision records](docs/design/adr/README.md) | The reasoning behind each key decision |
| [Development process](docs/development/process.md) | How work is planned, tracked and accepted |
| [CONTRIBUTING.md](CONTRIBUTING.md) | How to contribute, including the provenance rule |
| [SECURITY.md](SECURITY.md) | How to report vulnerabilities |
| [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) | Expected behaviour and how to report conduct issues |
| [GOVERNANCE.md](GOVERNANCE.md) | How decisions are made |

## Licence

Licensed under the Apache License, Version 2.0 ([LICENSE-APACHE](LICENSE-APACHE)).

## Disclaimer

Symbolon is a personal project of its maintainer. It is independent of any employer, public institution, standards body or vendor, and none of them endorses it. It makes no claim of conformance or certification.

# Scope

This document fixes what Symbolon implements, what it defers and what it excludes. It is the reference for deciding whether a proposed feature belongs in the project. Changes to it follow the process in [GOVERNANCE.md](../../GOVERNANCE.md).

The reasons for the baseline and for the flows are in [ADR-0002](../design/adr/0002-take-openid4vp-under-haip-as-the-baseline.md), and those for the second protocol in [ADR-0006](../design/adr/0006-implement-annex-c-on-the-digital-credentials-api.md). The reasons for deferring a second credential format are in [ADR-0010](../design/adr/0010-defer-sd-jwt-vc-and-analyse-it-beside-mdoc.md). The normative analysis of phase 0 of the [roadmap](roadmap.md) fixes the exact versions, the editions and the requirements that apply.

## In scope

| Element | What Symbolon implements |
| --- | --- |
| Roles | A Holder engine and a Verifier engine |
| Protocols | OpenID for Verifiable Presentations 1.0 (OpenID4VP), as profiled by the OpenID4VC High Assurance Interoperability Profile 1.0 (HAIP). On the W3C Digital Credentials API, also the retrieval of ISO/IEC TS 18013-7, Annex C |
| Flows | For OpenID4VP: presentation with redirects, HAIP 1.0 section 5.1, and presentation with the Digital Credentials API, HAIP 1.0 section 5.2. For Annex C: the Digital Credentials API |
| Credential format | mdoc, defined in ISO/IEC 18013-5. With OpenID4VP it is presented as OpenID4VP 1.0 sets out in Appendix B.2, and with the retrieval of Annex C as that annex sets out |
| Requests | For OpenID4VP with the Digital Credentials API, the Holder accepts unsigned, signed and multi-signed requests. With redirects, requests are signed. For Annex C, the request is the device request of ISO/IEC 18013-5 |
| Responses | A response that carries a presentation is encrypted, in every flow. An error response follows the sources, which allow some to be sent without encryption. Phase 0 records each case in the requirements matrix |
| Cryptography | Explicit interfaces through which the engines use cryptographic functions, and an algorithm policy that each engine enforces, as [ADR-0009](../design/adr/0009-accept-algorithms-by-an-explicit-policy.md) sets out |
| Test application | A Holder and a Verifier that complete a presentation through the public interfaces of the engines |
| Evidence | The requirements matrix, the formal model of the two state machines, the proofs of the SPARK code and the tests |

## Deferred

| Element | Deferred to |
| --- | --- |
| Zero-knowledge presentation of properties of mdoc credentials, experimental | Phase 4, as [ADR-0005](../design/adr/0005-keep-two-presentation-modes.md) sets out |
| The IETF SD-JWT VC credential format, in the two flows of OpenID4VP | Phase 0 analyses it, and phase 1 states what it provides for each security property. Its implementation needs a decision record at the gate of phase 1, as [ADR-0010](../design/adr/0010-defer-sd-jwt-vc-and-analyse-it-beside-mdoc.md) sets out |
| Integration in mobile applications | Phase 5, as a direction to study. A trial in small closes phase 1, as [ADR-0011](../design/adr/0011-write-the-engines-in-spark.md) sets out |
| The options of OpenID4VP 1.0 and HAIP 1.0 beyond those named above | Phase 0 lists the supported options and the exclusions, each with its reason |
| The revocation of the mobile security object | HAIP 1.0 refers it to a second edition of ISO/IEC 18013-5, which it cites without a year. Deferred until that edition is published |
| A later version of HAIP | To be evaluated. Adopting it needs a decision record |
| The implementation behind the cryptographic interfaces | A decision record before phase 2 |

## Excluded

An exclusion changes only through the process in [GOVERNANCE.md](../../GOVERNANCE.md).

- Credential issuance with OpenID for Verifiable Credential Issuance (OpenID4VCI). HAIP 1.0 lets an implementation choose the flows it implements.
- Credential formats other than mdoc and IETF SD-JWT VC, among them W3C Verifiable Credentials.
- The proximity presentation of ISO/IEC 18013-5: device engagement, and device retrieval over NFC, Bluetooth Low Energy and Wi-Fi Aware. Server retrieval is excluded too.
- The profile of OpenID4VP in ISO/IEC TS 18013-7, Annex B. The baseline is OpenID4VP 1.0 under HAIP 1.0, and neither cites it.
- ISO/IEC TS 18013-7, Annex A.
- A wallet application, and a user interface for end users.
- Transport. The engines consume and produce protocol messages. HTTP, TLS, the browser and the platform interface that carry them are outside the engines.
- The storage of credentials and the custody of keys. The engines reach them through interfaces.
- Trust policy. Which issuers and which Verifiers are trusted is an input that the application supplies.

# ADR-0002: Take OpenID4VP 1.0 under HAIP 1.0 as the normative baseline

- **Status:** Accepted
- **Date:** 2026-12-30

## Context

[OpenID for Verifiable Presentations 1.0](https://openid.net/specs/openid-4-verifiable-presentations-1_0.html) (OpenID4VP) is a Final Specification of the OpenID Foundation, published on 9 July 2025. It leaves many options open. The [OpenID4VC High Assurance Interoperability Profile 1.0](https://openid.net/specs/openid4vc-high-assurance-interoperability-profile-1_0-final.html) (HAIP), Final on 24 December 2025, selects among them.

HAIP 1.0, section 3, names three flows: issuance, presentation with redirects, and presentation with the W3C Digital Credentials API. An implementation need not implement every flow, and must meet every requirement of a flow it implements.

For mdoc, OpenID4VP 1.0 defines the presentation itself, in Appendix B.2. It builds on the SessionTranscript of ISO/IEC 18013-5:2021, clause 9.1.5.1, with one handover structure for each presentation flow. Neither OpenID4VP 1.0 nor HAIP 1.0 cites ISO/IEC TS 18013-7.

The [conformance suite of the OpenID Foundation](https://openid.net/certification/conformance-testing-for-openid-for-verifiable-presentations/) accepts certifications for OpenID4VP 1.0 Final only, and support for HAIP 1.0 Final is mandatory.

## Decision

The normative baseline of Symbolon is OpenID4VP 1.0 as profiled by HAIP 1.0. Symbolon implements the Holder and the Verifier, for the mdoc credential format, in both presentation flows: with redirects and with the Digital Credentials API.

Symbolon does not implement the issuance flow, and it does not implement the proximity presentation of ISO/IEC 18013-5. ISO/IEC 18013-5 and ISO/IEC TS 18013-7 are the ISO references of the project. Symbolon does not implement the profile of OpenID4VP in Annex B of ISO/IEC TS 18013-7. [ADR-0006](0006-implement-annex-c-on-the-digital-credentials-api.md) sets what Symbolon implements of that Technical Specification. The normative analysis of phase 0 fixes the editions and the subset of requirements that apply, in a record that adds to this one.

## Alternatives considered

| Option | Advantages | Disadvantages |
| --- | --- | --- |
| OpenID4VP 1.0 without a profile | No dependence on a second document | Too many open options for a matrix of requirements, and no shared target for interoperability |
| The flow with redirects only | A smaller matrix. The flow can be driven with an HTTP adapter | It leaves out the flow that the larger part of the tests used in the [interoperability event](https://openid.net/haip-1-0-openid4vp-1-0-achieve-98-in-oidf-interop-testing/) that the OpenID Foundation reported on 26 November 2025, held on draft 05 of HAIP 1.0 |
| The flow with the Digital Credentials API only | The flow that the larger part of those tests used, and a smaller matrix | A test from end to end needs a browser and a platform, so interoperability would wait for an integration that phase 5 only studies |
| Both presentation flows | Each role meets its peers in either flow. The flow with redirects lets interoperability start before any integration with a platform | A larger matrix in phase 0, and two handover structures to specify and verify |

## Consequences

The requirements matrix covers both flows. The Holder accepts unsigned, signed and multi-signed requests in the flow with the Digital Credentials API, as HAIP 1.0, section 5.2, requires of a Wallet. A response that carries a presentation is encrypted in both flows, so encryption is part of the cryptographic interfaces from the first implementation.

The engines stay independent of the platform. OpenID4VP 1.0, Appendix A, leaves the transport of the request and of the origin to the platform, so the engines receive both as inputs. The tests of that flow need a harness outside the engines.

A later version of HAIP is adopted only by a new record.

## Verification impact

In the flow with the Digital Credentials API, the origin comes from the platform. It is trusted, with a row in the trusted base register. For signed requests, the comparison of the origin with `expected_origins` is a check of the Holder, and it can be proved.

The binding of a response to its request differs between the two flows. Both handover structures enter the security properties that phase 1 fixes.

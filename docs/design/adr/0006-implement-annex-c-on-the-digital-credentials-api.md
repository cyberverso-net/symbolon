# ADR-0006: Implement the retrieval of ISO/IEC TS 18013-7 Annex C on the Digital Credentials API

- **Status:** Accepted
- **Date:** 2026-12-31

## Context

The W3C Digital Credentials API carries more than one presentation protocol. OpenID4VP 1.0 defines one, in its Appendix A. ISO/IEC TS 18013-7:2025 defines another, in its Annex C. It uses the request and the response of ISO/IEC 18013-5, and it is identified on the API as `org-iso-mdoc`.

Browsers do not carry the same protocols. [Chrome 141](https://developer.chrome.com/blog/digital-credentials-api-shipped) states compatibility with OpenID4VP and with Annex C. The [announcement of WebKit for Safari 26](https://webkit.org/blog/17431/online-identity-verification-with-the-digital-credentials-api/) names Annex C and ISO/IEC 18013-5, and does not mention OpenID4VP.

HAIP 1.0 does not cite ISO/IEC TS 18013-7, so its profile does not cover Annex C.

## Decision

Symbolon implements the retrieval of ISO/IEC TS 18013-7, Annex C, for the Holder and for the Verifier, on the Digital Credentials API, beside OpenID4VP.

It implements the Annex C of the edition of 2025. The maintainer checked the requirements of Annex C against the published text on 2026-12-31. They enter the matrix in phase 0.

A third edition of the Technical Specification is in [committee draft](https://www.iso.org/standard/92626.html). It is adopted, when it is published, only by a new record.

Symbolon does not implement Annex A, nor Annex B, the profile of OpenID4VP.

## Alternatives considered

| Option | Advantages | Disadvantages |
| --- | --- | --- |
| OpenID4VP only on the Digital Credentials API | One protocol, one profile and one conformance suite | A Holder or a Verifier that cannot complete a presentation where the platform carries the ISO protocol only |
| Annex C after the interoperability phase | Smaller phases 0 to 2 | The state machines and the security properties of phase 1 would be fixed without it, and reopened later |
| Annex C in a separate project | The engines stay engines for OpenID4VP alone | The mdoc response, the binding to the session and their proofs would exist twice |
| The whole of ISO/IEC TS 18013-7 | Every mechanism of the Technical Specification | Two more mechanisms that the baseline does not use |

## Consequences

On the Digital Credentials API the engines speak two protocols, and the public interfaces say which one a transaction uses. The requirements matrix gains Annex C. The Holder interprets the device request of ISO/IEC 18013-5, which the OpenID4VP flows do not use.

No profile such as HAIP selects the options of Annex C. Phase 0 checks whether a conformance suite covers it. Until one does, the evidence of interoperability for this protocol is a presentation with an independent implementation.

A row of the matrix that has not been checked against the published text is marked as such, and phase 0 does not close while one remains.

## Verification impact

The origin comes from the platform in this protocol too. It is the same trusted item as in the OpenID4VP flow with the Digital Credentials API.

Annex C binds a response to its request in its own way. Phase 1 adds that binding to the security properties, beside the two of OpenID4VP.

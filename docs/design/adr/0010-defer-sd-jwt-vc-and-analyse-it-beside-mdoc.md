# ADR-0010: Defer the SD-JWT VC format, and analyse it beside mdoc in phases 0 and 1

- **Status:** Accepted
- **Date:** 2026-12-31
- **Issue:** #35

## Context

[OpenID4VP 1.0](https://openid.net/specs/openid-4-verifiable-presentations-1_0.html) defines the presentation of several credential formats. [HAIP 1.0](https://openid.net/specs/openid4vc-high-assurance-interoperability-profile-1_0-final.html) profiles two of them: mdoc, in section 5.3.1, and IETF SD-JWT VC, in sections 5.3.2 and 6.1. The [scope](../../project/scope.md) excluded every format other than mdoc.

The two flows of OpenID4VP, and the general structure of the request, the query and the response, are the same for the two formats. Each format has its own rules for the paths and the parameters of the query, and its own form of presentation. The main differences are three: the structure of the credential, the way a Holder discloses some claims and not others, and the proof that the Holder possesses a key. Some of the security properties that the [charter](../../project/charter.md) names as candidates depend on these differences, such as the binding of a presentation to its request. Others, such as the rejection of an invalid request, can be stated without a format.

HAIP 1.0 cites [RFC 9901](https://www.rfc-editor.org/info/rfc9901), of November 2025, for selective disclosure, and [revision 13](https://datatracker.ietf.org/doc/html/draft-ietf-oauth-sd-jwt-vc-13) of the SD-JWT VC draft, of 6 November 2025. The [draft](https://datatracker.ietf.org/doc/draft-ietf-oauth-sd-jwt-vc/) has advanced since: on 31 December 2026 it is at revision 28, with the RFC Editor. For the status of a credential HAIP 1.0 cites [revision 14](https://datatracker.ietf.org/doc/html/draft-ietf-oauth-status-list-14) of the Token Status List draft, of 10 December 2025. That draft has since been published as [RFC 10100](https://www.rfc-editor.org/info/rfc10100), of December 2026. The retrieval of ISO/IEC TS 18013-7, Annex C, carries mdoc only.

## Decision

IETF SD-JWT VC moves from the exclusions of the scope to its deferred elements, for the two flows of OpenID4VP.

Phase 0 analyses the format. The requirements matrix takes RFC 9901, the SD-JWT VC draft in the revision that HAIP 1.0 cites, Appendix B.3 of OpenID4VP 1.0, and sections 5.3.2 and 6.1 of HAIP 1.0. While the format is deferred, a row that would concern the engines has the status `excluded`, with this record as its reason.

Phase 1 states each security property without reference to a credential format where the property allows it, and says what mdoc and SD-JWT VC each provide for it.

Phase 2 implements mdoc only. At the gate of phase 1, a decision record says whether SD-JWT VC is implemented, and in which phase.

ADR-0002 is unchanged: the engines implement the mdoc format. The retrieval of Annex C and the zero-knowledge mode of [ADR-0005](0005-keep-two-presentation-modes.md) concern mdoc only.

## Alternatives considered

| Option | Advantages | Disadvantages |
| --- | --- | --- |
| Implement both formats from phase 2 | The engines serve both formats of the profile at the first release | More code and more proofs before the first release, on a draft that is not yet published as an RFC, and that has advanced past the revision that HAIP 1.0 cites |
| Keep the format excluded | Nothing to analyse | The properties and the structure of the engines form around one format, and adding the second later costs more |
| Defer the format, analyse it now, and state the properties for both formats | The properties are stated once for both formats, and the later decision has its data | Phase 0 grows by three stories, and phase 1 by a second format in the statement of the properties |

## Consequences

Phase 0 has two more matrix files and more rows in the files of OpenID4VP 1.0 and of HAIP 1.0. The analysis follows the revision of the draft that HAIP 1.0 cites, and an open point records that a later text exists.

The Token Status List is not analysed as a source of its own. The rows that refer to it are classified, and the later decision takes it up.

The description of the project does not change: the engines present mdoc credentials.

## Verification impact

Nothing is proved or tested for SD-JWT VC while the format is deferred. A property of phase 1 that is stated without reference to a format is claimed for mdoc only, at the class it reaches. What the second format provides for it is stated, and is neither proved nor tested.

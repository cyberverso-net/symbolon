# ADR-0008: Read each source with the versions it cites, and fix those versions

- **Status:** Accepted
- **Date:** 2027-01-01
- **Issue:** #27

## Context

[ADR-0002](0002-take-openid4vp-under-haip-as-the-baseline.md) fixes OpenID4VP 1.0 and HAIP 1.0, and leaves the other versions and editions to this record. The sources cite texts that have since been replaced, republished or revised. A requirement of the matrix must refer to one known text.

- **The W3C Digital Credentials API.** OpenID4VP 1.0, section 16, cites the [draft of 1 July 2025](https://www.w3.org/TR/2025/WD-digital-credentials-20250701/) as a normative reference. HAIP 1.0, section 13, cites the [draft of 8 December 2025](https://www.w3.org/TR/2025/WD-digital-credentials-20251208/) as an informative one. The latest published is the [draft of 4 December 2026](https://www.w3.org/TR/2026/WD-digital-credentials-20261204/). All three are Working Drafts.
- **COSE.** ISO/IEC 18013-5:2021, clause 2, cites [RFC 8152](https://www.rfc-editor.org/info/rfc8152). [RFC 9052](https://www.rfc-editor.org/info/rfc9052) and [RFC 9053](https://www.rfc-editor.org/info/rfc9053) obsolete it.
- **CBOR.** The same clause cites [RFC 7049](https://www.rfc-editor.org/info/rfc7049). [RFC 8949](https://www.rfc-editor.org/info/rfc8949) obsoletes it, and OpenID4VP 1.0, section 17, cites RFC 8949.
- **ISO editions.** HAIP 1.0, section 12, cites a second edition of ISO/IEC 18013-5 without a year. It is a [draft International Standard](https://www.iso.org/standard/91081.html). A third edition of ISO/IEC TS 18013-7 is in [committee draft](https://www.iso.org/standard/92626.html).
- **ISO/IEC TS 23220-2 and ISO/IEC TS 23220-4.** OpenID4VP 1.0, section 17, cites both as informative references.

OpenID4VP 1.0, section 13.4, says which version to follow for five drafts that it names, the SD-JWT VC draft among them. If a later version brings a breaking change, an implementation keeps to the version cited, unless a profile or a new version of the specification updates it. The draft of the Digital Credentials API is not one of the five.

### What differs in COSE

The engines use three structures of COSE in the mdoc: `COSE_Sign1`, `COSE_Mac0` and `COSE_Key`. Between RFC 8152 and the two texts that obsolete it:

| Point | RFC 8152 | RFC 9052 and RFC 9053 | Effect on the engines |
| --- | --- | --- | --- |
| The bytes that are signed or authenticated | `Sig_structure` and `MAC_structure`, sections 4.4 and 6.3 | The same fields, in the same order, with the same context strings for the two structures in use | None |
| The encoding of those bytes | Canonical CBOR of RFC 7049, with definite and shortest lengths, section 14 | Definite and shortest lengths, RFC 9052, section 9 | None |
| A parameter present in both headers | Rejection is recommended. Otherwise the protected header comes first, section 3 | The same, said more clearly, RFC 9052, section 3 | None |
| The pairing of the key with the signer | The application may check it, section 4.4 | The application checks it, RFC 9052, section 4.4 | The Verifier checks it in any case, as ISO/IEC 18013-5:2021, clause 9.3.1, requires |
| The public key of type OKP | An x-coordinate in little-endian form, section 13.2 | The public key as its algorithm defines it, RFC 9053, section 7.2 | It matters for Ed25519 and Ed448. Their public key, in RFC 8032, is the y-coordinate, with the sign bit of x in its last octet |
| Countersignatures | Defined, section 4.5 | Moved to [RFC 9338](https://www.rfc-editor.org/info/rfc9338) | None. The engines do not use them |
| The identifiers `ES256`, `ES384`, `ES512` and `EdDSA` | Defined, section 8 | Defined in RFC 9053, section 2, and deprecated by [RFC 9864](https://www.rfc-editor.org/info/rfc9864), which updates it | ISO/IEC 18013-5:2021, clause 9.1.2.4, requires them |

### What differs in CBOR

RFC 8949, Appendix G, says that it keeps full compatibility with the format of RFC 7049 and makes no new version of it. Two changes concern the rules that ISO/IEC 18013-5:2021 takes from RFC 7049:

- RFC 8949, section 4.2, replaces the canonical form of RFC 7049, section 3.9, with a deterministic encoding that sorts the keys of a map in another order. ISO/IEC 18013-5:2021, clause 8.1, does not ask for sorted keys, so the change has no effect.
- RFC 8949 says more exactly which data are well-formed and which are valid. ISO/IEC 18013-5:2021, clause 8.1, forbids a repeated key in a map, whichever text is read.

## Decision

**One rule.** Each source is read with the texts that it cites, in the version that it cites. The project extends to every reference what OpenID4VP 1.0 says of its five drafts. An RFC is fixed by its number, and is read with the errata that were verified on the date of this record. A text that replaces or updates a cited one is not in use until a decision record adopts it. Its publication alone changes no requirement. This record adopts one such text, RFC 9864, and one point of another, RFC 9053, section 7.2, as said below. Where HAIP 1.0 and OpenID4VP 1.0 cite different versions of one text, the version of HAIP 1.0 is followed, because it is the profile. Where a source cites a text without a version, the one in use is the edition in force on 1 January 2027, or the state of a living text on that day. The rule is for the texts that the four sources below cite. Those texts cite others in turn, and do not replace a text that this record assigns.

**The sources.** These are the versions and editions in use:

| Source | Version or edition | Cited by | Address |
| --- | --- | --- | --- |
| OpenID4VP | 1.0, Final, 9 July 2025, with no errata | HAIP 1.0, section 12 | [openid-4-verifiable-presentations-1_0-final](https://openid.net/specs/openid-4-verifiable-presentations-1_0-final.html) |
| HAIP | 1.0, Final, 24 December 2025, with no errata | The project, in ADR-0002 | [openid4vc-high-assurance-interoperability-profile-1_0-final](https://openid.net/specs/openid4vc-high-assurance-interoperability-profile-1_0-final.html) |
| ISO/IEC 18013-5 | First edition, 2021 | OpenID4VP 1.0, section 17, HAIP 1.0, section 12, and ISO/IEC TS 18013-7:2025, without a year | [ISO 69084](https://www.iso.org/standard/69084.html) |
| ISO/IEC TS 18013-7 | Second edition, 2025, for its Annex C | The project, in [ADR-0006](0006-implement-annex-c-on-the-digital-credentials-api.md) | [ISO 91154](https://www.iso.org/standard/91154.html) |

The address of each OpenID text is the one that keeps the text as approved. Section 1.2 of each says so, and that errata would appear at the address without `-final`. Today the two addresses of HAIP 1.0 hold the same text. Those of OpenID4VP 1.0 differ in one reference, to a draft of OpenID4VCI, which the project does not use. Errata are adopted by a record. The second edition of ISO/IEC 18013-5 and the third edition of ISO/IEC TS 18013-7 are not in use until they are published and a record adopts them.

**The Digital Credentials API.** The engines follow the draft of 8 December 2025, which HAIP 1.0 cites. What they take from it is small: a request and a response each have a protocol identifier and a data object. The draft of 1 July 2025 says the same on both. Neither lists an identifier: the identifiers come from OpenID4VP 1.0, Appendix A.1, and from Annex C.

An adapter outside the engines has to work with the browsers of its day, so it follows a version of its own. That version is today the draft of 4 December 2026. It lists the four identifiers in use. It also has the browser refuse an OpenID4VP request that does not ask for an encrypted response, and a response of the wrong form, in sections 6.5 and 6.6. The pull request that writes or updates an adapter names the version that it follows, and needs no new record.

**COSE.** The engines follow RFC 8152 for the structures of ISO/IEC 18013-5:2021, and for those that Annex C of ISO/IEC TS 18013-7:2025 builds on them. ISO/IEC TS 18013-7:2025 lists RFC 8152 in its bibliography only, so for it the reference is informative. In one point the text of RFC 8152 is not followed: a public key of type OKP is read as RFC 9053, section 7.2, says, because RFC 8152 names the wrong coordinate for Ed25519 and Ed448. The identifiers of algorithms are those that each source names. RFC 9864 deprecates `ES256`, `ES384`, `ES512` and `EdDSA` in COSE, and that changes no requirement of ISO/IEC 18013-5:2021. HAIP 1.0, section 7, also admits the identifier -9 beside -7.

**Identifiers that name their curve.** OpenID4VP 1.0, section 16, cites the draft on fully-specified algorithms in its [revision 13](https://datatracker.ietf.org/doc/html/draft-ietf-jose-fully-specified-algorithms-13), which has since been published as RFC 9864. The project follows RFC 9864 for the identifiers that it defines, and for the algorithm and the curve that each one names. For the engines, the two texts compare as follows:

| Point | Revision 13 | RFC 9864 |
| --- | --- | --- |
| The pairs of an algorithm and a curve that the identifiers name | Sections 2.1 and 2.2 | The same |
| The values for P-256, P-384, P-521, Ed25519 and Ed448 | Requested: -9, -51, -52, -19 and -53 | Assigned: the same |
| The values for the four Brainpool curves | Requested twice, and not the same: -265 to -268 in section 2.1, -261 to -264 in section 4.2.1 | Assigned: -265 to -268. The registry gives the others to algorithms that are not signatures |
| `ES256`, `ES384`, `ES512` and `EdDSA` in COSE | Deprecated | The same |

The rules of matching are in OpenID4VP 1.0, Appendix B.2.2, and not in either text. One of them compares an algorithm and a curve with those that an identifier names, so it uses the pairs and the values above. The others use neither text. Nothing differs for the rules, except that the draft does not settle which values stand for the Brainpool curves. OpenID4VP 1.0, section 13.4, keeps to the draft if the final text brings a breaking change, and this one brings none.

**CBOR.** The engines follow RFC 7049 for the structures of ISO/IEC 18013-5:2021 and of Annex C, and RFC 8949 for what OpenID4VP 1.0 defines. ISO/IEC TS 18013-7:2025 cites no text of CBOR, so Annex C goes with the text of ISO/IEC 18013-5:2021, whose structures it carries. The two describe one format, so the engines have one encoder and one decoder.

**ISO/IEC TS 23220-2 and ISO/IEC TS 23220-4.** They do not apply. OpenID4VP 1.0, Appendix B.2, says that the core structures of the mdoc are shared between them and ISO/IEC 18013-5:2021, and Appendix B.2.5 takes the device response from either. The engines take it from ISO/IEC 18013-5:2021. OpenID4VP 1.0 cites the edition of 2024 of the first and a committee draft of the second. In April 2026 ISO published [ISO/IEC TS 23220-2:2026](https://www.iso.org/standard/91155.html), a second edition, and [ISO/IEC TS 23220-4:2026](https://www.iso.org/standard/86785.html), a first.

**The texts behind the sources.** These are the cited texts that the analysis is known to need for the format and the flows in scope:

| Text | Version in use | Cited by |
| --- | --- | --- |
| JWS, JWE, JWK, JWA and JWT | RFC 7515, RFC 7516, RFC 7517, RFC 7518 and RFC 7519 | OpenID4VP 1.0. HAIP 1.0 cites the first four |
| JWK thumbprint | RFC 7638 | OpenID4VP 1.0 |
| OAuth 2.0 and its signed requests | RFC 6749 and RFC 9101 | OpenID4VP 1.0. HAIP 1.0 cites RFC 9101 |
| Metadata of the Verifier, with its encryption keys | RFC 7591 | OpenID4VP 1.0 |
| Response types and response modes | OAuth 2.0 Multiple Response Type Encoding Practices, 25 February 2014 | OpenID4VP 1.0 |
| Identifiers of algorithms that name their curve | RFC 9864, the published form of the draft that the source cites | OpenID4VP 1.0 |
| URI | RFC 3986 | OpenID4VP 1.0 |
| Certificates | RFC 5280 | OpenID4VP 1.0 and ISO/IEC 18013-5:2021 |
| Certificates in COSE | [RFC 9360](https://www.rfc-editor.org/info/rfc9360), the published form of a text that the source cites without a number | ISO/IEC 18013-5:2021 |
| COSE | RFC 8152 | ISO/IEC 18013-5:2021, and ISO/IEC TS 18013-7:2025 in its bibliography |
| CBOR | RFC 7049 | ISO/IEC 18013-5:2021. Also used for Annex C |
| CBOR | RFC 8949 | OpenID4VP 1.0 |
| CDDL | RFC 8610 | OpenID4VP 1.0 and ISO/IEC 18013-5:2021 |
| Dates in CBOR | RFC 3339 and RFC 8943 | ISO/IEC 18013-5:2021 |
| Key derivation for the device MAC | RFC 5869, and BSI TR-03111, version 2.10 | ISO/IEC 18013-5:2021 |
| Hash functions of the mobile security object | [ISO/IEC 10118-3:2018](https://www.iso.org/standard/67116.html), the edition in force of a text that the source cites without a year | ISO/IEC 18013-5:2021, clause 9.1.2.5 |
| Curves and signatures | FIPS 186-4, RFC 5639, RFC 7748 and RFC 8032 | ISO/IEC 18013-5:2021 |
| Hybrid public key encryption | RFC 9180 | ISO/IEC TS 18013-7:2025, clause 2, for its Annex C |
| The serialised form of an origin | The HTML Standard, a living text, in its [snapshot](https://html.spec.whatwg.org/commit-snapshots/09c765153e099e156b66be085419cfd3e2afc6fa/) of 1 January 2027 | ISO/IEC TS 18013-7:2025, in the text of clause C.5 and not in its lists of references |
| Digital Credentials API | The draft of 8 December 2025 | HAIP 1.0 |
| Registries of IANA | As they stand on 1 January 2027. The status that a registry gives an identifier changes no requirement | OpenID4VP 1.0 and ISO/IEC 18013-5:2021 |

FIPS 186-5 replaced FIPS 186-4 on 3 February 2023, and FIPS 186-4 was [withdrawn](https://csrc.nist.gov/pubs/fips/186-4/final) a year later. ISO/IEC 18013-5:2021 takes from it the curves P-256, P-384 and P-521.

Every other reference of the sources follows the same rule, if the analysis of phase 0 finds that an option in scope needs it. The references used only by what the [scope](../../project/scope.md) excludes, such as issuance, transport and proximity, are not in use.

**The deferred format.** The analysis of IETF SD-JWT VC, which [ADR-0010](0010-defer-sd-jwt-vc-and-analyse-it-beside-mdoc.md) plans, follows the texts that HAIP 1.0, section 12, cites. A later text is not in use until a record adopts it.

| Text in use | State at the IETF on 1 January 2027 |
| --- | --- |
| [RFC 9901](https://www.rfc-editor.org/info/rfc9901), November 2025 | Proposed Standard, not updated |
| [Revision 13](https://datatracker.ietf.org/doc/html/draft-ietf-oauth-sd-jwt-vc-13) of the SD-JWT VC draft, 6 November 2025 | The [draft](https://datatracker.ietf.org/doc/draft-ietf-oauth-sd-jwt-vc/) is at revision 28, with the RFC Editor |
| [Revision 14](https://datatracker.ietf.org/doc/html/draft-ietf-oauth-status-list-14) of the Token Status List draft, 10 December 2025 | Published as [RFC 10100](https://www.rfc-editor.org/info/rfc10100), December 2026, a Proposed Standard |

## Alternatives considered

For the rule as a whole, and for COSE and CBOR with it:

| Option | Advantages | Disadvantages |
| --- | --- | --- |
| The version that the source cites | Each requirement keeps one text. One rule answers almost every case, and it agrees with OpenID4VP 1.0, section 13.4 | Some of the texts are obsolete, and one point of RFC 8152 has to be read with its successor |
| The latest text that replaces it | The texts are clearer and maintained | The source did not review the change. RFC 9053 comes with the deprecation of the algorithm identifiers that ISO/IEC 18013-5:2021 requires. A new publication could change a requirement with no decision |
| The latest text for COSE and CBOR only, the cited one elsewhere | The engines gain the clearer wording where the bytes are the same | Two rules, and the matrix would map the sections of one text to those of another |

For the identifiers that name their curve:

| Option | Advantages | Disadvantages |
| --- | --- | --- |
| Revision 13 of the draft | OpenID4VP 1.0 cites it, and the rule stands with no exception | Its values are requests, and it has two sets of them for the Brainpool curves |
| RFC 9864 | Its values are assigned, and agree with the registry | It is an exception to the rule |

For the Digital Credentials API:

| Option | Advantages | Disadvantages |
| --- | --- | --- |
| The draft of 1 July 2025 | OpenID4VP 1.0 cites it, as a normative reference | The profile that the project follows cites a later one |
| The draft of 8 December 2025 | The profile cites it, and it agrees with the first on what the engines need | HAIP 1.0 cites it as an informative reference, and it lists no protocol identifier |
| The draft of 4 December 2026 | It lists the identifiers, and it says how a browser checks a request and a response | No source cites it, and it is replaced often: W3C published more than fifty drafts in 2026 |

## Consequences

Every row of the matrix refers to a text in this record. An analysis that finds a later text worth following records an open point, and a record decides it.

A later edition or version enters by a new record: among them the second edition of ISO/IEC 18013-5, which brings the revocation that the scope defers, errata of the OpenID texts, and a later HAIP.

ISO/IEC TS 18013-7:2025 cites ISO/IEC 18013-5 without a year, and its clause 2 gives such a reference the latest edition. The project reads the reference as the edition of 2021 until a record adopts another.

Support for Ed25519 and Ed448 stays with the list of supported options, as [ADR-0009](0009-accept-algorithms-by-an-explicit-policy.md) says. This record does not decide it.

## Verification impact

The proofs and the tests refer to the texts of this record. That these are the right texts is part of the reading of the standards, which row I1 of the [trusted base register](../trusted-base.md) holds as trusted.

No property depends on the version of the Digital Credentials API: the origin and the data that an adapter passes are inputs of the engines.

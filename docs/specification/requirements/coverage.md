# Coverage of the sources

This document gives the number of rows that the [requirements matrix](../README.md) has for each subsection of a source, or the reason it has none. It is for reviewers who check that no part of a source was passed over. [Coverage](../README.md#coverage) describes the columns.

## OpenID4VP 1.0

| Section | Rows | State | Note |
| --- | --- | --- | --- |
| 1 | 0 | complete | An introduction. It makes Appendix A self-contained for the Digital Credentials API, except where that appendix refers to other sections. Appendix A.2 refers to section 5, and the flow of the rows of section 5 rests on this |
| 1.1 | 0 | complete | A list of authors |
| 1.2 | 0 | complete | The addresses of the revisions of the text |
| 1.3 | 0 | complete | How to read the keywords. The [matrix format](../README.md#level) applies it |
| 2 | 2 | complete | The other terms set nothing that the engines depend on beyond what later sections require |
| 3 | 0 | complete | An overview, with no requirement on the two roles |
| 3.1 | 0 | complete | The description of a flow. Later sections hold its requirements |
| 3.2 | 0 | complete | The description of a flow. Later sections hold its requirements |
| 4 | 0 | complete | A list of what the specification adds to OAuth 2.0. Later sections hold the requirements |
| 5 | 12 | complete | Only the text that comes before section 5.1 |
| 5.1 | 40 | complete | The rows of section 8.5 give the errors for some values that are not valid |
| 5.2 | 13 | complete | VP-8.5-02 gives the error for a `scope` that is not valid |
| 5.3 | 5 | complete | |
| 5.4 | 1 | complete | The examples of the three ways to send a request, and of a request to the Request URI, are candidate vectors for phase 2. The Request Object passed by value is signed with the prefix `redirect_uri`, which section 5.9.3 does not allow, and its `redirect_uri` is malformed, so it serves only as a negative vector or once corrected |
| 5.5 | 4 | complete | |
| 5.6 | 5 | complete | |
| 5.7 | 1 | complete | |
| 5.8 | 2 | complete | |
| 5.9 | 1 | complete | |
| 5.9.1 | 7 | complete | |
| 5.9.2 | 4 | complete | HAIP 1.0, section 5, requires the prefix `x509_hash` for signed requests. Support for Verifiers registered in advance is an option, and VP-5.9.2-02 stays `applicable` until the supported options are chosen |
| 5.9.3 | 41 | complete | VP-8.5-05 and VP-8.5-06 give the error for a prefix that is not supported, or whose requirements are not met. HAIP 1.0, section 5, adds conditions on the certificates of `x5c`. Their rows come with the analysis of that section |
| 5.10 | 14 | complete | |
| 5.10.1 | 11 | complete | |
| 5.10.2 | 1 | complete | |
| 5.11 | 2 | complete | |
| 5.11.1 | 2 | complete | |
| 6 | 4 | complete | Section 5 requires the Holder to evaluate the query, and VP-5-09 is the row for it |
| 6.1 | 20 | complete | |
| 6.1.1 | 4 | complete | |
| 6.1.1.1 | 3 | complete | |
| 6.1.1.2 | 2 | complete | |
| 6.1.1.3 | 2 | complete | |
| 6.2 | 6 | complete | |
| 6.3 | 10 | complete | |
| 6.4 | 2 | complete | |
| 6.4.1 | 16 | complete | |
| 6.4.2 | 5 | complete | Section 8.1 says how the response shows a credential that is not returned, and section 8.5 gives the errors. For a request in which every set is optional and the Holder returns none, see [OP-20](../open-points.md#op-20-what-the-holder-returns-when-every-set-is-optional-and-it-returns-none) |
| 6.4.3 | 1 | complete | |
| 7 | 1 | complete | |
| 7.1 | 2 | complete | |
| 7.1.1 | 7 | complete | |
| 7.2 | 1 | complete | |
| 7.2.1 | 4 | complete | |
| 7.3 | 0 | complete | Examples of pointers into a JSON-based credential, a kind of format that the project does not implement now |
| 7.4 | 0 | complete | An example of a query for IETF SD-JWT VC. It is a candidate vector for phase 2, for the reading of a query |
| 8 | 4 | complete | The section leaves the behaviour unspecified for every other Response Type |
| 8.1 | 7 | complete | |
| 8.1.1 | 0 | complete | Examples with IETF SD-JWT VC. They are shortened, and are candidate vectors for phase 2, for the structure of `vp_token`, only once completed |
| 8.2 | 25 | complete | The permission for other parameters in the answer of the Response URI, and the rule to ignore those not recognised, are each stated twice and have one row each |
| 8.3 | 11 | complete | The example is a candidate vector for phase 2. It has the keys, the encrypted response, the private key for it, and the decoded header and payload. It serves for the decryption only: the key in its `vp_token` is not the `id` of the query |
| 8.3.1 | 4 | complete | |
| 8.4 | 2 | complete | The rows of section 5.1 have the structure of `transaction_data`. The rules for mdoc are in Appendix B.2.1 |
| 8.5 | 21 | complete | The section says which error stands for which case, and sets no limit on what an error discloses. Sections 15.4.1 and 15.9 do. Section 15.1 recommends the consent of the user before any error, and section 15.9.2 recommends when to send none on the Digital Credentials API |
| 8.6 | 10 | complete | Section 14.1.2 requires more when a nonce is wrong: the Verifier rejects the whole response (VP-14.1.2-06) |
| 9 | 1 | complete | The ways to invoke the Holder belong to the transport and the platform. Appendix A describes the Digital Credentials API |
| 10 | 0 | complete | An introduction to section 10.1 |
| 10.1 | 6 | complete | |
| 10.2 | 1 | complete | |
| 11 | 1 | complete | |
| 11.1 | 3 | complete | |
| 12 | 20 | complete | |
| 13 | 0 | complete | A heading with no text of its own |
| 13.1 | 0 | complete | An introduction to sections 13.1.1 and 13.1.2 |
| 13.1.1 | 0 | complete | A list of profiles. HAIP 1.0, the baseline, is one of them |
| 13.1.2 | 0 | complete | An example of a static set of metadata. VP-5.8-02 is the row on Static Discovery |
| 13.2 | 0 | complete | It says what the specification does not support. No engine depends on it |
| 13.3 | 1 | complete | A design that the specification gives as one possible, and that it leaves to the Verifier. Its steps that come from a requirement have their rows in sections 5.2, 8.2, 14.2, 14.3.2 and 14.3.3. The one row is on the end of the transaction |
| 13.4 | 1 | complete | |
| 14 | 0 | complete | A heading with no text of its own. Appendix A.5 says which of its subsections apply on the Digital Credentials API |
| 14.1 | 0 | complete | It says what the attack is. The controls are in section 14.1.2 |
| 14.1.1 | 1 | complete | |
| 14.1.2 | 6 | complete | |
| 14.2 | 3 | complete | |
| 14.3 | 0 | complete | A heading with no text of its own |
| 14.3.1 | 3 | complete | |
| 14.3.2 | 1 | complete | |
| 14.3.3 | 1 | complete | |
| 14.4 | 2 | complete | |
| 14.5 | 1 | complete | |
| 14.6 | 2 | complete | |
| 14.7 | 0 | complete | It says that a complete and correct implementation matters, and names the conformance tests of the OpenID Foundation, without a level |
| 14.8 | 1 | complete | |
| 14.9 | 2 | complete | |
| 15 | 0 | complete | An introduction to its subsections. For the Digital Credentials API, Appendix A.6 names sections 15.4 and 15.10, Appendix A.5 names section 15.4.1, and Appendix A.4 refers to section 15.9.2. The rows of the others keep the flow `all` where their text is not limited to a flow. Appendix A.6 does not say that its list is complete, and leaves out section 15.9.2, which concerns that API only |
| 15.1 | 2 | complete | |
| 15.2 | 1 | complete | |
| 15.3 | 2 | complete | |
| 15.4 | 0 | complete | It describes selective disclosure and sets no rule. VP-6.4-01 is the row on what the Holder does not disclose |
| 15.4.1 | 4 | complete | |
| 15.4.2 | 1 | complete | |
| 15.5 | 1 | complete | |
| 15.6 | 3 | complete | |
| 15.7 | 1 | complete | |
| 15.8 | 2 | complete | |
| 15.8.1 | 2 | complete | |
| 15.8.2 | 2 | complete | |
| 15.9 | 1 | complete | |
| 15.9.1 | 1 | complete | |
| 15.9.2 | 4 | complete | |
| 15.10 | 2 | complete | |
| 16 | 0 | not-concerned | A list of references, with no requirement on the two roles |
| 17 | 0 | not-concerned | A list of references, with no requirement on the two roles |
| A | 2 | complete | An introduction. The W3C Digital Credentials API, in the versions of ADR-0008, gives the interface of the platform, which is outside the engines |
| A.1 | 6 | complete | |
| A.2 | 19 | complete | The transport of the request and of the Origin belongs to the platform. VP-A-02 has the Origin as an input. The parameters of the flow with redirects have no row each: VP-A.2-02 has those supported, and VP-A.2-18 what the Holder does with the others. The example is not complete: it is a candidate vector for phase 2 only once completed |
| A.3 | 0 | complete | An introduction to its subsections. HAIP 1.0, section 5.2, says which of the three forms each role supports |
| A.3.1 | 1 | complete | The section calls `request` the member of the API that takes the parameters. The three dated drafts of the W3C text that ADR-0008 names call it `data`. The application fills it |
| A.3.2 | 6 | complete | |
| A.3.2.1 | 2 | complete | The examples are not complete: they are candidate vectors for phase 2 only once completed. The Request Object has no `aud`: see [OP-05](../open-points.md#op-05-which-value-of-aud-the-holder-accepts) |
| A.3.2.2 | 4 | complete | The examples are not complete: they are candidate vectors for phase 2 only once completed. The decoded protected header has no `typ`: see [OP-26](../open-points.md#op-26-how-the-holder-validates-a-multi-signed-request) |
| A.4 | 6 | complete | The API takes a protocol error as a fulfilled request, and not as a failure of the call. The application tells the platform. Section 15.9.2 has the rows on the disclosure of an error |
| A.5 | 1 | complete | A list of the considerations of section 14 that apply, and of section 15.4.1. Their rows are in those sections, with the flow `all`. The row is on the one change that the list makes. VP-14.8-01 has the limit to signed requests |
| A.6 | 0 | complete | A list with sections 15.4 and 15.10, whose rows have the flow `all` |
| B | 0 | partial | Not analysed yet |
| B.1 | 0 | partial | Not analysed yet |
| B.1.1 | 0 | partial | Not analysed yet |
| B.1.2 | 0 | partial | Not analysed yet |
| B.1.3 | 0 | partial | Not analysed yet |
| B.1.3.1 | 0 | partial | Not analysed yet |
| B.1.3.1.1 | 0 | partial | Not analysed yet |
| B.1.3.1.2 | 0 | partial | Not analysed yet |
| B.1.3.1.3 | 0 | partial | Not analysed yet |
| B.1.3.1.4 | 0 | partial | Not analysed yet |
| B.1.3.1.5 | 0 | partial | Not analysed yet |
| B.1.3.2 | 0 | partial | Not analysed yet |
| B.1.3.2.1 | 0 | partial | Not analysed yet |
| B.1.3.2.2 | 0 | partial | Not analysed yet |
| B.1.3.2.3 | 0 | partial | Not analysed yet |
| B.1.3.2.4 | 0 | partial | Not analysed yet |
| B.1.3.2.5 | 0 | partial | Not analysed yet |
| B.2 | 0 | partial | Not analysed yet |
| B.2.1 | 0 | partial | Not analysed yet |
| B.2.2 | 0 | partial | Not analysed yet |
| B.2.3 | 0 | partial | Not analysed yet |
| B.2.4 | 0 | partial | Not analysed yet |
| B.2.5 | 0 | partial | Not analysed yet |
| B.2.6 | 0 | partial | Not analysed yet |
| B.2.6.1 | 0 | partial | Not analysed yet |
| B.2.6.2 | 0 | partial | Not analysed yet |
| B.3 | 0 | partial | Not analysed yet |
| B.3.1 | 0 | partial | Not analysed yet |
| B.3.2 | 0 | partial | Not analysed yet |
| B.3.3 | 0 | partial | Not analysed yet |
| B.3.3.1 | 0 | partial | Not analysed yet |
| B.3.4 | 0 | partial | Not analysed yet |
| B.3.5 | 0 | partial | Not analysed yet |
| B.3.6 | 0 | partial | Not analysed yet |
| B.3.7 | 0 | partial | Not analysed yet |
| B.3.7.1 | 0 | partial | Not analysed yet |
| B.3.7.2 | 0 | partial | Not analysed yet |
| B.3.7.2.1 | 0 | partial | Not analysed yet |
| B.3.7.2.2 | 0 | partial | Not analysed yet |
| B.3.7.3 | 0 | partial | Not analysed yet |
| C | 0 | partial | Not analysed yet |
| C.1 | 0 | partial | Not analysed yet |
| C.2 | 0 | partial | Not analysed yet |
| D | 0 | complete | Examples of queries. They are candidate vectors for phase 2: two ask only for mdoc, one for mdoc and IETF SD-JWT VC, and three only for IETF SD-JWT VC. Those with IETF SD-JWT VC serve to test how a query is read, and that a Holder with only mdoc returns no credential. In the example with `claim_sets`, the order of the combinations is the reverse of the preference that its introduction states |
| E | 0 | partial | Not analysed yet |
| E.1 | 0 | partial | Not analysed yet |
| E.1.1 | 0 | partial | Not analysed yet |
| E.1.2 | 0 | partial | Not analysed yet |
| E.2 | 0 | partial | Not analysed yet |
| E.2.1 | 0 | partial | Not analysed yet |
| E.2.2 | 0 | partial | Not analysed yet |
| E.2.3 | 0 | partial | Not analysed yet |
| E.2.4 | 0 | partial | Not analysed yet |
| E.2.5 | 0 | partial | Not analysed yet |
| E.2.6 | 0 | partial | Not analysed yet |
| E.2.7 | 0 | partial | Not analysed yet |
| E.2.8 | 0 | partial | Not analysed yet |
| E.2.9 | 0 | partial | Not analysed yet |
| E.3 | 0 | partial | Not analysed yet |
| E.3.1 | 0 | partial | Not analysed yet |
| E.3.2 | 0 | partial | Not analysed yet |
| E.3.3 | 0 | partial | Not analysed yet |
| E.4 | 0 | partial | Not analysed yet |
| E.4.1 | 0 | partial | Not analysed yet |
| E.5 | 0 | partial | Not analysed yet |
| E.5.1 | 0 | partial | Not analysed yet |
| E.5.2 | 0 | partial | Not analysed yet |
| E.6 | 0 | partial | Not analysed yet |
| E.6.1 | 0 | partial | Not analysed yet |
| E.7 | 0 | partial | Not analysed yet |
| E.7.1 | 0 | partial | Not analysed yet |
| E.7.2 | 0 | partial | Not analysed yet |
| E.8 | 0 | partial | Not analysed yet |
| E.8.1 | 0 | partial | Not analysed yet |
| E.9 | 0 | partial | Not analysed yet |
| F | 0 | not-concerned | Acknowledgements, with no requirement on the two roles |
| G | 0 | not-concerned | Notices on copyright and licence, with no requirement on the two roles |

## ISO/IEC 18013-5:2021

| Section | Rows | State | Note |
| --- | --- | --- | --- |
| 1 | 0 | complete | The scope of the standard |
| 2 | 0 | complete | A list of references. ADR-0008 sets the version of each one that the engines follow |
| 3 | 0 | complete | Definitions, with no requirement. Its numbered entries are terms and not clauses, and the index leaves them out |
| 4 | 0 | complete | A list of abbreviations |
| 5 | 0 | complete | It defines conformance, by reference to the other clauses. Symbolon makes no claim of conformance from it alone |
| 6 | 0 | complete | A heading with no requirement of its own |
| 6.1 | 0 | complete | An overview of the interfaces, with no requirement |
| 6.2 | 4 | complete | Goals for the whole system. Clauses 8 and 9 say how the two roles reach them |
| 6.3 | 0 | complete | A heading with no requirement of its own |
| 6.3.1 | 0 | complete | An overview. It says that the data model serves every kind of document, and not the driving licence only |
| 6.3.2 | 0 | complete | A heading with no requirement of its own |
| 6.3.2.1 | 0 | excluded | The scope excludes device engagement and server retrieval. The clause gives the order of the phases of a transaction, and the choice of the reader between device retrieval and server retrieval |
| 6.3.2.2 | 0 | complete | It says that it has no requirement |
| 6.3.2.3 | 0 | excluded | The scope excludes device engagement |
| 6.3.2.4 | 0 | excluded | The scope excludes server retrieval. The requirements of the clause are on a request for the information of server retrieval. Clause 8.3.2.1.2 has those on the request and on the response of device retrieval |
| 6.3.2.5 | 10 | complete | The table of the clause and its text set the same support, and have one row for each statement |
| 6.3.3 | 11 | complete | An overview of clause 9. Its rows say which mechanisms an implementation has, and clause 9 and Annex B have the detail |
| 7 | 0 | complete | A heading with no requirement of its own |
| 7.1 | 5 | complete | |
| 7.2 | 0 | not-concerned | It defines the data elements of one document type, the driving licence. The engines treat a data element as an identifier and a value. An application for the driving licence has to make the checks of this clause, such as those of the reader on the issuing country and jurisdiction, and the choice of an age attestation |
| 7.3 | 0 | not-concerned | It addresses the issuer, who chooses the country code in the data and in the certificates. Annex B and clause 9.3.3 have what a reader checks in a certificate, and clause 7.2 what it checks in the data of the driving licence |
| 8 | 0 | complete | A heading with no requirement of its own |
| 8.1 | 16 | complete | CDDL, in RFC 8610, is the notation of the structures. An example shows the use of the tag 24 |
| 8.2 | 0 | excluded | The scope excludes device engagement |
| 8.3 | 0 | complete | A heading with no requirement of its own |
| 8.3.1 | 4 | complete | |
| 8.3.2 | 0 | complete | A heading with no requirement of its own |
| 8.3.2.1 | 0 | complete | A heading with no requirement of its own |
| 8.3.2.1.1 | 0 | complete | It introduces the two messages, and refers to the encryption of the session and to the transmission, which the scope excludes |
| 8.3.2.1.2 | 0 | complete | A heading with no requirement of its own |
| 8.3.2.1.2.1 | 0 | partial | Not analysed yet |
| 8.3.2.1.2.2 | 22 | complete | The structures of `issuerAuth`, `deviceSignature` and `deviceMac`, and the use of `digestID` and `random`, are in clauses 9.1.2 and 9.1.3. HAIP 1.0, section 5.3.1, has one `DeviceResponse` for each mdoc returned |
| 8.3.2.1.2.3 | 13 | complete | The three values of `status` that report an error give the Verifier the same two permissions, which have one row each |
| 8.3.2.2 | 0 | excluded | The scope excludes server retrieval |
| 8.3.3 | 0 | excluded | The scope excludes the transmission over NFC, Bluetooth Low Energy and Wi-Fi Aware, and server retrieval |
| 9 | 0 | complete | A heading with no text of its own |
| 9.1 | 0 | complete | A heading with no text of its own |
| 9.1.1 | 0 | excluded | The scope excludes the proximity presentation, which this encryption protects. The flows of the project encrypt the response in their own way |
| 9.1.2 | 0 | complete | A heading with no text of its own |
| 9.1.2.1 | 0 | complete | The purpose of the mechanism. ISO5-6.3.3-02 is the row that requires it |
| 9.1.2.2 | 0 | complete | The mechanism serves every mdoc that the engines process |
| 9.1.2.3 | 3 | complete | The first two rows are on what the issuer does and the Verifier depends on |
| 9.1.2.4 | 48 | complete | The rows on the content of the mobile security object and of the headers are on data that the issuer makes and the engines read. ADR-0008 has the texts on COSE: RFC 8152, and RFC 9360 for `x5chain`. The clause sets aside the recommendation of RFC 8152 on deterministic signatures with ECDSA, which the Verifier cannot see. ADR-0009 leaves to the list of supported options which curves the engines support beyond P-256, P-384 and P-521, so a departure from ISO5-9.1.2.4-44 is possible |
| 9.1.2.5 | 10 | complete | HAIP 1.0, section 8, requires the support of SHA-256 |
| 9.1.3 | 0 | partial | Not analysed yet |
| 9.1.3.1 | 0 | partial | Not analysed yet |
| 9.1.3.2 | 0 | partial | Not analysed yet |
| 9.1.3.3 | 0 | partial | Not analysed yet |
| 9.1.3.4 | 0 | partial | Not analysed yet |
| 9.1.3.5 | 0 | partial | Not analysed yet |
| 9.1.3.6 | 0 | partial | Not analysed yet |
| 9.1.4 | 0 | partial | Not analysed yet |
| 9.1.4.1 | 0 | partial | Not analysed yet |
| 9.1.4.2 | 0 | partial | Not analysed yet |
| 9.1.4.3 | 0 | partial | Not analysed yet |
| 9.1.4.4 | 0 | partial | Not analysed yet |
| 9.1.5 | 0 | partial | Not analysed yet |
| 9.1.5.1 | 0 | partial | Not analysed yet |
| 9.1.5.2 | 0 | partial | Not analysed yet |
| 9.2 | 0 | excluded | The scope excludes server retrieval |
| 9.3 | 0 | complete | A heading with no text of its own |
| 9.3.1 | 8 | complete | The two checks against the current time are on the mobile security object. The path validation of clause 9.3.3 compares the same time with the validity of the certificates. Row I4 of the trusted base register holds the time as an input |
| 9.3.2 | 0 | excluded | The clause serves only the JWS of server retrieval, which the scope excludes |
| 9.3.3 | 9 | complete | The rows that hold for whoever validates a certificate have the role `both` and the flow `all`, as ISO5-6.3.3-10 has. Under this standard the Holder validates certificates to authenticate the reader, in the flow `dc-api-iso`. In the flows of OpenID4VP, VP-5.9.3-35 has it validate the chain of the Verifier. [OP-39](../open-points.md#op-39-how-the-verifier-learns-that-a-certificate-of-the-issuer-is-revoked) asks who verifies the information on revocation. The issuers, which the clause addresses too, are outside the engines. The clause sets no method for the management of keys, and refers to Annex C for an example of how to distribute the root certificates |
| A | 0 | excluded | Informative, so it gives no rows. The scope excludes its subject, the transmission over Bluetooth Low Energy. No passage concerns the engines |
| B | 0 | complete | A heading with no text of its own |
| B.1 | 0 | complete | A heading with no text of its own |
| B.1.1 | 22 | complete | The clause has other object identifiers for the extended key usage. Those for a JWS, for a reader and for a TLS client belong to the profiles of clauses B.1.5, B.1.7 and B.1.8. The profiles of a root and of a link certificate, clauses B.1.2 and B.1.3, do not use theirs. The rules on the root of an issuer, and on every certificate under it, have the role `both`, because the root can issue the certificate of a reader too, which the Holder validates. Those on the certificate of the signer have the role `verifier` |
| B.1.2 | 35 | complete | A component that the table marks as mandatory has the level `must`, and one that it marks as optional has `may`, because clause B.1.1 requires the profile. An engine takes the root certificate from the application as a trust anchor. The role is `both`, as the entry of clause B.1.1 says |
| B.1.3 | 0 | not-concerned | The validation of clause 9.3.3 starts from the root certificates that the application supplies. A link certificate lets its reader trust a new root through the old one, and the choice of the trust anchors is the trust policy of the application. Its profile has a path length of zero, like that of a root. [OP-40](../open-points.md#op-40-what-the-verifier-does-with-the-other-certificates-of-x5chain) asks what the Verifier does with one in `x5chain`. If the Verifier builds a path through it, this clause gets its rows |
| B.1.4 | 34 | complete | The levels follow the table as in clause B.1.2. One sentence on the parameters of the public key has the word "must", which sets no requirement in an ISO text, and ISO5-B.1.4-21 has no level. The line on the algorithm of the public key uses the same word for the object identifiers, and ISO5-B.1.4-20 has the level `must` because the table marks the component as mandatory. HAIP 1.0, section 5, supports the query by authority key identifier, which VP-6.1.1.1-01 describes |
| B.1.5 | 0 | excluded | The scope excludes server retrieval, which this certificate serves |
| B.1.6 | 0 | excluded | The scope excludes server retrieval, which this certificate serves |
| B.1.7 | 0 | partial | Not analysed yet |
| B.1.8 | 0 | excluded | The scope excludes server retrieval, which this certificate serves |
| B.1.9 | 0 | not-concerned | It addresses the issuer that answers on revocation with OCSP, which is an option. Clause 9.3.3 asks for access to information on revocation and names no method. [OP-39](../open-points.md#op-39-how-the-verifier-learns-that-a-certificate-of-the-issuer-is-revoked) asks whether the engine verifies an answer of OCSP. If it does, this clause gets its rows. The list of clause B.2 has rows already, because the profiles of the root and of the signer require each to name one (ISO5-B.1.2-32, ISO5-B.1.4-31) |
| B.2 | 21 | complete | The levels follow the table as in clause B.1.2. The rows on the content of the list have the role `both`, because a list of this authority has the certificates of readers too, when the root issues them. They hold for an engine that verifies the list, which OP-39 asks |
| B.3 | 0 | complete | A heading with no text of its own |
| B.3.1 | 4 | complete | The clause calls itself an example, so its steps have no level. The rows are on the steps that clause 9.3.3 does not state. The role is `both`, because the example is on any certificate at the end of a path that the root of an issuer signed |
| B.3.2 | 5 | complete | The clause calls itself an example, so its steps have no level. The role is `both`, as in clause B.3.1 |
| C | 0 | not-concerned | Informative, so it gives no rows. It addresses the provider of a list of trusted issuers, and those who use the list. The application supplies the trusted issuers. The passages that concern the engines are on the use of a trust anchor: what it is for (C.1.1.4), and the document types and the purpose for which it is valid (C.1.7.1) |
| D | 0 | not-concerned | Informative, so it gives no rows. It has examples, most of them on the driving licence, and no passage sets anything on the engines. These examples are candidate vectors for phase 2: D.4.1.1 (device request, for the flow `dc-api-iso`), D.4.1.2 (`DeviceResponse`), D.5.2 (authentication of the issuer's data), D.5.3 (authentication of the mdoc) and D.5.4 (authentication of the mdoc reader). The last three take inputs from D.3.2, D.3.3 and D.5.1, which are on device engagement and on the encryption of the session, and the session transcript is that of the proximity presentation |
| E | 0 | not-concerned | Informative, so it gives no rows. It has recommendations on privacy and security. Those that concern the engines are, by subject: consent before the response (E.2.2, E.2.3, E.2.4.4, E.4, E.10, E.13.1, E.13.4, E.13.5 and E.13.6); the minimum of data (E.2.2, E.2.3, E.2.4.3, E.2.4.4, E.10 and E.11.2); the retention of data, which a device request can announce (E.2.2, E.2.3, E.2.4.4, E.4, E.7.2 and E.11.2); replay (E.2.3); ephemeral keys (E.2.3, E.8.3 and E.9); linkability (E.2.3, E.8.1, E.8.2, E.8.4, E.9 and E.16); and access to sensitive data for an authenticated reader only (E.2.3 and E.16). The consent before the response holds for the flow `dc-api-iso` too, and the rows on it, such as VP-15.1-01, are of OpenID4VP 1.0 only |
| F | 0 | not-concerned | Informative, so it gives no rows. It lists registrations in the registries of IANA. The passage that concerns the engines is F.1, on the identifiers of the Brainpool curves in COSE. It leaves their values to the registry |

## Retired identifiers

None.

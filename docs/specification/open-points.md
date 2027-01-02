# Open points

This document records the questions that the analysis of the sources raises: an ambiguity in a source, a conflict between two statements, or a question on what the engines need to know. It is for those who write the matrix and the decision records. Until the epic of a source closes, an entry does not say that the source leaves its question open. "Answers" has what the texts found so far answer, in whole or in part. The [matrix format](README.md#open-points) says when an entry is made and what closes it.

Section numbers without a source are of OpenID4VP 1.0.

## OP-01: whether a request can leave `response_mode` out

- **Texts:** sections 5.2, 5.4 and 5.6, and HAIP 1.0, sections 5.1 and 5.2.
- **Rows:** VP-5.2-08, VP-5.6-04, VP-5.6-05, HAIP-5.1-04, HAIP-5.2-03 and HAIP-5.2-04.
- **Kind:** ambiguity.
- **Question:** Section 5.2 requires `response_mode` in every request. Section 5.6 gives a default for a request that does not supply it, and two examples of section 5.4 leave it out. Does the Holder reject a request without `response_mode`, or does it apply the default `fragment`? HAIP 1.0, sections 5.1 and 5.2, requires `direct_post.jwt` with redirects and `dc_api.jwt` on the Digital Credentials API, so a request that relies on the default does not meet the baseline. VP-5.6-04 is excluded, so the engines do not return a response with `fragment`, and the part of VP-5.6-05 on the default does not arise for them. What the specification means still decides whether such a request is valid.
- **State:** open.

## OP-02: whether HAIP 1.0 leaves `scope` available

- **Texts:** sections 5.1, 5.2 and 5.5, and HAIP 1.0, sections 3 and 5.
- **Rows:** VP-5.1-01, VP-5.2-06, VP-5.2-07, VP-5.5-01, HAIP-3-04 and HAIP-5-08.
- **Kind:** ambiguity.
- **Question:** A Verifier can request presentations with `dcql_query` or with a `scope` that stands for a DCQL query. HAIP 1.0, section 5, requires the query and the response as section 6 defines them, and its section 3 keeps an option of the profiled specification optional unless it says otherwise. Does the requirement of section 5 rule `scope` out, or does a `scope` that stands for a DCQL query meet it?
- **State:** open.

## OP-03: `client_metadata` from a Verifier whose metadata the Holder knows

- **Texts:** sections 5.1, 5.9.2, 5.9.3 and 8.5, and HAIP 1.0, section 5.
- **Rows:** VP-5.1-14, VP-5.9.2-02, VP-5.9.3-37, VP-8.5-07, VP-8.5-08, HAIP-5-04 and HAIP-5-05.
- **Kind:** conflict.
- **Question:** Section 5.1 lets authoritative data from another source prevail over `client_metadata`, so the request goes on. Section 8.5 gives the error `invalid_client` to a request that holds `client_metadata` when the Holder knows the metadata of that Client Identifier, those of a Verifier registered in advance included. With the prefix `x509_hash`, which HAIP 1.0 requires for signed requests, section 5.9.3 has the Holder take all the metadata except the public key from `client_metadata`, and names no other source. Which of the three statements prevails?
- **State:** open.

## OP-04: how far the Holder validates the parameters of a request

- **Texts:** sections 2, 5 to 5.3, 5.10.1, 6 to 7.2.1, 8.3 and 8.5, and Appendix A.2. RFC 6749, sections 4.1.1 and 4.1.2.1. RFC 9101, section 6.3.
- **Rows:** VP-5-01, VP-5.10.1-04, VP-5.10.1-11, VP-A.2-01 and those in the table below.
- **Kind:** question.
- **Answers:** The Holder checks that the required parameters are present and valid.
  - In the flow with redirects, RFC 6749, section 4.1.1, says so, and RFC 9101, section 6.3, says it for a Request Object.
  - On the Digital Credentials API, it follows from Appendix A.2, which refers to section 5, which follows RFC 6749. This holds for an unsigned request too. RFC 9101, section 6.3, concerns the signed ones.
  - For a `response_mode` that is absent, see [OP-01](#op-01-whether-a-request-can-leave-response_mode-out).
  - RFC 9101, section 6.3, requires an error when the validation fails. [OP-06](#op-06-whether-the-holder-answers-when-it-stops-a-request) asks whether the Holder sends one.
- **Question:** Does this check extend to the optional parameters and to the values inside a parameter?
- **State:** open.

The table lists cases to decide. The list is not complete, and a later analysis may answer some of them.

| Parameter | Case to decide | Rows |
| --- | --- | --- |
| `dcql_query` | It is a JSON object, but a value inside it is not one that section 6 allows. Examples are an empty array, a repeated `id`, `claim_sets` without `claims`, or an identifier in `claim_sets` or `options` that names nothing. Section 6 requires the Holder to ignore a property that it does not know, and recommends that it ignore a second Claims Query for the same claim. For a pointer that is not valid, see [OP-15](#op-15-what-an-error-in-a-claims-path-pointer-means-for-the-query) | VP-5.1-01, VP-5.1-40, VP-6-02, VP-6-04, VP-6.1-04, VP-6.1-18, VP-6.1-19, VP-6.2-03, VP-6.3-05, VP-6.4.1-07 |
| `client_metadata` | It is not a JSON object in UTF-8 | VP-5.1-03, VP-5.1-04 |
| `jwks` | It is not a JSON Web Key Set, it has no key, a key has no `kid`, or two keys have the same one. Section 8.3 provides for a chosen key with or without a `kid` | VP-5.1-06, VP-5.1-08 |
| `encrypted_response_enc_values_supported` | It is an empty array, or has an element that is not a string | VP-5.1-09 |
| `vp_formats_supported` | It is absent and the Holder has no other way to learn it, or it is malformed | VP-5.1-13 |
| `request_uri_method` | It is present without `request_uri` | VP-5.1-21 |
| `transaction_data` | It is an empty array, or an element is not the base64url encoding of a JSON object. For an object that does not conform to its type, section 8.5 gives the error `invalid_transaction_data` | VP-5.1-23, VP-5.1-24, VP-8.5-14 to VP-8.5-20 |
| `verifier_info` | It is an empty array, one of its objects lacks `format` or `data` or has one of the wrong type, or `credential_ids` is empty or names no Credential Query | VP-5.1-30, VP-5.1-32, VP-5.1-34, VP-5.1-37, VP-5.1-38 |
| `expected_origins` | In a signed request, it is an empty array, or an element is not a string or does not have the form of an Origin | VP-2-02, VP-A.2-12, VP-A.2-13 |
| `state` | It is present where it is optional, and has a character outside the set allowed | VP-5.2-12, VP-5.2-13 |

## OP-05: which value of `aud` the Holder accepts

- **Texts:** sections 5 and 5.8, and Appendix A.3.2.1. RFC 9101, section 4. RFC 7519, section 4.1.3.
- **Rows:** VP-5-07, VP-5.8-01, VP-5.8-02 and VP-A.3.2.1-01.
- **Kind:** ambiguity.
- **Question:** By RFC 7519, the Holder rejects a Request Object whose `aud` is present and does not identify it. Which value identifies it? With Dynamic Discovery, `aud` equals "the `iss` (issuer) claim value". Whose claim is it? RFC 9101 recommends the issuer identifier of the authorization server, which here is the Holder. The claim `iss` of the Request Object names the Verifier instead, and section 5 tells the Holder to ignore it. What does the Holder do when `aud` is absent? Which of the two values applies to a signed request on the Digital Credentials API, whose example in Appendix A.3.2.1 has no `aud`?
- **State:** open.

## OP-06: whether the Holder answers when it stops a request

- **Texts:** sections 5, 5.1, 5.10.1, 5.10.2, 8.2, 8.5, 14.3.1, 15.1, 15.4.1, 15.8.2 and 15.9.2, and Appendices A.2 and A.4. RFC 9101, sections 6.1 to 6.3 and 7. RFC 6749, section 4.1.2.1.
- **Rows:** VP-5-05, VP-5.1-24, VP-5.10.1-04, VP-5.10.1-06, VP-5.10.1-10, VP-5.10.2-01, VP-8.2-07, VP-8.5-05, VP-8.5-06, VP-8.5-13, VP-14.3.1-01, VP-14.3.1-03, VP-15.1-01, VP-15.4.1-03, VP-15.8.2-02, VP-15.9.2-02, VP-15.9.2-03, VP-15.9.2-04, VP-A.2-14 and VP-A.4-01.
- **Kind:** ambiguity.
- **Answers:** Section 15.1 recommends the consent of the user before the Holder returns any error, in every flow. Section 15.4.1 recommends an interaction of the user before any response to a request with `values`. With redirects, section 14.3.1 has the Holder ensure that the data of a response cannot leak through the Response URI. It lets the Holder trust that address on the ground of the prefix, the authentication of the Verifier and the integrity of the request. This speaks against an answer to the address of a request that is not authenticated. On the Digital Credentials API, the Holder returns a response or the flow is cancelled, by Appendix A.4. By section 15.9.2, it can cancel the flow instead of returning an error, and it should not return one without an interaction of the user, or before the consent of the user when the request matches values or chooses issuers.
- **Question:** With redirects, OpenID4VP 1.0 has the Holder stop when `typ` is wrong, when `wallet_nonce` or `client_id` does not match, when the Request URI answers with an error, or, by section 15.8.2, when a trust framework ties Request URIs to Client Identifiers and the link cannot be established. Section 5.10.1 also requires the processing of RFC 9101, which requires an error to the client when the decryption, the signature, the Client Identifier or the validation of the request fails. RFC 9101 defines `invalid_request_object` and, for a `request_uri` that returns an error, `invalid_request_uri`. Does the Holder end without an answer, or return an error? When an error is required and the user does not consent to it, which of the two prevails? To which address, when the request that holds the address has not been authenticated? By RFC 6749, for a redirection address or a `client_id` that is absent or not valid, the server should tell the user, and must not redirect automatically to the address that is not valid. Section 8.5 gives an error to a request whose Client Identifier breaks the rules of its prefix, and one to a `request_uri_method` that is not valid. In the second case the Holder has not yet fetched the Request Object, and may have no address for the answer. On the Digital Credentials API, some statements require an error, such as Appendix A.2 when the Origin is not in `expected_origins` (VP-A.2-14) and section 5.1 for `transaction_data` (VP-5.1-24). Can the Holder cancel the flow in these cases too, by section 15.9.2?
- **State:** open.

## OP-07: an object of `verifier_info` that fails its validation

- **Texts:** sections 5.1, 5.11 and 5.11.1.
- **Rows:** VP-5.1-35, VP-5.1-36 and VP-5.11.1-02.
- **Kind:** ambiguity.
- **Question:** Section 5.11.1 lets the Holder ignore or reject an object whose proof of possession fails. Does the Holder that rejects the object also reject the request? Does the same choice apply when the signature or the binding that section 5.1 requires fails?
- **State:** open.

## OP-08: the method `post` with a Client Identifier Prefix that rules signing out

- **Texts:** sections 5.9.3, 5.10 and 5.10.1, and HAIP 1.0, sections 5 and 5.1.
- **Rows:** VP-5.9.3-05, VP-5.10-12, VP-5.10.1-02, HAIP-5-04 and HAIP-5.1-03.
- **Kind:** conflict.
- **Question:** Section 5.10 says what the Holder leaves out of its request to the Request URI when the prefix rules signed Request Objects out. Section 5.10.1 requires every answer to that request to be a signed Request Object. Section 5.9.3 says that a request with the prefix `redirect_uri` cannot be signed. Can a Verifier with such a prefix use `post` at all? The case does not arise for the engines. HAIP 1.0 requires signed requests with redirects, and the rows of the prefix `redirect_uri` are excluded, as VP-5.10-12 is.
- **State:** open.

## OP-09: whether the Holder can accept a signed request on the Digital Credentials API without validating it

- **Texts:** sections 5 and 5.9.3, and Appendices A.2 and A.3.2. HAIP 1.0, sections 5 and 5.2. RFC 9101, section 6.2.
- **Rows:** VP-5.9.3-01, VP-5.9.3-32, VP-5.9.3-34, VP-5.9.3-35, VP-5.9.3-37, VP-A.2-07, VP-A.3.2-02, HAIP-5-05, HAIP-5.2-06 and HAIP-5.2-09.
- **Kind:** conflict.
- **Question:** On the Digital Credentials API, section 5.9.3 lets the Holder decide whether it validates the signature by the rules of the prefix, and says that a profile can bear on the decision. RFC 9101, section 6.2, requires the validation of the signature of every signed Request Object. It reaches this API through Appendix A.2, which refers to section 5, which takes the Request Object from RFC 9101. Appendix A.2 also has the Holder use `client_id` to authenticate the Verifier through the signature, or to retrieve its metadata. HAIP 1.0, section 5, requires the Holder to accept the prefix `x509_hash` for signed requests. Its section 5.2 requires support for signed requests, and notes that the Holder can validate them. Is the validation required, or does the choice remain? If it remains, how does the Holder treat the `client_id` and the metadata of a request that it has not validated?
- **State:** open.

## OP-10: whether the claim `sub` of a Verifier Attestation JWT holds the prefix

- **Texts:** sections 5.2, 5.9.1, 5.9.3 and 12.
- **Rows:** VP-5.9.3-17 and VP-12-05.
- **Kind:** conflict.
- **Question:** Section 5.9.3 makes `sub` equal to the Client Identifier without the prefix `verifier_attestation`. Section 12 makes it equal to the `client_id`, which by section 5.9.1 includes the prefix. Which of the two applies? The case does not arise for the engines, because the rows of this prefix are excluded.
- **State:** open.

## OP-11: how the Holder learns that a certificate of the Verifier is revoked

- **Texts:** section 5.9.3, and HAIP 1.0, section 5. RFC 7515, section 4.1.6. RFC 5280, sections 6.1.3 and 6.3.3.
- **Rows:** VP-5.9.3-35 and HAIP-5-05.
- **Kind:** question.
- **Question:** The validation of RFC 5280 requires that no certificate of the chain is revoked at the time of the check. The status may come from a list of revoked certificates, from other status information or from outside the protocol, and the search in the lists can end with a status that is not determined. Which of these does the Holder use, and what does it do when the status is not determined? By RFC 7515, section 4.1.6, any failure of the validation makes the chain invalid. Is a status that is not determined a failure? HAIP 1.0 leaves the profiles of the certificates outside its scope.
- **State:** open.

## OP-12: whether `meta` can be empty in a query for an mdoc

- **Texts:** section 6.1 and Appendix B.2.3.
- **Rows:** VP-6.1-08, VP-6.1-09, VP-B.2.3-01 and VP-B.2.3-02.
- **Kind:** ambiguity.
- **Answers:** Appendix B.2.3 requires `doctype_value` without an exception, and defines no other parameter of `meta`. By section 6.1, each format defines the properties of `meta`.
- **Question:** Section 6.1 gives a meaning to an empty `meta`: no constraint on the metadata or the validity of the credential. Appendix B.2.3 requires `doctype_value` in the `meta` of a query for an mdoc. Is a query for an mdoc with an empty `meta` valid, so that an mdoc of any document type matches it, or is it malformed?
- **State:** open.

## OP-13: whether the Holder can return a credential that does not match `trusted_authorities` or `values`

- **Texts:** sections 6.1, 6.1.1 to 6.1.1.3, 6.3, 6.4.1, 6.4.2, 8.6 and 14.9, and HAIP 1.0, section 5.
- **Rows:** VP-6.1-11, VP-6.1.1-01, VP-6.1.1-03, VP-6.3-09, VP-6.4.1-08, VP-6.4.1-09, VP-6.4.1-10, VP-6.4.1-11, VP-6.4.1-13, VP-6.4.2-04, VP-8.6-04, VP-14.9-01, VP-14.9-02 and HAIP-5-16.
- **Kind:** conflict.
- **Answers:** By section 14.9, the Verifier must not rely on the Holder to enforce the constraints of the query, and must make its own checks.
- **Question:** Section 6.1 recommends that a returned credential match `trusted_authorities`. Section 6.3 recommends that a claim be returned only when it matches `values`, and section 6.4.1 leaves it to the Holder or the user whether to follow that. Section 6.4.2 forbids the return of a credential that does not match the constraints in `credentials`, and both parameters are inside that array. Is a match recommended or required, for each of the two? HAIP 1.0 requires support for the type `aki` only. What does the Holder do with an element whose type it does not support: does it count as one that does not match, or is it ignored? Section 8.6 has the Verifier check that each credential meets all the criteria of the query, and section 6.4.1 has it take `values` as a best effort, on which no security check relies. Does it discard a credential that does not match one of the two parameters, when the Holder was allowed to return it?
- **State:** open.

## OP-14: the matching of `values` when the conversion from CBOR to JSON is not clearly defined

- **Texts:** sections 6.3 and 6.4.1. RFC 8949, section 6.1.
- **Rows:** VP-6.3-09, VP-6.3-10 and VP-6.4.1-08.
- **Kind:** question.
- **Question:** For an mdoc, the Holder converts the value to JSON with the advice of RFC 8949, section 6.1, and compares the result with `values`. Section 6.3 leaves the behaviour out of its scope when the conversion is not clearly defined. RFC 8949 gives its advice as not normative, and its result can hide the type of the value: a byte string becomes a string in base64url, and most tags are ignored. Which values does the Holder compare, and does a value that it cannot convert count as one that does not match?
- **State:** open.

## OP-15: what an error in a claims path pointer means for the query

- **Texts:** sections 6.3, 6.4.1, 6.4.2, 7, 7.2.1 and 8.5.
- **Rows:** VP-7.2.1-01, VP-7.2.1-02, VP-7.2.1-03, VP-6.4.1-05, VP-6.4.1-06 and VP-6.4.1-13.
- **Kind:** ambiguity.
- **Question:** Section 7.2.1 ends the processing of a pointer with an error in two kinds of case: the pointer does not have the form for an mdoc, or the mdoc does not have the namespace or the data element. What does the error end? When the mdoc lacks the element, the rules of section 6.4.1 can go on: another combination of `claim_sets` may be satisfied, or the credential is not returned. Does the error mean only that the claim is not available? When the pointer does not have the form for an mdoc, does the Holder treat the claim as not available too, or does it reject the request?
- **State:** open.

## OP-16: which characters are alphanumeric in an `id`

- **Texts:** sections 5.2, 6.1 and 6.3.
- **Rows:** VP-6.1-03 and VP-6.3-04.
- **Kind:** ambiguity.
- **Question:** The `id` of a Credential Query and of a Claims Query has only alphanumeric characters, underscores and hyphens. Sections 6.1 and 6.3 do not limit the letters and the digits to ASCII, as section 5.2 does for `nonce` and `state`. Does the Holder accept others?
- **State:** open.

## OP-17: which Claims Queries point to the same claim

- **Texts:** sections 6.1, 6.3 and 6.4.
- **Rows:** VP-6.1-17, VP-6.1-18, VP-6.1-20 and VP-6.4-02.
- **Kind:** ambiguity.
- **Question:** Section 6.1 forbids the Verifier to point to the same claim more than once in a single query, and recommends that the Holder ignore the duplicate. Is the query the Credential Query or the whole request? Two Credential Queries of one request can ask for the same credential, and so for the same claim. What does the Holder do when the duplicate has other `values`, or an `id` that `claim_sets` names?
- **State:** open.

## OP-18: whether and how the Holder encrypts an error response

- **Texts:** sections 5.6, 8.2, 8.3, 8.3.1 and 8.5, and Appendices A.2 and A.4. HAIP 1.0, sections 5 to 5.2. RFC 6749, section 4.1.2.1.
- **Rows:** VP-5.6-05, VP-8.3.1-01, VP-8.3.1-04, VP-8.5-01, VP-A.2-11, VP-A.4-03, HAIP-5-09, HAIP-5.1-04, HAIP-5.2-03 and HAIP-5.2-04.
- **Kind:** question.
- **Answers:** On the Digital Credentials API, by Appendix A.4, an error is an object whose only property is `error`, so it is not encrypted. Appendix A.2 has the encrypted response in the parameter `response`, which that object cannot hold. HAIP 1.0, section 5, requires the encryption of the response in general, and does not name errors.
- **Question:** With redirects and `direct_post.jwt`, a Holder that cannot encrypt may send an error without encryption. Section 5.6 recommends, and does not require, the Response Mode of the request for an error too. Does the requirement of HAIP 1.0 to encrypt the response cover an error, so that a Holder that can encrypt one has to? Which error code does a Holder send when it cannot encrypt?
- **State:** open.

## OP-19: which error the Holder returns when several apply

- **Texts:** sections 5.1, 8.4, 8.5, 15.1, 15.4.1 and 15.9, and Appendix B.2.1. RFC 6749, section 4.1.2.1.
- **Rows:** VP-5.1-24, VP-5.1-27, VP-5.1-29, VP-8.5-09, VP-8.5-10, VP-8.5-20, VP-15.1-01, VP-15.4.1-02, VP-15.4.1-04, VP-15.9-01 and VP-B.2.1-06.
- **Kind:** conflict.
- **Answers:** When a credential is missing because of `values`, section 15.4.1 recommends a response that the Verifier cannot tell from a refusal of the user, for which section 8.5 gives `access_denied`. For an mdoc, Appendix B.2.1 has the Holder reject a request whose transaction data need a data element that is not authorised, as one with a type that is not supported. Section 8.5 gives `invalid_transaction_data` for such a type. Section 15.1 recommends the consent of the user before any error.
- **Question:** When `transaction_data` refers to a credential that the Holder does not have, section 8.5 gives two codes: `invalid_transaction_data`, and `access_denied` if the request cannot be satisfied. The first lets a Verifier whose data are otherwise valid infer that the credential is missing. The second covers the refusal of the user too, and hides which of the two happened. Section 15.9 recommends that an error not hold details from which data of the user can be inferred. Which code does the Holder return? When `credential_ids` names several credentials, of which the Holder uses one, does the error apply when one is missing or only when all are? More generally, an error response has one code. Which one does the Holder return when a request has several defects?
- **State:** open.

## OP-20: what the Holder returns when every set is optional and it returns none

- **Texts:** sections 2, 6.2, 6.4.2, 8.1, 8.5 and 15.4.1.
- **Rows:** VP-6.4.2-02, VP-6.4.2-05, VP-8.1-02, VP-8.1-04, VP-8.5-09, VP-8.5-10 and VP-15.4.1-02.
- **Kind:** question.
- **Answers:** When no credential matches because of `values`, section 15.4.1 recommends that the Verifier cannot tell this case from a refusal of the user, for which section 8.5 gives `access_denied`. Section 2 defines a VP Token as one that contains one or more presentations, which speaks against an empty object.
- **Question:** In a request in which every Credential Set Query has `required` false, no credential is necessary. When no credential of the Holder matches for another reason, does the Holder send a `vp_token` that is an empty object, or the error `access_denied`? Section 8.5 gives that error when the Holder lacks the credentials to satisfy the request, and this request is satisfied without any. If its answer differs from that to a refusal of the user, the Verifier learns which of the two happened. Is that acceptable for a reason other than `values`?
- **State:** open.

## OP-21: who chooses the credentials when several match one Credential Query

- **Texts:** sections 6.1, 6.4.1, 6.4.2, 6.4.3, 8.1 and 15.5.
- **Rows:** VP-6.1-07, VP-6.4.3-01, VP-8.1-03 and VP-15.5-01.
- **Kind:** question.
- **Answers:** By section 15.5, the Holder can use several instances of one credential and limit the use of each, to limit the linking of its presentations. VP-15.5-01 leaves the choice between such instances to the application.
- **Question:** When `multiple` is false, the Holder returns one presentation for a Credential Query, even when several of its credentials match. When `multiple` is true, it can return several. How many does it return? Section 6.4.3 expects the user to choose between sets of credentials. Who chooses between credentials that match the same query: the engine, or the application, to which the engine gives the candidates?
- **State:** open.

## OP-22: how the Verifier tells a wrong nonce from another failure, for an mdoc

- **Texts:** sections 8.6, 13.3 and 14.1.2, and Appendices B.2.5, B.2.6.1 and B.2.6.2.
- **Rows:** VP-8.6-06, VP-8.6-09, VP-8.6-10, VP-13.3-01, VP-14.1.2-05, VP-14.1.2-06, VP-B.2.5-02, VP-B.2.6.1-06, VP-B.2.6.2-06, ISO5-9.1.3.3-03 and ISO5-9.1.3.4-09.
- **Kind:** question.
- **Answers:** Section 14.1.2 requires the Verifier to reject the whole response when any presentation in it that has Holder Binding lacks the right nonce. For a wrong audience, it lets the Verifier reject the presentation, and section 8.6 requires it to discard a presentation that fails a check. Section 14.1.2 also has the Verifier ensure that each of these presentations is linked to the nonce, and notes that some formats put the nonce in the calculation of the proof. This supports the rejection of the whole response for an mdoc too, and does not state it. In the design of section 13.3, given as one possible, the Verifier checks the nonce before it consumes the VP Token.
- **Question:** An mdoc does not carry the nonce. The nonce and the audience enter a hash, with other values, which enters the structure that the device authenticates. When the authentication of the device fails, the Verifier does not learn which value is wrong: the nonce, the audience, the thumbprint of the encryption key, the address of the response in the flow with redirects, or the signature or MAC. Does it reject the whole response, as for a wrong nonce, or discard the presentation?
- **State:** open.

## OP-23: what the Response URI answers when it does not accept a response

- **Texts:** sections 8.2, 8.3.1, 8.6, 13.3 and 14.3.2. HAIP 1.0, section 5.1.
- **Rows:** VP-8.2-13 to VP-8.2-17, VP-8.2-21, VP-8.2-24, VP-8.6-10, VP-13.3-01, VP-14.3.2-01, HAIP-5.1-08, HAIP-5.1-09, HAIP-5.1-10 and HAIP-5.1-11.
- **Kind:** question.
- **Answers:** An answer of success does not mean that the Verifier accepts the presentation. In the design of section 13.3, given as one possible, the answer comes before the check of the nonce. By HAIP 1.0, section 5.1, in the flow on one device, the Verifier must reject it after the answer when the Holder does not follow the redirection back, or when the redirection comes back in another session. By section 8.2, when the answer has no `redirect_uri`, the Holder has nothing more to do. This can be read to cover an answer whose body is not a JSON object.
- **Question:** Section 8.2 sets the answer of the Response URI when it has processed a response with success. What does it answer otherwise, such as when `state` does not belong to a recent request (section 14.3.2), and what when it already knows that it rejects the VP Token? What does the Holder do with an answer that has `redirect_uri` but another status code or another content type, or whose `redirect_uri` is not an absolute URI? Does the engine report to the application that the answer was not one of success?
- **State:** open.

## OP-24: what the Verifier does with a VP Token that is not encrypted after it asked for encryption

- **Texts:** sections 8.3, 8.3.1, 8.6 and 14.5, and Appendices B.2.6.1 and B.2.6.2. HAIP 1.0, sections 5 to 5.2. RFC 7516, section 5.2.
- **Rows:** VP-8.3-01, VP-8.3-08, VP-8.3-09, VP-8.3.1-01, VP-8.3.1-02, VP-8.6-10, VP-14.5-01, VP-B.2.6.1-10, VP-B.2.6.1-11, VP-B.2.6.2-11, VP-B.2.6.2-12, VP-B.2.6.2-13, HAIP-5-09, HAIP-5-11, HAIP-5-14, HAIP-5-15, HAIP-5.1-04, HAIP-5.2-03 and HAIP-5.2-04.
- **Kind:** question.
- **Answers:** By RFC 7516, section 5.2, a JWE whose key the Verifier does not know fails the validation, and the Verifier should take as not valid one whose algorithms it does not accept. By HAIP 1.0, section 5, the keys in the request are ephemeral and specific to it, so a response encrypted with the key of another request does not belong to this one. For an mdoc, Appendices B.2.6.1 and B.2.6.2 put in the handover the thumbprint of the key that encrypts the response, or null without encryption. A Verifier that computes the handover with the key of its own request then finds that the authentication of the device fails, when the Holder made the presentation for no encryption or for another key.
- **Question:** HAIP 1.0 requires the encryption of the response, and section 8.6 does not list a check for it. Does the Verifier reject a VP Token that arrives without encryption after a request for an encrypted response? Does it reject one encrypted with an `enc` algorithm that it supports but did not list, or with a key that it offered for another request?
- **State:** open.

## OP-25: a response that shows that a value did not match

- **Texts:** sections 6.2, 6.3, 6.4.1, 6.4.2, 6.4.3, 8.1 and 15.4.1.
- **Rows:** VP-6.2-02, VP-6.4.1-05, VP-6.4.1-08, VP-6.4.1-09, VP-6.4.2-03, VP-6.4.2-04, VP-6.4.3-01, VP-15.4.1-01 and VP-15.4.1-02.
- **Kind:** ambiguity.
- **Question:** Section 15.4.1 requires precautions so that the processing of `values` does not leak the value of a claim. Section 6.4.1 has the Holder treat a claim that does not match as one that the credential does not have. It recommends that the Holder return the first combination of `claim_sets` that it can satisfy, and lets it deviate for a reason. When the first combination asks for a claim with `values` and the second leaves that claim out, a response with the second can let the Verifier infer that the value did not match, or that the claim is missing. The inference holds when the Holder is known to return the first combination that it can satisfy. Section 6.2 gives no order of preference to the options of `credential_sets`, so there the Verifier can infer it only when it knows how the Holder or the user chooses. Is the consent of the user to the second response a sufficient precaution, or does the Holder return nothing in this case?
- **State:** open.

## OP-26: how the Holder validates a multi-signed request

- **Texts:** section 5 and Appendix A.3.2.2. HAIP 1.0, section 5.2. RFC 7515, sections 5.2 and 7.2.1. RFC 9101, section 6.2.
- **Rows:** VP-5-04, VP-5-05, VP-A.3.2.2-01, VP-A.3.2.2-02, VP-A.3.2.2-03, VP-A.3.2.2-04 and HAIP-5.2-06.
- **Kind:** question.
- **Answers:** By RFC 7515, section 5.2, at least one signature has to be valid, and the application of the JWS decides which ones have to be. The validation tells it which ones are and which are not. By section 7.2.1, a name cannot be both in the protected header and in the unprotected header of one signature, so a `client_id` in both makes that signature not valid. RFC 9101, section 6.2, requires the validation of the signature of a signed Request Object, and has one signature in view.
- **Question:** Each signature of a multi-signed request is for one Client Identifier, and the Holder may support the trust framework of one only. Is one valid signature enough, or does another that is not valid make the Holder reject the request? What does the Holder do when `client_id` or `verifier_info` is in `payload` or in a header that is not protected, or when two signatures have the same `client_id`? Section 5 requires `typ` in the header of every Request Object, and the example of a protected header in Appendix A.3.2.2 has none. Does every protected header need it?
- **State:** open.

## OP-27: what the Holder does when the exchange protocol and the request do not agree

- **Texts:** Appendices A.1, A.2, A.3.2.1 and A.3.2.2.
- **Rows:** VP-A.1-01 to VP-A.1-06, VP-A.2-05, VP-A.2-16 and VP-A.3.2.1-01.
- **Kind:** question.
- **Answers:** By Appendix A.1, the exchange protocol spares the Holder from deducing the version and the parameters from the request. This supports a Holder that follows the declared kind, and does not say what it does when the request differs.
- **Question:** The exchange protocol says whether a request is unsigned, signed or multi-signed, and the rules for `client_id` and `expected_origins` depend on it. What does the Holder do when the request has another form, such as the parameter `request` in a request that the protocol calls unsigned, or when the version or the kind is not one that it knows? If it took such a request as unsigned, it would ignore `expected_origins`, and the check against replay would not take place.
- **State:** open.

## OP-28: what the Holder does with a request for a response without encryption

- **Texts:** sections 5.6, 8.2, 8.5 and 15.9.2, and Appendix A.2. HAIP 1.0, sections 5 to 5.2.
- **Rows:** VP-5.2-08, VP-5.6-05, VP-8.2-01, VP-15.9.2-03, VP-A.2-08, VP-A.2-09, VP-A.2-10, HAIP-5-09, HAIP-5.1-04, HAIP-5.2-03 and HAIP-5.2-04.
- **Kind:** question.
- **Answers:** If the Holder returns an error, section 5.6 recommends the Response Mode of the request for it. On the Digital Credentials API, section 15.9.2 lets the Holder cancel the flow instead.
- **Question:** HAIP 1.0 requires `direct_post.jwt` with redirects and `dc_api.jwt` on the Digital Credentials API. A Verifier that does not follow the profile can ask for `direct_post` or `dc_api`. The engines return no presentation without encryption. Does the Holder return an error, and with which code, or does it end without an answer?
- **State:** open.

## OP-29: what a decoder does with CBOR that breaks the encoding rules

- **Texts:** ISO/IEC 18013-5:2021, clauses 8.1 and 8.3.2.1.2.3. RFC 7049, sections 3.3, 3.4, 3.7, 3.9 and 3.10.
- **Rows:** ISO5-8.1-01, ISO5-8.1-03, ISO5-8.1-04, ISO5-8.1-05, ISO5-8.1-07, ISO5-8.3.2.1.2.3-05 and ISO5-8.3.2.1.2.3-06.
- **Kind:** question.
- **Answers:** RFC 7049 lets a decoder choose. By section 3.3, it can fail on data that are not well-formed. By section 3.7, a protocol should decide what a receiver does with a repeated key, and the one rule that it can set is that the decoder stops with an error. By section 3.9, a protocol with a canonical form can have the decoder check it. By section 3.10, a decoder in strict mode reports an error for a repeated key, a tag on the wrong type and invalid UTF-8, and a generic decoder needs that mode where a sender can exploit data that decoders read in different ways. Not every decoder has to have it. By section 3.4, a decoder without it can also warn, stop or pass the value on. For a device request, the Holder can report an error with the values 11 and 12 of `status`.
- **Question:** Clause 8.1 says how a structure is encoded. Does a decoder of the engines reject an integer or a length that is not the shortest, an item of indefinite length, or a repeated key? If it accepts a repeated key, two decoders can read different values in data that the issuer signed. If it rejects an encoding that is not the shortest, it refuses a credential from an issuer that does not follow the clause. Does the same rule apply to the content of a byte string with the tag 24, which the authentication covers?
- **State:** open.

## OP-30: what a receiver does with a version or a member that it does not know

- **Texts:** ISO/IEC 18013-5:2021, clauses 8.1, 8.3.2.1.2.1 and 8.3.2.1.2.2. RFC 8610.
- **Rows:** ISO5-8.1-10, ISO5-8.1-15, ISO5-8.1-16, ISO5-8.3.2.1.2.2-01, ISO5-8.3.2.1.2.2-02, ISO5-8.3.2.1.2.2-07 and ISO5-8.3.2.1.2.2-16.
- **Kind:** question.
- **Answers:** By clause 8.1, a receiver goes on with a known major version and an unknown minor one, and ignores the values that the standard reserves. By clause 8.3.2.1.2.1, the mdoc ignores the entries of `requestInfo` that it cannot interpret, and the data elements that it does not know. This is for the request only, and not for the other members of its structures.
- **Question:** What does the Verifier do with a `DeviceResponse` whose major version it does not know, or whose `version` does not have the two numbers? A later minor version can add a member to a structure. Does the Verifier ignore a member that the structures of this edition do not have, in a response of version `1.0` too, or does it reject the response?
- **State:** open.

## OP-31: a `DeviceResponse` in a VP Token that reports an error or has several documents

- **Texts:** ISO/IEC 18013-5:2021, clauses 6.3.2.1, 8.3.2.1.2.2 and 8.3.2.1.2.3. OpenID4VP 1.0, sections 8.1, 8.5, 8.6, 15.1 and 15.9.2, and Appendices A.4 and B.2.5. HAIP 1.0, section 5.3.1.
- **Rows:** ISO5-8.3.2.1.2.2-01, ISO5-8.3.2.1.2.2-02, ISO5-8.3.2.1.2.2-21, ISO5-8.3.2.1.2.3-01, ISO5-8.3.2.1.2.3-02, VP-8.1-04, VP-8.5-01, VP-15.1-01, VP-15.9.2-04, VP-A.4-01, VP-A.4-03, VP-B.2.5-01, HAIP-5.3.1-02 and HAIP-5.3.1-03.
- **Kind:** question.
- **Answers:** By HAIP 1.0, section 5.3.1, each mdoc returned is in a `DeviceResponse` of its own. By ISO/IEC 18013-5:2021, clause 6.3.2.1, one response of device retrieval can have several documents. This does not say what a VP Token can have. By OpenID4VP 1.0, section 15.1, the Holder should have the consent of the user before it returns an error. This bears on codes that say what the user refused. By Appendix A.4, on the Digital Credentials API a protocol error is an object of its own with an error code of section 8.5, outside any `DeviceResponse`.
- **Question:** A `DeviceResponse` can have no document, a `status` that reports an error, and codes for what it does not return. OpenID4VP 1.0 has its own errors, and its query is not a device request. Does the Holder ever put `documentErrors`, `errors` or a `status` other than 0 in the `DeviceResponse` of a VP Token? They can tell the Verifier what the user has or refused. What does the Verifier do when it receives one of them, or a `DeviceResponse` with no document or with more than one?
- **State:** open.

## OP-32: a data element that is repeated in a document

- **Texts:** ISO/IEC 18013-5:2021, clauses 7.2.1, 8.3.2.1.2.2, 9.1.2.4, 9.1.3.4 and 9.3.1.
- **Rows:** ISO5-8.3.2.1.2.2-04, ISO5-8.3.2.1.2.2-08, ISO5-8.3.2.1.2.2-11, ISO5-8.3.2.1.2.2-20, ISO5-9.1.3.4-16 and ISO5-9.1.3.4-17.
- **Kind:** question.
- **Answers:** By clauses 9.1.2.4 and 9.1.3.4, `deviceSigned` has only the data elements that the issuer authorises in `KeyAuthorizations`. By clause 9.3.1, the Verifier checks the digest of every `IssuerSignedItem` that it receives, the repeated ones too. By clause 7.2.1, the data elements of a driving licence that the standard defines are only in the part that the issuer signs. This is for one document type.
- **Question:** The Holder returns no two `IssuerSignedItem` with the same identifier in one namespace. What does the Verifier do when it receives them? The same data element can also be in `issuerSigned` and in `deviceSigned`, with two values. May the Holder return both, and which one does the Verifier take?
- **State:** open.

## OP-33: which encoding of the handover the two roles hash

- **Texts:** section 17, and Appendices B.2.6.1 and B.2.6.2. ISO/IEC 18013-5:2021, clauses 8.1 and 9.1.5.1. RFC 8949, sections 4.1 and 4.2.
- **Rows:** VP-B.2.6.1-06, VP-B.2.6.2-06, ISO5-8.1-03, ISO5-8.1-04, ISO5-8.1-05, ISO5-9.1.5.1-01 and ISO5-9.1.5.1-02.
- **Kind:** question.
- **Answers:** By ISO/IEC 18013-5:2021, clause 8.1, the structures of that standard have the shortest integers and lengths, and no item of indefinite length. The `SessionTranscript` of clause 9.1.5.1 is one of them. By RFC 8949, section 4.1, the preferred serialization has the shortest lengths, and a definite length where it is known, and neither the encoder nor the decoder has to enforce it. By section 4.2, a protocol that needs one encoding defines it. The examples of Appendices B.2.6.1 and B.2.6.2, which are not normative, have the shortest lengths and no item of indefinite length.
- **Question:** The handover has the hash of `OpenID4VPHandoverInfo` or of `OpenID4VPDCAPIHandoverInfo` encoded in CBOR. Appendices B.2.6.1 and B.2.6.2 define these two structures and name no form of the encoding, and CBOR has more than one for the same array. Each role computes the hash on its own, and the two differ when the encodings do. Is the encoding with the shortest definite lengths the only one that the Holder uses and the Verifier accepts?
- **State:** open.

## OP-34: which key of the Verifier gives the key of the device MAC

- **Texts:** sections 5.1 and 8.3, and Appendices B.2.2, B.2.5, B.2.6.1 and B.2.6.2. HAIP 1.0, sections 5 and 7. ISO/IEC 18013-5:2021, clauses 9.1.1.4, 9.1.3.3, 9.1.3.4, 9.1.3.5, 9.1.5.1 and 9.1.5.2. RFC 7517, sections 4.2 and 4.4.
- **Rows:** VP-5.1-06, VP-B.2.2-07, VP-B.2.2-09, VP-B.2.2-10, VP-B.2.5-02, VP-B.2.6.1-03, VP-B.2.6.2-03, VP-8.3-02, VP-B.2.6.1-10, VP-B.2.6.2-11, ISO5-9.1.3.4-03, ISO5-9.1.3.4-04, ISO5-9.1.3.4-05, ISO5-9.1.3.5-01, ISO5-9.1.3.5-03, ISO5-9.1.3.5-04, ISO5-9.1.3.5-09, ISO5-9.1.5.1-04, ISO5-9.1.5.2-04, ISO5-9.1.5.2-06, ISO5-9.1.5.2-07, ISO5-9.1.5.2-10, HAIP-5-10 and HAIP-5-15.
- **Kind:** question.
- **Answers:** By ISO/IEC 18013-5:2021, clause 9.1.3.5, the key of the MAC comes from a key agreement between the key of the device and the ephemeral key of the reader, `EReaderKey`. By clause 9.1.3.4, a reader supports the MAC and the signature, and a key of the device serves for one of the two only. By clause 9.1.5.2, a reader supports every curve of the standard. Ed25519 and Ed448 serve for signatures only, so a key of the device on one of them cannot give a MAC. `EReaderKey` has the uncompressed form on a curve with two coordinates. By clause 9.1.3.5, the salt of the derivation is the hash of `SessionTranscriptBytes`, so the key of the MAC depends on the handover even when `EReaderKeyBytes` is null. In the structure of clause 9.1.5.1, `EReaderKeyBytes` also ties the key of the reader to what the device authenticates, and null does not. By Appendices B.2.6.1 and B.2.6.2, the handover has the thumbprint of the key that encrypts the response, so it ties that key, and no other key of `jwks`. By clause 9.1.1.4, the reader generates `EReaderKey` on the curve that the mdoc has named in the engagement. With OpenID4VP the Verifier sends its keys before it knows the curve of the key of the device. By a note of clause 9.1.3.3, the MAC is better for the privacy of the holder, who can deny it, because the reader could have made it. The same note says that not every environment that holds the key of a device can calculate one. By OpenID4VP 1.0, section 5.1, `jwks` in `client_metadata` can have keys that the Holder needs to build a presentation, beside those that encrypt the response. This points to `jwks`, and does not say which key of the set serves for the MAC. By Appendix B.2.2, the Verifier can offer `DeviceMac`, with a value for each curve. By Appendices B.2.6.1 and B.2.6.2, `EReaderKeyBytes` is null. By HAIP 1.0, section 5, the Verifier supplies ephemeral keys for the encryption of the response, specific to each request. By its section 7, every Verifier supports ECDSA with P-256 and SHA-256 for `deviceSignature`, and the section does not name `deviceMac`. An example of Appendix B.2.2, which is not normative, has a Verifier that supports `DeviceMac` with a key from ECDH on P-256, and does not say which key of the Verifier serves. By OpenID4VP 1.0, section 8.3, every key for the encryption of the response has `alg`. By RFC 7517, section 4.4, that parameter names the algorithm intended for the key. By its section 4.2, the value `enc` of `use` is also for a key that serves for a key agreement.
- **Question:** With OpenID4VP, which public key of the Verifier does the Holder use for the key agreement of `DeviceMac`? If it is the key that encrypts the response, its curve has to be that of the key of the device. HAIP 1.0 requires the support of P-256 only for that encryption. If the key is not determined, can the engines offer and use `DeviceMac` in the two flows of OpenID4VP?
- **State:** open.

## OP-35: what the algorithms in `vp_formats_supported` mean for the other role

- **Texts:** sections 5.1, 6.4.1, 8.5, 8.6, 10.1 and 11.1, and Appendix B.2.2. HAIP 1.0, section 7. ISO/IEC 18013-5:2021, clauses 9.1.2.4, 9.1.3.4, 9.1.3.5, 9.1.3.6 and 9.1.5.2.
- **Rows:** VP-5.1-13, VP-8.5-09, VP-8.5-12, VP-8.6-04, VP-B.2.2-03 to VP-B.2.2-09, ISO5-9.1.2.4-39 to ISO5-9.1.2.4-44, ISO5-9.1.3.4-04, ISO5-9.1.3.4-05, ISO5-9.1.3.5-19, ISO5-9.1.3.6-09 to ISO5-9.1.3.6-13, and ISO5-9.1.5.2-07.
- **Kind:** question.
- **Answers:** Appendix B.2.2 says when a credential meets each of the two parameters. Section 8.5 gives `vp_formats_not_supported` when the Holder supports none of the formats that the Verifier requests. By HAIP 1.0, section 7, every Verifier supports ECDSA with P-256 and SHA-256 for the signature of the device, and each party should say in its metadata which other algorithms it supports. The same section assumes that a Verifier determines in advance the algorithms of its ecosystem. By ISO/IEC 18013-5:2021, clause 9.1.2.4, a reader supports every algorithm and curve that the clause lists for the signature of the issuer. By clauses 9.1.3.4 and 9.1.5.2, it supports the MAC, the signature and every curve of the standard for the device.
- **Question:** When no credential of the Holder meets `issuerauth_alg_values` or `deviceauth_alg_values` of the Verifier, does the Holder return none, and with which error, or may it return one? When one of the parameters is absent, does the Holder take every algorithm as accepted, or only those that a source requires of every Verifier? Does the Verifier discard a presentation whose algorithm its policy accepts and its metadata do not list?
- **State:** open.

## OP-36: what the absence of `intent_to_retain` means

- **Texts:** section 6.3 and Appendix B.2.4. ISO/IEC 18013-5:2021, clause 8.3.2.1.2.1.
- **Rows:** VP-B.2.4-01 and VP-B.2.4-02.
- **Kind:** question.
- **Answers:** In the device request of ISO/IEC 18013-5:2021, clause 8.3.2.1.2.1, every data element has `IntentToRetain`. The verifier does not retain a data element without the value true, and the rule covers digests, signatures and derived data. To retain is to store for longer than the transaction needs. The clause is on the device request, and Appendix B.2.4 takes the meaning of the variable from it.
- **Question:** Appendix B.2.4 makes the parameter optional and gives no default value. Does its absence mean that the Verifier does not retain the data element, or that it has not said so? What does the Holder tell the application, which may show it to the user? Is the Verifier bound by the rule of the clause on retention in the two flows of OpenID4VP?
- **State:** open.

## OP-37: which rules on the issuer's data and certificates the Verifier checks

- **Texts:** ISO/IEC 18013-5:2021, clauses 8.1, 9.1.2.4, 9.1.2.5, 9.3.1, 9.3.3, B.1.1, B.1.2, B.1.4, B.2 and B.3.1. RFC 5280, sections 4.2 and 6.1.
- **Rows:** ISO5-8.1-07, ISO5-9.3.1-01, ISO5-9.1.2.4-10, ISO5-9.1.2.4-11, ISO5-9.1.2.4-16, ISO5-9.1.2.4-17, ISO5-9.1.2.4-20, ISO5-9.1.2.4-22, ISO5-9.1.2.4-24, ISO5-9.1.2.4-28, ISO5-9.1.2.4-30, ISO5-9.1.2.4-32, ISO5-9.1.2.4-33, ISO5-9.1.2.4-38, ISO5-9.1.2.4-39, ISO5-9.1.2.4-40 to ISO5-9.1.2.4-43, ISO5-9.1.2.4-46, ISO5-9.1.2.5-01, ISO5-9.1.2.5-02, ISO5-9.1.2.5-05, ISO5-9.1.2.5-09, ISO5-9.1.2.5-10, ISO5-9.3.3-08, ISO5-B.1.1-06, ISO5-B.1.1-10, ISO5-B.1.1-20, ISO5-B.1.1-21, ISO5-B.3.1-04 and the rows of clauses B.1.2, B.1.4 and B.2.
- **Kind:** question.
- **Answers:** Clause 9.3.1 lists the steps of the inspection. They are the certificate, the signature, the digests, the document type and the times. Clause 9.3.3 adds the path validation of RFC 5280, the country, and the state or province when both certificates have it. By RFC 5280, section 6.1, the path validation does not check that a certificate conforms to the profiles of sections 4 and 5 of that RFC, and the section recommends against such a check as part of it. It does not speak of the profiles of others. An application can limit the valid paths further. By section 4.2, a certificate with a critical extension that is not recognised is rejected. The example of clause B.3.1 checks the extended key usage too, and rejects a certificate with a recognised extension that cannot be processed. By clause 8.1, no map has a repeated key, and [OP-29](#op-29-what-a-decoder-does-with-cbor-that-breaks-the-encoding-rules) asks what a decoder does with one. Two items of the response with the same `DigestID` are another case.
- **Question:** The issuer has to follow other rules, which the inspection does not name. Examples are the version, a `validFrom` before `signed`, a time with a fraction, a curve that does not go with the algorithm, a random value of fewer than 16 bytes, a repeated `DigestID`, or a certificate that departs from its profile. Does the Verifier reject the data of an issuer that breaks one? For `stateOrProvinceName`, clause B.1.1 requires it in the certificate when the root has it, and the check of clause 9.3.3 passes when only the root has it. Which one does the Verifier follow?
- **State:** open.

## OP-38: whether the profiles of Annex B hold for every document type

- **Texts:** ISO/IEC 18013-5:2021, clauses 6.3.1, 6.3.3, B.1.1, B.1.4 and B.3.1. OpenID4VP 1.0, Appendix B.2. HAIP 1.0, section 5.
- **Rows:** ISO5-6.3.3-09, ISO5-B.1.1-01, ISO5-B.1.1-09, ISO5-B.1.1-22, ISO5-B.1.4-30, ISO5-B.3.1-02 and HAIP-5-17.
- **Kind:** question.
- **Answers:** By clause 6.3.3, the profiles of Annex B apply. By clause B.1.1, they are mandatory for driving licences, their readers and their issuers, and the object identifier of the extended key usage is for signing driving licences. By OpenID4VP 1.0, Appendix B.2, the format serves any document type. By a note of clause 6.3.1, other mobile documents can use the protocols of the standard. The note does not speak of certificates. HAIP 1.0, section 5, names the list of roots of the standard and the trusted lists of ETSI among the means of trust, so a root can come from outside the infrastructure of Annex B.
- **Question:** An issuer of another document type can use certificates with another profile and another extended key usage. Does the Verifier apply the profile of clause B.1.4 to every document type, or does the application say which profile and which extended key usage go with a document type?
- **State:** open.

## OP-39: how the Verifier learns that a certificate of the issuer is revoked

- **Texts:** ISO/IEC 18013-5:2021, clauses 9.3.1, 9.3.3, B.1.4, B.1.9, B.2 and B.3.2. RFC 5280, sections 6.1.3 and 6.3.3. OpenID4VP 1.0, section 8.6.
- **Rows:** ISO5-9.3.3-02, ISO5-9.3.3-06, ISO5-9.3.1-02, ISO5-B.1.1-18, ISO5-B.1.1-19, ISO5-B.3.2-01, ISO5-B.3.2-06, ISO5-B.3.2-05 and VP-8.6-07.
- **Kind:** question.
- **Answers:** By clause 9.3.3, whoever validates a certificate has access to information on revocation. By RFC 5280, section 6.1.3, the path validation requires that the certificate is not revoked at the current time, and the status may come from a list, from other status information or from outside the protocol. In the example of clause B.3.2, the list may be a stored one, and the status is undetermined when the list is not available or not valid. By RFC 5280, section 6.3.3, a stored list whose date for the next one has passed is replaced with a current one. By clause B.1.9, a certificate of its own signs the answers of OCSP. By OpenID4VP 1.0, section 8.6, the checks on revocation that the policy of the Verifier requires are part of the validation. [OP-11](#op-11-how-the-holder-learns-that-a-certificate-of-the-verifier-is-revoked) asks the same of the Holder.
- **Question:** The transport is outside the engines, so the application fetches a list or an OCSP answer. Does the engine verify it, or does it take from the application the status of the certificate? Does the Verifier reject the data when the status is undetermined, or when the date for the next list has passed and no newer one is available?
- **State:** open.

## OP-40: what the Verifier does with the other certificates of `x5chain`

- **Texts:** ISO/IEC 18013-5:2021, clauses 9.1.2.4, 9.3.3, B.1.1, B.1.2, B.1.3 and B.1.4. RFC 5280, section 6.1. RFC 9360, section 2.
- **Rows:** ISO5-9.1.2.4-48, ISO5-B.1.1-10, ISO5-B.1.1-11, ISO5-B.1.1-12 and ISO5-9.3.3-06.
- **Kind:** question.
- **Answers:** By clause B.1.1, the first certificate is that of the signer, and a Verifier that uses the roots of the issuers only does not need the others. By clause B.1.4, the root issues the certificate of the signer, so no certificate stands between the two. By clause B.1.3, a link certificate leads from an old root to a new one. By clause B.1.2, a root has a path length of zero, and the example of clause B.3.1 takes zero as its input. By RFC 9360, section 2, the certificates of `x5chain` are untrusted input, and one that is signed with its own key does not become a trust anchor without a confirmation from elsewhere. The certificates propose a path, and the party that relies on them builds it.
- **Question:** Does the Verifier ignore every certificate after the first, or does it build a path through them, such as from a root that it trusts, through a link certificate, to the certificate of the signer? Does it reject an `x5chain` that has the root, which clause B.1.1 does not allow?
- **State:** open.

## OP-41: the certificate of the signer in the unprotected header

- **Texts:** ISO/IEC 18013-5:2021, clause 9.1.2.4. RFC 9360, section 2.
- **Rows:** ISO5-9.1.2.4-38 and ISO5-9.1.2.4-46.
- **Kind:** conflict.
- **Answers:** RFC 9360 is the published form of the text that the standard cites without a number, as ADR-0008 says.
- **Question:** Clause 9.1.2.4 puts `x5chain` in the unprotected header, recommends that the protected header have only `alg`, and makes `external_aad` empty. RFC 9360, section 2, allows `x5chain` in the unprotected header, and requires that COSE protect the integrity of the certificate of the signer, for example with its hash in the protected header or with the certificate in `external_aad`. A structure that follows the recommendation too protects it in no such way. The signature then says which key signed, and not which certificate of that key. An issuer that departs from the recommendation can put `x5t`, the hash of the certificate, in the protected header, and the signature then covers it. Does the Verifier accept a structure that does not protect the certificate, and does a second certificate for the same key change what it accepts? Does it check an `x5t` in the protected header when there is one?
- **State:** open.

## OP-42: whether HAIP 1.0 requires what OpenID4VP 1.0, section 14.3, recommends

- **Texts:** sections 5.2, 13.3, 14.3.1, 14.3.2 and 14.3.3. HAIP 1.0, section 5.1.
- **Rows:** HAIP-5.1-05, VP-5.2-11, VP-5.2-12, VP-14.3.1-01, VP-14.3.1-02, VP-14.3.1-03, VP-14.3.2-01 and VP-14.3.3-01.
- **Kind:** ambiguity.
- **Answers:** In the design of section 13.3, given as one possible, every request has `state`, and the Response URI checks it.
- **Question:** HAIP 1.0, section 5.1, requires that the security considerations of section 14.3 be applied. That section has requirements, and also a recommendation: the Verifier should check that the `state` it receives belongs to a recent request. Does the profile turn the recommendation into a requirement? If it does, every request of the flow with redirects needs `state`, which section 5.2 requires only in some cases.
- **State:** open.

## OP-43: a signed request whose certificates break the rules of HAIP 1.0

- **Texts:** sections 5.9.3 and 8.5. HAIP 1.0, section 5. RFC 7515, section 4.1.6. RFC 5280, section 6.1.
- **Rows:** HAIP-5-05, HAIP-5-06, HAIP-5-07, VP-5.9.3-34, VP-5.9.3-35 and VP-8.5-06.
- **Kind:** question.
- **Answers:** HAIP 1.0, section 5, states the two rules for the request, and does not say what the Holder does. By RFC 5280, section 6.1, the trust anchor is an input of the validation, and a trust anchor in the form of a self-signed certificate is not part of the path that is validated. By RFC 7515, section 4.1.6, each certificate after the first certifies the one before it, the recipient validates the chain by RFC 5280, and any failure makes it invalid. By OpenID4VP 1.0, section 8.5, a request that breaks the rules of its Client Identifier Prefix gets the error `invalid_request`.
- **Question:** Does the Holder reject a request whose `x5c` has the certificate of the trust anchor, or does it ignore that certificate and validate the rest? Does it reject a request whose signer has a self-signed certificate, even when the application gives that certificate as a trust anchor? On the other side, does the engine of the Verifier check the two rules on the chain that the application supplies, and refuse to build the request?
- **State:** open.

## OP-44: how the Verifier knows that the flow is on one device, and that the redirection does not come

- **Texts:** sections 5.7, 8.2, 13.3 and 14.2. HAIP 1.0, section 5.1.
- **Rows:** HAIP-5.1-06, HAIP-5.1-07, HAIP-5.1-08, HAIP-5.1-10, HAIP-5.1-11, VP-5.7-01, VP-8.2-16, VP-8.2-24 and VP-14.2-02.
- **Kind:** question.
- **Answers:** By section 14.2, once it has returned a redirect URI, the Response URI gives the response only to a frontend that passes the Response Code. Without the redirection, the response is not released. By the same section, the protection of the redirection does not work between two devices, nor on one device when the Holder opens another browser than the one of the session. By section 13.3, when the Response URI gives no `redirect_uri`, the Verifier asks it for the response until the response is there.
- **Question:** The rules of HAIP 1.0 on the redirection hold in the flow on one device. The same request can be opened on the device that shows it or on another. Does the application tell the engine which flow it is, before the request or when the response arrives? The Verifier rejects the presentations when the Holder does not follow the redirection. When does it conclude this: after a time that the application sets, or when the transaction ends?
- **State:** open.

## OP-45: how the Holder knows whether a key of the device signs or gives a MAC

- **Texts:** ISO/IEC 18013-5:2021, clauses 9.1.2.4, 9.1.3.4 and 9.1.5.2. OpenID4VP 1.0, Appendix B.2.2.
- **Rows:** ISO5-9.1.3.4-02, ISO5-9.1.3.4-03, ISO5-9.1.5.2-04, ISO5-9.1.5.2-06, ISO5-9.1.2.4-14, ISO5-9.1.2.4-18, and VP-B.2.2-06 to VP-B.2.2-09.
- **Kind:** question.
- **Answers:** By clause 9.1.3.4, one key never produces both in its lifetime. By clause 9.1.5.2, a key on Ed25519 or Ed448 can only sign, and one on X25519 or X448 can only give a MAC. A key on another curve can do either. By Appendix B.2.2, the Verifier can say in `deviceauth_alg_values` which of the two it accepts. By clause 9.1.2.4, `KeyAuthorizations` covers the data elements that the key may sign or authenticate with a MAC, and does not tell the two apart. `KeyInfo` may have further information on the key.
- **Question:** The life of a key is longer than a transaction, and one engine sees one transaction. Does the application give the use of the key with the credential, or does the first use fix it, and who records it? What does the Holder do when the Verifier accepts only the use that the key does not have: is the credential one that does not match?
- **State:** open.

## OP-46: which rules on the authentication of the mdoc the Verifier checks

- **Texts:** ISO/IEC 18013-5:2021, clauses 9.1.3.4, 9.1.3.5, 9.1.3.6 and 9.1.5.2. RFC 8152, sections 8.1, 8.2, 13.1 and 13.1.1.
- **Rows:** ISO5-9.1.3.3-03, ISO5-9.1.3.4-09, ISO5-9.1.3.4-01, ISO5-9.1.3.4-03, ISO5-9.1.3.5-13, ISO5-9.1.3.5-17, ISO5-9.1.3.5-19, ISO5-9.1.3.6-02, ISO5-9.1.3.6-04, ISO5-9.1.3.6-08, ISO5-9.1.3.6-09 to ISO5-9.1.3.6-13, ISO5-9.1.5.2-08, ISO5-9.1.5.2-09, ISO5-9.1.5.2-12 and ISO5-9.1.5.2-15.
- **Kind:** question.
- **Answers:** By clause 9.1.3.4, the Verifier validates the signature or the MAC, and the authorisation of the key. By clause 9.1.5.2, it should ignore the optional parameters of a `COSE_Key` other than `x`, `y` and `crv`. By RFC 8152, section 13.1, an application checks that the curve and the key type of a key are consistent, and rejects the key when they are not. By its section 8.1, a key that verifies a signature with ECDSA has the key type EC2. When the key has `alg`, it has to match the algorithm of the signature, and when it has `key_ops`, it has to include `verify`. Those are two of the parameters that clause 9.1.5.2 recommends ignoring. By section 8.2, the same two checks hold for EdDSA. By section 13.1, Ed25519 and Ed448 have the key type OKP. By its section 13.1.1, a key of the type EC2 can have the compressed form.
- **Question:** The Holder and the issuer have to follow other rules, which the validation does not name. Examples are a payload that is not null, a second element in the protected header, or an algorithm that does not go with the curve of the key. Does the Verifier reject the presentation when one is broken and the signature or the MAC is correct? Does it check `alg` and `key_ops` in the key of the device, or ignore them? Does it accept that key in the compressed form? The Verifier cannot see that a key served for both a signature and a MAC, unless it receives the two. Does it look for this case? [OP-37](#op-37-which-rules-on-the-issuers-data-and-certificates-the-verifier-checks) asks the same of the data of the issuer.
- **State:** open.

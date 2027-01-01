# Open points

This document records what the texts read so far do not settle: an ambiguity in a source, a conflict between two statements, or a question that a source leaves open. It is for those who write the matrix and the decision records. The [matrix format](README.md#open-points) says when an entry is made and what closes it.

Section numbers without a source are of OpenID4VP 1.0.

## OP-01: whether a request can leave `response_mode` out

- **Texts read:** sections 5.2, 5.4 and 5.6, and HAIP 1.0, sections 5.1 and 5.2.
- **Rows:** VP-5.2-08, VP-5.6-04 and VP-5.6-05.
- **Kind:** ambiguity.
- **Question:** Section 5.2 requires `response_mode` in every request. Section 5.6 gives a default for a request that does not supply it, and two examples of section 5.4 leave it out. Does the Holder reject a request without `response_mode`, or does it apply the default `fragment`? HAIP 1.0, sections 5.1 and 5.2, requires `direct_post.jwt` with redirects and `dc_api.jwt` on the Digital Credentials API, so a request that relies on the default does not meet the baseline. VP-5.6-04 is excluded, so the engines do not return a response with `fragment`, and the part of VP-5.6-05 on the default does not arise for them. What the specification means still decides whether such a request is valid. The texts read do not answer.
- **State:** open.

## OP-02: whether HAIP 1.0 leaves `scope` available

- **Texts read:** sections 5.1, 5.2 and 5.5, and HAIP 1.0, sections 3 and 5.
- **Rows:** VP-5.1-01, VP-5.2-06, VP-5.2-07 and VP-5.5-01.
- **Kind:** ambiguity.
- **Question:** A Verifier can request presentations with `dcql_query` or with a `scope` that stands for a DCQL query. HAIP 1.0, section 5, requires the query and the response as section 6 defines them, and its section 3 keeps an option of the profiled specification optional unless it says otherwise. Does the requirement of section 5 rule `scope` out, or does a `scope` that stands for a DCQL query meet it? The texts read do not answer.
- **State:** open.

## OP-03: `client_metadata` from a Verifier whose metadata the Holder knows

- **Texts read:** sections 5.1, 5.9.2, 5.9.3 and 8.5, and HAIP 1.0, section 5.
- **Rows:** VP-5.1-14, VP-5.9.2-02 and VP-5.9.3-37.
- **Kind:** conflict.
- **Question:** Section 5.1 lets authoritative data from another source prevail over `client_metadata`, so the request goes on. Section 8.5 gives the error `invalid_client` to a request that holds `client_metadata` when the Holder knows the metadata of that Client Identifier, those of a Verifier registered in advance included. With the prefix `x509_hash`, which HAIP 1.0 requires for signed requests, section 5.9.3 has the Holder take all the metadata except the public key from `client_metadata`, and names no other source. Which of the three statements prevails? The texts read do not say.
- **State:** open.

## OP-04: how far the Holder validates the parameters of a request

- **Texts read:** sections 5 to 5.3, 5.10.1, 6 to 7.2.1, 8.3 and 8.5, and Appendix A.2. RFC 6749, sections 4.1.1 and 4.1.2.1. RFC 9101, section 6.3.
- **Rows:** VP-5-01, VP-5.10.1-04, VP-5.10.1-11 and those in the table below.
- **Kind:** question that the source leaves open.
- **Settled:** The Holder checks that the required parameters are present and valid.
  - In the flow with redirects, RFC 6749, section 4.1.1, says so, and RFC 9101, section 6.3, says it for a Request Object.
  - On the Digital Credentials API, it follows from Appendix A.2, which refers to section 5, which follows RFC 6749. This holds for an unsigned request too. RFC 9101, section 6.3, concerns the signed ones. The analysis of Appendix A, in #14, is to confirm this reading.
  - For a `response_mode` that is absent, see [OP-01](#op-01-whether-a-request-can-leave-response_mode-out).
  - RFC 9101, section 6.3, requires an error when the validation fails. [OP-06](#op-06-whether-the-holder-answers-when-it-stops-a-request) asks whether the Holder sends one.
- **Question:** Does this check extend to the optional parameters and to the values inside a parameter? The texts read do not answer in general.
- **State:** open.

The table lists cases to decide. The list is not complete, and a later analysis may answer some of them.

| Parameter | Case to decide | Rows |
| --- | --- | --- |
| `dcql_query` | It is a JSON object, but a value inside it is not one that section 6 allows. Section 6 requires the Holder to ignore a property that it does not know, and recommends that it ignore a second Claims Query for the same claim. It does not say what the Holder does with an empty array, a repeated `id`, `claim_sets` without `claims`, or an identifier in `claim_sets` or `options` that names nothing. For a pointer that is not valid, see [OP-15](#op-15-what-an-error-in-a-claims-path-pointer-means-for-the-query) | VP-5.1-01, VP-5.1-40, VP-6-02, VP-6-04, VP-6.1-04, VP-6.1-18, VP-6.1-19, VP-6.2-03, VP-6.3-05, VP-6.4.1-07 |
| `client_metadata` | It is not a JSON object in UTF-8 | VP-5.1-03, VP-5.1-04 |
| `jwks` | It is not a JSON Web Key Set, it has no key, a key has no `kid`, or two keys have the same one. Section 8.3 provides for a chosen key with or without a `kid` | VP-5.1-06, VP-5.1-08 |
| `encrypted_response_enc_values_supported` | It is an empty array, or has an element that is not a string | VP-5.1-09 |
| `vp_formats_supported` | It is absent and the Holder has no other way to learn it, or it is malformed | VP-5.1-13 |
| `request_uri_method` | It is present without `request_uri` | VP-5.1-21 |
| `transaction_data` | It is an empty array, or an element is not the base64url encoding of a JSON object | VP-5.1-23 |
| `verifier_info` | It is an empty array, one of its objects lacks `format` or `data` or has one of the wrong type, or `credential_ids` is empty or names no Credential Query | VP-5.1-30, VP-5.1-32, VP-5.1-34, VP-5.1-37, VP-5.1-38 |
| `state` | It is present where it is optional, and has a character outside the set allowed | VP-5.2-12, VP-5.2-13 |

## OP-05: which value of `aud` the Holder accepts

- **Texts read:** sections 5 and 5.8, and Appendix A.3.2.1. RFC 9101, section 4. RFC 7519, section 4.1.3.
- **Rows:** VP-5-07, VP-5.8-01 and VP-5.8-02.
- **Kind:** ambiguity.
- **Question:** By RFC 7519, the Holder rejects a Request Object whose `aud` is present and does not identify it. Which value identifies it is not clear. With Dynamic Discovery, `aud` equals "the `iss` (issuer) claim value", and the texts read do not say whose claim it is. RFC 9101 recommends the issuer identifier of the authorization server, which here is the Holder. The claim `iss` of the Request Object names the Verifier instead, and section 5 tells the Holder to ignore it. They do not say two more things: what the Holder does when `aud` is absent, and which of the two values applies to a signed request on the Digital Credentials API, whose example in Appendix A.3.2.1 has no `aud`.
- **State:** open.

## OP-06: whether the Holder answers when it stops a request

- **Texts read:** sections 5, 5.10.1, 5.10.2, 15.1, 15.4.1 and 15.9.2, and Appendix A.4. RFC 9101, sections 6.1 to 6.3 and 7. RFC 6749, section 4.1.2.1.
- **Rows:** VP-5-05, VP-5.10.1-04, VP-5.10.1-06, VP-5.10.1-10, VP-5.10.2-01, VP-15.1-01, VP-15.4.1-03, VP-15.9.2-02, VP-15.9.2-03 and VP-15.9.2-04.
- **Kind:** ambiguity.
- **Settled:** Section 15.1 recommends the consent of the user before the Holder returns any error, in every flow. Section 15.4.1 recommends an interaction of the user before any response to a request with `values`. On the Digital Credentials API, the Holder returns a response or the flow is cancelled, by Appendix A.4. By section 15.9.2, it can cancel the flow instead of returning an error, and it should not return one without an interaction of the user, or before the consent of the user when the request matches values or chooses issuers. The analysis of Appendix A, in #14, is to confirm how this fits with the statements that require a particular error, such as VP-5.1-24.
- **Question:** With redirects, OpenID4VP 1.0 has the Holder stop when `typ` is wrong, when `wallet_nonce` or `client_id` does not match, or when the Request URI answers with an error. Section 5.10.1 also requires the processing of RFC 9101, which requires an error to the client when the decryption, the signature, the Client Identifier or the validation of the request fails. RFC 9101 defines `invalid_request_object` and, for a `request_uri` that returns an error, `invalid_request_uri`. Does the Holder end without an answer, or return an error? When an error is required and the user does not consent to it, which of the two prevails? To which address, when the request that holds the address has not been authenticated? By RFC 6749, for a redirection address or a `client_id` that is absent or not valid, the server should tell the user, and must not redirect automatically to the address that is not valid. The texts read do not answer the rest.
- **State:** open.

## OP-07: an object of `verifier_info` that fails its validation

- **Texts read:** sections 5.1, 5.11 and 5.11.1.
- **Rows:** VP-5.1-35, VP-5.1-36 and VP-5.11.1-02.
- **Kind:** ambiguity.
- **Question:** Section 5.11.1 lets the Holder ignore or reject an object whose proof of possession fails. The texts read do not say whether to reject the object is also to reject the request, or whether the same choice applies when the signature or the binding that section 5.1 requires fails.
- **State:** open.

## OP-08: the method `post` with a Client Identifier Prefix that rules signing out

- **Texts read:** sections 5.9.3, 5.10 and 5.10.1, and HAIP 1.0, sections 5 and 5.1.
- **Rows:** VP-5.9.3-05, VP-5.10-12 and VP-5.10.1-02.
- **Kind:** conflict.
- **Question:** Section 5.10 says what the Holder leaves out of its request to the Request URI when the prefix rules signed Request Objects out. Section 5.10.1 requires every answer to that request to be a signed Request Object. Section 5.9.3 says that a request with the prefix `redirect_uri` cannot be signed. Can a Verifier with such a prefix use `post` at all? The texts read do not answer. The case does not arise for the engines. HAIP 1.0 requires signed requests with redirects, and the rows of the prefix `redirect_uri` are excluded, as VP-5.10-12 is.
- **State:** open.

## OP-09: whether the Holder can accept a signed request on the Digital Credentials API without validating it

- **Texts read:** sections 5 and 5.9.3, and Appendices A.2 and A.3.2. HAIP 1.0, sections 5 and 5.2. RFC 9101, section 6.2.
- **Rows:** VP-5.9.3-01, VP-5.9.3-32, VP-5.9.3-34, VP-5.9.3-35 and VP-5.9.3-37.
- **Kind:** conflict.
- **Question:** On the Digital Credentials API, section 5.9.3 lets the Holder decide whether it validates the signature by the rules of the prefix, and says that a profile can bear on the decision. RFC 9101, section 6.2, requires the validation of the signature of every signed Request Object. It reaches this API through Appendix A.2, which refers to section 5, which takes the Request Object from RFC 9101. Appendix A.2 also has the Holder use `client_id` to authenticate the Verifier through the signature, or to retrieve its metadata. HAIP 1.0, section 5, requires the Holder to accept the prefix `x509_hash` for signed requests. Its section 5.2 requires support for signed requests, and notes that the Holder can validate them. Is the validation required, or does the choice remain? If it remains, how does the Holder treat the `client_id` and the metadata of a request that it has not validated? The texts read do not answer.
- **State:** open.

## OP-10: whether the claim `sub` of a Verifier Attestation JWT holds the prefix

- **Texts read:** sections 5.2, 5.9.1, 5.9.3 and 12.
- **Rows:** VP-5.9.3-17 and VP-12-05.
- **Kind:** conflict.
- **Question:** Section 5.9.3 makes `sub` equal to the Client Identifier without the prefix `verifier_attestation`. Section 12 makes it equal to the `client_id`, which by section 5.9.1 includes the prefix. Which of the two applies? The texts read do not say. The case does not arise for the engines, because the rows of this prefix are excluded.
- **State:** open.

## OP-11: how the Holder learns that a certificate of the Verifier is revoked

- **Texts read:** section 5.9.3, and HAIP 1.0, section 5. RFC 7515, section 4.1.6. RFC 5280, sections 6.1.3 and 6.3.3.
- **Rows:** VP-5.9.3-35.
- **Kind:** question that the source leaves open.
- **Question:** The validation of RFC 5280 requires that no certificate of the chain is revoked at the time of the check. The status may come from a list of revoked certificates, from other status information or from outside the protocol, and the search in the lists can end with a status that is not determined. Which of these does the Holder use, and what does it do when the status is not determined? By RFC 7515, section 4.1.6, any failure of the validation makes the chain invalid, but the texts do not say that a status not determined is a failure. HAIP 1.0 leaves the profiles of the certificates outside its scope. The texts read do not answer.
- **State:** open.

## OP-12: whether `meta` can be empty in a query for an mdoc

- **Texts read:** section 6.1 and Appendix B.2.3.
- **Rows:** VP-6.1-08 and VP-6.1-09.
- **Kind:** ambiguity.
- **Question:** Section 6.1 gives a meaning to an empty `meta`: no constraint on the metadata or the validity of the credential. Appendix B.2.3 makes `doctype_value` required in the `meta` of a query for an mdoc. Is a query for an mdoc with an empty `meta` valid, so that an mdoc of any document type matches it, or is it malformed? The texts read do not answer. The analysis of Appendix B.2, in #15, takes it up.
- **State:** open.

## OP-13: whether the Holder can return a credential that does not match `trusted_authorities` or `values`

- **Texts read:** sections 6.1, 6.1.1 to 6.1.1.3, 6.3, 6.4.1 and 6.4.2, and HAIP 1.0, section 5.
- **Rows:** VP-6.1-11, VP-6.1.1-01, VP-6.1.1-03, VP-6.3-09, VP-6.4.1-08, VP-6.4.1-09, VP-6.4.1-13 and VP-6.4.2-04.
- **Kind:** conflict.
- **Question:** Section 6.1 recommends that a returned credential match `trusted_authorities`. Section 6.3 recommends that a claim be returned only when it matches `values`, and section 6.4.1 leaves it to the Holder or the user whether to follow that. Section 6.4.2 forbids the return of a credential that does not match the constraints in `credentials`, and both parameters are inside that array. Is a match recommended or required, for each of the two? HAIP 1.0 requires support for the type `aki` only. What does the Holder do with an element whose type it does not support: does it count as one that does not match, or is it ignored? The texts read do not answer.
- **State:** open.

## OP-14: the matching of `values` when the conversion from CBOR to JSON is not clearly defined

- **Texts read:** sections 6.3 and 6.4.1. RFC 8949, section 6.1.
- **Rows:** VP-6.3-09, VP-6.3-10 and VP-6.4.1-08.
- **Kind:** question that the source leaves open.
- **Question:** For an mdoc, the Holder converts the value to JSON with the advice of RFC 8949, section 6.1, and compares the result with `values`. Section 6.3 leaves the behaviour out of its scope when the conversion is not clearly defined. RFC 8949 gives its advice as not normative, and its result can hide the type of the value: a byte string becomes a string in base64url, and most tags are ignored. Which values does the Holder compare, and does a value that it cannot convert count as one that does not match? The texts read do not answer.
- **State:** open.

## OP-15: what an error in a claims path pointer means for the query

- **Texts read:** sections 6.3, 6.4.1, 6.4.2, 7, 7.2.1 and 8.5.
- **Rows:** VP-7.2.1-01, VP-7.2.1-02, VP-7.2.1-03, VP-6.4.1-05, VP-6.4.1-06 and VP-6.4.1-13.
- **Kind:** ambiguity.
- **Question:** Section 7.2.1 ends the processing of a pointer with an error in two kinds of case: the pointer does not have the form for an mdoc, or the mdoc does not have the namespace or the data element. It does not say what the error ends. When the mdoc lacks the element, the rules of section 6.4.1 can go on: another combination of `claim_sets` may be satisfied, or the credential is not returned. Does the error mean only that the claim is not available? When the pointer does not have the form for an mdoc, does the Holder treat the claim as not available too, or does it reject the request? The texts read do not answer.
- **State:** open.

## OP-16: which characters are alphanumeric in an `id`

- **Texts read:** sections 5.2, 6.1 and 6.3.
- **Rows:** VP-6.1-03 and VP-6.3-04.
- **Kind:** ambiguity.
- **Question:** The `id` of a Credential Query and of a Claims Query has only alphanumeric characters, underscores and hyphens. Sections 6.1 and 6.3 do not limit the letters and the digits to ASCII, as section 5.2 does for `nonce` and `state`. Does the Holder accept others? The texts read do not answer.
- **State:** open.

## OP-17: which Claims Queries point to the same claim

- **Texts read:** sections 6.1, 6.3 and 6.4.
- **Rows:** VP-6.1-17, VP-6.1-18, VP-6.1-20 and VP-6.4-02.
- **Kind:** ambiguity.
- **Question:** Section 6.1 forbids the Verifier to point to the same claim more than once in a single query, and recommends that the Holder ignore the duplicate. Is the query the Credential Query or the whole request? Two Credential Queries of one request can ask for the same credential, and so for the same claim. What does the Holder do when the duplicate has other `values`, or an `id` that `claim_sets` names? The texts read do not answer.
- **State:** open.

## OP-25: a response that shows that a value did not match

- **Texts read:** sections 6.3, 6.4.1, 6.4.2, 8.1 and 15.4.1.
- **Rows:** VP-6.4.1-05, VP-6.4.1-08, VP-6.4.1-09, VP-6.4.2-03, VP-6.4.2-04, VP-15.4.1-01 and VP-15.4.1-02.
- **Kind:** ambiguity.
- **Question:** Section 15.4.1 requires precautions so that the processing of `values` does not leak the value of a claim. Section 6.4.1 has the Holder treat a claim that does not match as one that the credential does not have. It recommends that the Holder return the first combination of `claim_sets` that it can satisfy, and lets it deviate for a reason. When the first combination asks for a claim with `values` and the second leaves that claim out, a response with the second can let the Verifier infer that the value did not match, or that the claim is missing. The inference holds when the Holder is known to return the first combination that it can satisfy. The same can happen with two options of `credential_sets`. Is the consent of the user to the second response a sufficient precaution, or does the Holder return nothing in this case? The texts read do not answer.
- **State:** open.

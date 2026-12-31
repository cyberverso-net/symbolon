# Glossary

This glossary explains the terms used across the Symbolon documentation, for readers who are not specialists in digital identity credentials and the protocols that present them. Each entry gives a short explanation and the source that defines or describes the term, or a note where no normative source exists. Where the source and this explanation differ, the source prevails.

| Term | Explanation | Source |
| --- | --- | --- |
| DCQL | Digital Credentials Query Language. The JSON query with which a Verifier says which credentials and which claims it asks for | OpenID4VP 1.0, section 6 |
| Device request | The message with which a reader asks an mdoc for data elements, by document type. Annex C of ISO/IEC TS 18013-7 uses it, the OpenID4VP flows do not | ISO/IEC 18013-5:2021, 8.3.2.1.2.1 |
| DeviceResponse | The message that carries the disclosed data elements of an mdoc, with the evidence that authenticates them | ISO/IEC 18013-5:2021, 8.3.2.1.2.2 |
| Digital Credentials API | The W3C interface through which a website asks for a credential, and the equivalent interfaces of the platforms for native applications | OpenID4VP 1.0, section 2 |
| HAIP | OpenID4VC High Assurance Interoperability Profile. It selects among the options of OpenID4VP and of other specifications, so that implementations can work together | HAIP 1.0, section 3 |
| Handover | The element of the SessionTranscript that depends on how the transaction was started. OpenID4VP defines one for redirects and one for the Digital Credentials API | ISO/IEC 18013-5:2021, 9.1.5.1; OpenID4VP 1.0, Appendix B.2.6 |
| Holder | The party that has control over credentials and presents them. In Symbolon, also the engine that acts for it | OpenID4VP 1.0, section 2 |
| mdoc | A credential in the mobile document format, first defined for the driving licence and usable for other documents | ISO/IEC 18013-5:2021, 3.2; OpenID4VP 1.0, Appendix B.2 |
| Mobile security object | The structure that the issuer signs in an mdoc. It holds the digests of the data elements, the key of the device and the period of validity | ISO/IEC 18013-5:2021, 9.1.2.4 |
| Nonce | A fresh random value that the Verifier creates for each request, so that a response is bound to that transaction | OpenID4VP 1.0, sections 5.2 and 14.1 |
| Origin | The identifier of the website or application that makes a request, given by the platform and not by the caller | OpenID4VP 1.0, section 2 |
| Selective disclosure | The presentation of only some of the claims of a credential | OpenID4VP 1.0, section 15.4 |
| SessionTranscript | The structure that describes the session. The Holder authenticates it with the response, which binds the response to the session | ISO/IEC 18013-5:2021, 9.1.5.1 |
| Trusted base | Everything that a claim of the project depends on and that the project does not verify | [Trusted base register](design/trusted-base.md) |
| Verifier | The party that requests, receives and checks presentations. In Symbolon, also the engine that acts for it | OpenID4VP 1.0, section 2 |
| Wallet | What the Holder uses to receive, store, present and manage credentials and keys. Symbolon is not a wallet | OpenID4VP 1.0, section 2 |
| Zero-knowledge proof | A proof that a statement about a credential is true, which reveals nothing else about it | No normative source identified. See [ADR-0005](design/adr/0005-keep-two-presentation-modes.md) |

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
| 5.1 | 40 | complete | Section 8.5 gives the errors for some values that are not valid. Its rows come with the analysis of that section |
| 5.2 | 13 | complete | Section 8.5 gives the error for a `scope` that is not valid. Its row comes with the analysis of that section |
| 5.3 | 5 | complete | |
| 5.4 | 1 | complete | The examples of the three ways to send a request, and of a request to the Request URI, are candidate vectors for phase 2. The Request Object passed by value is signed with the prefix `redirect_uri`, which section 5.9.3 does not allow, and its `redirect_uri` is malformed, so it serves only as a negative vector or once corrected |
| 5.5 | 4 | complete | |
| 5.6 | 5 | complete | |
| 5.7 | 1 | complete | |
| 5.8 | 2 | complete | |
| 5.9 | 1 | complete | |
| 5.9.1 | 7 | complete | |
| 5.9.2 | 4 | complete | HAIP 1.0, section 5, requires the prefix `x509_hash` for signed requests. Support for Verifiers registered in advance is an option, and VP-5.9.2-02 stays `applicable` until the supported options are chosen |
| 5.9.3 | 41 | complete | HAIP 1.0, section 5, adds conditions on the certificates of `x5c`. Section 8.5 gives the error for a prefix that is not supported, or whose requirements are not met. Their rows come with the analysis of those sections |
| 5.10 | 14 | complete | |
| 5.10.1 | 11 | complete | |
| 5.10.2 | 1 | complete | |
| 5.11 | 2 | complete | |
| 5.11.1 | 2 | complete | |
| 6 | 0 | partial | Not analysed yet |
| 6.1 | 0 | partial | Not analysed yet |
| 6.1.1 | 0 | partial | Not analysed yet |
| 6.1.1.1 | 0 | partial | Not analysed yet |
| 6.1.1.2 | 0 | partial | Not analysed yet |
| 6.1.1.3 | 0 | partial | Not analysed yet |
| 6.2 | 0 | partial | Not analysed yet |
| 6.3 | 0 | partial | Not analysed yet |
| 6.4 | 0 | partial | Not analysed yet |
| 6.4.1 | 0 | partial | Not analysed yet |
| 6.4.2 | 0 | partial | Not analysed yet |
| 6.4.3 | 0 | partial | Not analysed yet |
| 7 | 0 | partial | Not analysed yet |
| 7.1 | 0 | partial | Not analysed yet |
| 7.1.1 | 0 | partial | Not analysed yet |
| 7.2 | 0 | partial | Not analysed yet |
| 7.2.1 | 0 | partial | Not analysed yet |
| 7.3 | 0 | partial | Not analysed yet |
| 7.4 | 0 | partial | Not analysed yet |
| 8 | 0 | partial | Not analysed yet |
| 8.1 | 0 | partial | Not analysed yet |
| 8.1.1 | 0 | partial | Not analysed yet |
| 8.2 | 0 | partial | Not analysed yet |
| 8.3 | 3 | partial | The first three statements that have a level, as an example of the format |
| 8.3.1 | 0 | partial | Not analysed yet |
| 8.4 | 0 | partial | Not analysed yet |
| 8.5 | 0 | partial | Not analysed yet |
| 8.6 | 0 | partial | Not analysed yet |
| 9 | 0 | partial | Not analysed yet |
| 10 | 0 | partial | Not analysed yet |
| 10.1 | 0 | partial | Not analysed yet |
| 10.2 | 0 | partial | Not analysed yet |
| 11 | 1 | complete | |
| 11.1 | 3 | complete | |
| 12 | 20 | complete | |
| 13 | 0 | partial | Not analysed yet |
| 13.1 | 0 | partial | Not analysed yet |
| 13.1.1 | 0 | partial | Not analysed yet |
| 13.1.2 | 0 | partial | Not analysed yet |
| 13.2 | 0 | partial | Not analysed yet |
| 13.3 | 0 | partial | Not analysed yet |
| 13.4 | 0 | partial | Not analysed yet |
| 14 | 0 | partial | Not analysed yet |
| 14.1 | 0 | partial | Not analysed yet |
| 14.1.1 | 0 | partial | Not analysed yet |
| 14.1.2 | 0 | partial | Not analysed yet |
| 14.2 | 0 | partial | Not analysed yet |
| 14.3 | 0 | partial | Not analysed yet |
| 14.3.1 | 0 | partial | Not analysed yet |
| 14.3.2 | 0 | partial | Not analysed yet |
| 14.3.3 | 0 | partial | Not analysed yet |
| 14.4 | 0 | partial | Not analysed yet |
| 14.5 | 0 | partial | Not analysed yet |
| 14.6 | 0 | partial | Not analysed yet |
| 14.7 | 0 | partial | Not analysed yet |
| 14.8 | 0 | partial | Not analysed yet |
| 14.9 | 0 | partial | Not analysed yet |
| 15 | 0 | partial | Not analysed yet |
| 15.1 | 0 | partial | Not analysed yet |
| 15.2 | 0 | partial | Not analysed yet |
| 15.3 | 0 | partial | Not analysed yet |
| 15.4 | 0 | partial | Not analysed yet |
| 15.4.1 | 0 | partial | Not analysed yet |
| 15.4.2 | 0 | partial | Not analysed yet |
| 15.5 | 0 | partial | Not analysed yet |
| 15.6 | 0 | partial | Not analysed yet |
| 15.7 | 0 | partial | Not analysed yet |
| 15.8 | 0 | partial | Not analysed yet |
| 15.8.1 | 0 | partial | Not analysed yet |
| 15.8.2 | 0 | partial | Not analysed yet |
| 15.9 | 0 | partial | Not analysed yet |
| 15.9.1 | 0 | partial | Not analysed yet |
| 15.9.2 | 0 | partial | Not analysed yet |
| 15.10 | 0 | partial | Not analysed yet |
| 16 | 0 | not-concerned | A list of references, with no requirement on the two roles |
| 17 | 0 | not-concerned | A list of references, with no requirement on the two roles |
| A | 0 | partial | Not analysed yet |
| A.1 | 0 | partial | Not analysed yet |
| A.2 | 0 | partial | Not analysed yet |
| A.3 | 0 | partial | Not analysed yet |
| A.3.1 | 0 | partial | Not analysed yet |
| A.3.2 | 0 | partial | Not analysed yet |
| A.3.2.1 | 0 | partial | Not analysed yet |
| A.3.2.2 | 0 | partial | Not analysed yet |
| A.4 | 0 | partial | Not analysed yet |
| A.5 | 0 | partial | Not analysed yet |
| A.6 | 0 | partial | Not analysed yet |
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
| D | 0 | partial | Not analysed yet |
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

## Retired identifiers

None.

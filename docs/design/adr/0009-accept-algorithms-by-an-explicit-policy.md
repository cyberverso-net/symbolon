# ADR-0009: Accept cryptographic algorithms by an explicit policy, with a strict policy at 384 bits

- **Status:** Accepted
- **Date:** 2026-12-31
- **Issue:** #34

## Context

The baseline of [ADR-0002](0002-take-openid4vp-under-haip-as-the-baseline.md) requires elliptic curves of 256 bits in places. [HAIP 1.0](https://openid.net/specs/openid4vc-high-assurance-interoperability-profile-1_0-final.html), section 7, sets ECDSA with P-256 and SHA-256 as the least that every party supports for validating signatures, and section 5 requires P-256 for the key agreement that encrypts the response. The same section 7 lets the profile of an ecosystem mandate further suites. ISO/IEC 18013-5:2021, clause 9.1.2.4, requires a reader to verify the signature of the issuer with every algorithm and curve that the clause lists, P-384 and P-521 among them. ISO/IEC TS 18013-7:2025, Annex C, fixes the algorithms that encrypt the response, with a key agreement on P-256, and gives no other choice.

On 30 December 2026 NIST [revised its schedule](https://csrc.nist.gov/News/2026/accelerating-cryptographic-algorithm-transition) for cryptographic algorithms. Elliptic curves of fewer than 384 bits, P-256 among them, are deprecated, and are disallowed for new signatures and new key establishment after 31 December 2027. Curves of 384 bits and more are deprecated after 31 December 2028. On 18 December 2026 the German Federal Office for Information Security [advised](https://www.bsi.bund.de/DE/Service-Navi/Presse/Alle-Meldungen-News/Meldungen/2026/KI-Modelle_Kryptografie_261215.html) replacing curves of 256 bits by curves of at least 384 bits where post-quantum algorithms cannot be introduced soon, as an interim measure. NIST gives P-384 and larger curves the same dates. The Federal Office advises the largest key length that is practicable. It adds that, if recent results are confirmed and improved, curves of 384 bits could also fall below its target of 120 bits.

The engines do not choose most of the keys. The issuer chooses the key that signs a credential, the issuer and the wallet choose the key of the device when the credential is issued, and whoever runs a Verifier chooses the key that signs its requests. What an engine can decide is which algorithms it accepts, and which it prefers when the choice is its own.

## Decision

Each engine takes an algorithm policy as an input. For each use of an asymmetric algorithm, the policy is the set of algorithms that the engine accepts and uses. The uses are five: the signature of the issuer, the signature of the device, the key agreement that gives the key of the device MAC, the signature of the request, and the key agreement that encrypts the response. An engine neither accepts nor produces a signature or a key agreement outside its policy, and a refusal on these grounds is a result of its own, distinct from a signature that is not valid.

The project defines two policies. The policy `baseline` holds, for each use, every algorithm that the sources require or allow and that the engines support. The policy `strict` holds only the algorithms on curves of at least 384 bits. Neither is a default: the application names the policy that it uses, or supplies its own.

The engines support at least the curves P-256, P-384 and P-521, for every use where a source allows them. The list of supported options says which other algorithms of the sources they support. Where an engine chooses among algorithms that its policy and its peer both allow, it prefers the larger curve: P-521, then P-384, then P-256. The test application uses keys on P-521 wherever the source and the peer allow it.

Where the policy leaves no algorithm for a use, because a source fixes one outside it or because the credential or the peer offers none inside it, the engine stops with that result and discloses nothing further. The page of supported options, which phase 0 delivers, lists every statement of a source that requires or fixes a curve of fewer than 384 bits.

Hash functions and symmetric algorithms are outside this record.

## Alternatives considered

| Option | Advantages | Disadvantages |
| --- | --- | --- |
| Require P-521 for every signature and key agreement | The largest curve of the lists, everywhere | It leaves HAIP 1.0, which guarantees only that a peer supports P-256, for validating signatures and for the key agreement that encrypts the response, and Annex C, which fixes P-256. It refuses every credential whose keys are on P-256, and it refuses P-384, which NIST has not yet deprecated and which meets the minimum that the Federal Office advises |
| Follow the baseline and add nothing | Nothing to build, and every peer of the profile is served | The engines accept, without notice, curves that NIST has deprecated, and an application cannot refuse them |
| An explicit policy, with a strict policy at 384 bits and a preference for P-521 | The baseline stays whole. An application can refuse the smaller curves, and the refusal is a defined result | Two policies to test. Under `strict`, some flows and some credentials are refused |
| Wait for the sources to change | No difference from the sources at any time | No date is known, and the engines would have nothing to offer meanwhile |

## Consequences

An engine under the policy `strict` may fail to complete a presentation with a peer that supports only what HAIP 1.0 requires, and cannot use the retrieval of Annex C. That is the intended effect of the policy.

ISO/IEC 18013-5:2021, clause 9.1.2.4, requires a reader to support more than these three curves: the Brainpool curves, Ed25519 and Ed448 are in its list. This record does not decide whether the engines support them. The list of supported options decides it, with the requirements matrix, and records any departure from the clause with its reason. Until then a Verifier refuses a credential signed with a curve that the engines do not support.

Phase 1 specifies the policy with the cryptographic interfaces: the exact uses, whether they include the signatures of the certificates of a chain, and the result that a refusal gives. The interfaces and the messages do not assume the size of a signature or of a key of ECDSA with P-256, so that longer ones fit without a change of structure.

The test application runs under both policies. The [trusted base register](../trusted-base.md) gains a row for the curves of fewer than 384 bits that a source requires or fixes, and one for every other algorithm that the engines use.

Longer curves are an interim measure, as the Federal Office says, and NIST deprecates them too after 31 December 2028. Post-quantum algorithms enter by a new record, when a source of the baseline adopts them.

## Verification impact

That an engine accepts no signature and no key agreement outside its policy is a property of the two state machines, and a candidate for proof on the model and on the code. Phase 1 sets its class. The strength of an algorithm is not proved: it stays trusted, in rows I6 and I7 of the register.

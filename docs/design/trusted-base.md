# Trusted base register

## Reading a row

This register lists every item that Symbolon trusts, for a reviewer who checks the claims of the [trust model](trust-model.md).

Each row names one trusted item, what is trusted about it, why it is accepted, and what would remove or reduce it. A row is identified by a stable id, which is not used again when the row is removed.

## 1. Tools

The versions are those that `alire.toml` pins.

| Id | Item | What is trusted | Why it is accepted | What would remove or reduce it |
| --- | --- | --- | --- | --- |
| T1 | The compiler, `gnat_native` 16.1.0, with its linker and run-time | It produces a binary that behaves as the source | The project needs a compiler, and does not verify one | Nothing planned. The [charter](../project/charter.md) excludes a general proof of the compiler |
| T2 | The builder, `gprbuild` 26.0.1 | It compiles and links the sources of the project, with the switches of the project file | The build needs it | Nothing planned |
| T3 | The prover, `gnatprove` 16.1.0, with the solvers cvc5, Z3 and Alt-Ergo | It is sound: a check that it reports as proved holds | Every proof of the code rests on it | Nothing planned |
| T4 | The SPARK library, `sparklib` 16.1.0 | Its contracts hold | It is part of the pinned toolchain | Nothing planned |

## 2. Code outside SPARK

None today. Every contract that is assumed because its body is outside SPARK has a row here, from the pull request that introduces it.

## 3. Inputs and references

No item of this section is in use yet. Each row applies from the first implementation of what it concerns.

| Id | Item | What is trusted | Why it is accepted | What would remove or reduce it |
| --- | --- | --- | --- | --- |
| I1 | The reading of the standards | The requirements matrix records what the standards require | A proof shows that the code meets its contracts, not that the contracts express the standard | Independent test vectors, the conformance suite and presentations with independent implementations |
| I2 | The origin, in the flows with the Digital Credentials API | The platform gives the true origin of the request | OpenID4VP 1.0, Appendix A.2, leaves its transport to the platform | For signed requests, the comparison with `expected_origins` detects an origin that the request does not name |
| I3 | The trust anchors and the trust policy | The application supplies the issuers and the Verifiers that it means to trust | Trust policy is outside the [scope](../project/scope.md) | Nothing planned |
| I4 | The time | The application supplies the current time | The engines have no clock of their own | Nothing planned |
| I5 | The source of random values behind the cryptographic interfaces | Its values cannot be predicted | A proof about the code does not show that a value is random | The decision record on the implementation behind the interfaces |
| I6 | The elliptic curves of fewer than 384 bits, where a source requires or fixes them | They resist attack in the uses for which HAIP 1.0 and Annex C of ISO/IEC TS 18013-7 impose them | HAIP 1.0 requires every party to support P-256, and Annex C gives no other choice. NIST has deprecated these curves, and disallows them for new use after 31 December 2027 | The policy `strict` of [ADR-0009](adr/0009-accept-algorithms-by-an-explicit-policy.md) where a source allows another curve, a later version of the sources, and post-quantum algorithms when the sources adopt them |
| I7 | The cryptographic algorithms that the engines use, other than the curves of row I6 | They resist attack in the uses for which the sources require or allow them | The project implements the sources, and does not verify the strength of an algorithm | The algorithm policy of [ADR-0009](adr/0009-accept-algorithms-by-an-explicit-policy.md), for the asymmetric ones, a later version of the sources, and post-quantum algorithms when the sources adopt them |

## 4. Properties tested but not proved

None today.

## 5. The platform

| Id | Item | What is trusted | Why it is accepted | What would remove or reduce it |
| --- | --- | --- | --- | --- |
| P1 | The operating system | It loads and runs the binary as built, and isolates its memory | The engines run on it | Nothing planned. The charter excludes a general proof of the operating system |
| P2 | The hardware | It executes the instructions as specified | The engines run on it | Nothing planned. The charter excludes a general proof of the hardware |

## 6. Changes to this register

A row is added in the pull request that introduces the trusted item, and removed in the one that replaces the trust with a proof. A change that is not the update of a tool needs a decision record, as the [ADR index](adr/README.md) says.

## 7. Fragilities: proofs that depend on one prover

None today. A check that only one prover discharges is listed here when it appears.


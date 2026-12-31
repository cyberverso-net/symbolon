# ADR-0011: Write the engines in SPARK, prove them with GNATprove, and try integration at the end of phase 1

- **Status:** Accepted
- **Date:** 2026-12-31
- **Issue:** #36

## Context

The [charter](../../project/charter.md) names Ada/SPARK, and goal G4 asks that every check in the project's own SPARK code is proved. The project started with SPARK and GNATprove, and no record gave the reasons or the alternatives.

The product of the project is a set of claims, each stated as proved, tested or trusted. What a proof is worth depends on the tool that makes it. GNATprove can pass a check to [several provers](https://docs.adacore.com/spark2014-docs/html/ug/en/source/how_to_run_gnatprove.html), and the [trusted base register](../trusted-base.md) names it and them. Its guide [describes how it is tested](https://docs.adacore.com/spark2014-docs/html/ug/en/appendix/quality_assurance.html), and says that each release marks the known defects that could hide a problem in a program. [longfellow-spark](https://github.com/cyberverso-net/longfellow-spark), which [ADR-0005](0005-keep-two-presentation-modes.md) takes for the zero-knowledge mode, is written in SPARK.

An engine is used only if an application can embed it, and the two mobile platforms that the roadmap considers are Android and iOS. The Rust project [builds its standard library for both](https://doc.rust-lang.org/nightly/rustc/platform-support.html), on ARM64. [Verus](https://github.com/verus-lang/verus), which proves Rust code, describes itself as under active development, with features that may be broken or missing, on a subset of the language. For Ada, AdaCore documents the [build for iOS](https://docs.adacore.com/gnat_ugx-docs/html/gnat_ugx/gnat_ugx/ios_topics.html), in the guide of version 24 of GNAT Pro, its [commercial offering](https://www.adacore.com/gnatpro). Its [roadmap](https://docs.adacore.com/live/wave/roadmap/html/roadmap/index.html), which it calls not binding, plans ARM64 Android for the same product. This project has not established the build for either with freely available tools, and the [roadmap](../../project/roadmap.md) left its study to phase 5, after all the code is written.

## Decision

The engines are written in SPARK and proved with GNATprove, at the thresholds of the charter. The project is first a reference that a reviewer can check. Its integration in applications stays a direction to study, as the charter says.

The requirements matrix, the formal model, the security properties and the test vectors name no programming language, so that an implementation in another language can use them. The columns of the matrix that link a requirement to the units, to their proofs and tests and to the class of each claim are the exception: they record this implementation.

A trial of integration in small closes phase 1: one proved unit of the library, exported through a C interface, is built for ARM64 on Android and on iOS with freely available tools, and called from a wrapper in another language. The unit is of the kind that the engines will have: it receives a buffer of bytes with its length and returns a typed status. If the library has no such unit at the end of phase 1, one is written for the trial.

The trial succeeds when, on both platforms, the build for a device completes, and the wrapper makes at least two calls, one with an input that the unit accepts and one with an input that it rejects, and receives the expected status for each. The calls run on a device, or on an ARM64 simulator or emulator with a build for it. The result says which was used, and which run-time the build for each platform used. Any other outcome is a failure. If the trial fails, a decision record says whether the implementation language stands, before phase 2 writes the engines.

No second implementation is planned.

## Alternatives considered

| Option | Advantages | Disadvantages |
| --- | --- | --- |
| Rust, proved with Verus | The compiler has the targets for Android and for iOS. [Libraries for cryptography](https://crates.io/categories/cryptography) are published for the language | The prover is a tool under active development, on a subset of the language. The project loses the direct use of longfellow-spark, and its claims rest on a tool that its own authors describe as incomplete |
| SPARK first, and a second implementation in Rust later | Two implementations can be tested against each other | Twice the code and twice the proofs for one maintainer. Both would share the same reading of the standards, so a comparison would not show an error in it |
| SPARK, with the study of integration left to phase 5 | Nothing changes | Whether an application can embed the engines is learned after all the code is written |
| SPARK, with a trial of integration at the end of phase 1 | The claims rest on the prover that the project already uses and records in its trusted base, and the weak point is tested before the code is written | A trial to build and to keep. If it fails, the language is reconsidered late in phase 1 |

## Consequences

Integration stays the weak point of the choice until the trial has a result. The wrapper of the trial is the first form of what an application would call.

At the gate of phase 1, a review checks that the matrix, the formal model, the properties and the test vectors name no programming language, with the exception above.

The formal model of phase 1 is not written as SPARK contracts. The decision record of phase 1 on the tools that verify the state machines takes this into account.

The cryptographic functions that the engines need must exist for SPARK, or be reached through a C interface. The record on the implementation behind the cryptographic interfaces, before phase 2, decides it.

## Verification impact

The proofs of the code are those of GNATprove, under rows T3 and T4 of the trusted base register. The binary rests on rows T1 and T2. The compilers and the run-times that the trial needs for the two platforms are not in the register: they enter it when a claim depends on them. The trial shows that a unit can be built and called on the two platforms. It shows nothing about the proofs across that boundary: phase 5 states which proved properties hold there, and which become trusted.

# ADR-0004: Classify every claim in four classes and name the object of each proof

- **Status:** Accepted
- **Date:** 2026-12-30

## Context

A statement that software is verified hides several different statements. A proof about the source code is not a proof about the binary that runs. The project keeps these layers apart:

- the correctness of the mathematical specification;
- the correspondence between the specification and the formal model;
- the functional correctness of the implementation;
- the safety of the execution;
- the correctness of the compiler and the linker;
- the run-time and the external libraries;
- the foreign function interfaces;
- the operating system and the hardware.

A protocol adds a further distinction. A security property can be proved of a formal model of the protocol, or of the code. The first says nothing about the second unless a stated correspondence links them.

## Decision

Every claim that the project makes belongs to one of four classes.

| Class | Meaning |
| --- | --- |
| Proved | A formal proof establishes it |
| Tested | Tests verify it |
| Trusted | It depends on explicit assumptions |
| Out of scope | It is outside the perimeter of verification |

Where the project says that a property is assumed, it means trusted.

A proved claim names the object of its proof: a formal model, or the code. The [trust model](../trust-model.md) records the class of each claim, and every trusted item has a row in the [trusted base register](../trusted-base.md). A contract that is assumed because its body is outside SPARK is a trusted item.

In the project's own SPARK code every check is proved, with no justification and no `pragma Assume`. A property that does not reach the class intended for it is restated at the class it reached, by a decision record.

## Alternatives considered

| Option | Advantages | Disadvantages |
| --- | --- | --- |
| Two classes, verified and not verified | Simple to state | It merges a proof with a test, and an explicit assumption with what nobody looked at |
| The SPARK assurance levels alone | A known scale for code | It says nothing of the protocol model, of the tests or of the trusted base |
| No public classification | Less to maintain | The reader cannot tell what supports a property |

## Consequences

Package headers state the class of what they contain. A change of class, in either direction, is visible in the trust model and needs a record. The project works to reduce the trusted base, and states no guarantee that it has not shown.

## Verification impact

This record defines the terms in which every other record states its verification impact.

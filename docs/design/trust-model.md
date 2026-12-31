# Trust model

This document says what supports each claim that Symbolon makes. It is for anyone who needs to decide how far to rely on the engines. The classes are set by [ADR-0004](adr/0004-classify-every-claim.md).

## In short

Symbolon has no protocol code yet. No property of the protocol is proved or tested today. The skeleton unit passes its proof and its tests, and holds no protocol code. A claim enters this document together with the code, the proof or the test that supports it.

Every claim belongs to one of four classes: proved, tested, trusted, or out of scope. Where the project says that a property is assumed, it means trusted.

## What is proved

A claim is proved when a formal proof establishes it. Each proved claim names the object of its proof.

| Object | What a proof shows | What it does not show |
| --- | --- | --- |
| A formal model of the protocol | The property holds of the model | That the code behaves as the model, unless a stated correspondence links them |
| The SPARK code | The code meets its contracts and has no run-time errors, under the assumptions of the [trusted base register](trusted-base.md) | That the contracts express the standard, and that the binary behaves as the source |

No claim about the protocol is in this class today.

## What is tested

A claim is tested when tests verify it and no proof does: unit tests, negative tests, test vectors, the conformance suite and the presentations with independent implementations. A test shows the behaviour on the cases it runs.

No claim about the protocol is in this class today.

## What is trusted

A claim is trusted when it depends on an assumption that nothing in the project verifies. Every trusted item has a row in the trusted base register. They are of these kinds:

- the tools: the compiler, the builder, the provers and the run-time;
- the code outside SPARK, and every contract that is assumed because its body is outside SPARK;
- the inputs that the engines receive from outside, such as the origin that the platform gives in the flow with the Digital Credentials API, the trust anchors and the time;
- the reading of the standards that the requirements matrix records;
- the strength of the cryptographic algorithms;
- the operating system and the hardware.

## Outside the proofs, and what covers it

| Outside the proofs | What covers it |
| --- | --- |
| The security of the standards themselves | Nothing in this project. The project implements the standards and records where it finds them ambiguous or in conflict |
| The binary | Nothing in this project. A proof about the source is not a proof about the binary that runs |
| Transport, the user interface, the storage of credentials and the custody of keys | The application that embeds the engines. They are outside the [scope](../project/scope.md) |
| The implementation behind the cryptographic interfaces | The decision record that chooses it, and its rows in the register |
| The strength of the cryptographic algorithms | The algorithm policy of [ADR-0009](adr/0009-accept-algorithms-by-an-explicit-policy.md) limits what an engine accepts. Rows I6 and I7 of the register cover the strength of what it accepts |

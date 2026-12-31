# ADR-0007: Keep the requirements matrix as one CSV file for each source

- **Status:** Proposed
- **Date:** 2026-12-31
- **Issue:** #5

## Context

Goal G1 of the [charter](../../project/charter.md) requires a matrix that links each applicable requirement to the code and to its proof or test, and gives a reason for each exclusion. Phase 0 of the [roadmap](../../project/roadmap.md) writes it for four sources: OpenID4VP 1.0, HAIP 1.0, ISO/IEC 18013-5 and Annex C of ISO/IEC TS 18013-7.

Two readers use the matrix. A reviewer reads it beside the standard, and a script checks it. Later phases cite its identifiers from the code, the proofs and the tests, so a change of format or of identifiers after the rows are written would be costly.

## Decision

The matrix is one CSV file for each source, under `docs/specification/requirements/`, with one row for each normative statement and a stable identifier for each row, never reused. A Markdown table beside the files gives the coverage of each source. The [description of the matrix](../../specification/README.md) sets the columns, their values and the rules for a row.

## Alternatives considered

| Option | Advantages | Disadvantages |
| --- | --- | --- |
| One CSV file for each source | A script reads it with a standard library, a change shows as changed lines, and GitHub renders it as a table | Long summaries are hard to read in the raw file, a relation between rows is text, and the coverage stays in a separate Markdown table that the script must read too |
| Markdown tables only | Read in place with the other documents | Every row must be parsed from Markdown, and a table of thirteen columns is hard to read and to edit |
| One CSV file for all sources | One file to search and to check | Work on two sources changes the same file, and the rules for ISO texts apply to part of it only |
| A structured format other than CSV, such as YAML or JSON | Lists and relations have their own form | GitHub does not render it as a table, and a row spreads over many lines |

## Consequences

A script can check the format, and the check enters the local and hosted checks before the other rows are written. A reviewer can sort and filter a file with a spreadsheet.

The columns that link a requirement to its unit, its proof or test and its class stay empty in phase 0. The phases that follow fill them, with no change of format.

A new version of a source needs a decision record, and that record says what happens to the identifiers of the version it replaces.

## Verification impact

The matrix proves nothing. It says what has to be implemented and checked, and its reading of the standards stays trusted, as item I1 of the [trusted base register](../trusted-base.md) states.

# Requirements matrix

This document sets the format of the requirements matrix and the rules for writing a row. It is for those who write the matrix, and for reviewers who follow a requirement to the code, the proof and the test that concern it. [ADR-0007](../design/adr/0007-keep-the-matrix-as-one-csv-file-for-each-source.md) records the decision.

## Files

The matrix is one CSV file for each source, under `docs/specification/requirements/`.

| Source, as written in the matrix | File | Prefix | Flows of the source |
| --- | --- | --- | --- |
| `OpenID4VP 1.0` | `openid4vp.csv` | `VP` | `redirect`, `dc-api-openid4vp` |
| `HAIP 1.0` | `haip.csv` | `HAIP` | `redirect`, `dc-api-openid4vp` |
| `ISO/IEC 18013-5:2021` | `iso-18013-5.csv` | `ISO5` | `redirect`, `dc-api-openid4vp`, `dc-api-iso` |
| `ISO/IEC TS 18013-7:2025` | `iso-18013-7.csv` | `ISO7` | `dc-api-iso` |

A file is created with its first row. It is encoded in UTF-8 and its lines end with a line feed. The first line names the columns, in the order below. Fields are separated by commas. A field that contains a comma or a double quote is enclosed in double quotes, and a double quote inside it is doubled. No field contains a line break.

Rows follow the order of the clauses in the source and, within a clause, the order of their numbers.

## Columns

| Column | Content | Values |
| --- | --- | --- |
| `id` | The identifier of the requirement | As described in [Identifiers](#identifiers) |
| `source` | The identifier and version of the source | As in the table above |
| `clause` | The clause or section that holds the statement, at the deepest numbered level | For example `8.3` or `B.2.6.1` |
| `level` | The level of obligation, as described in [Level](#level) | `must`, `must-not`, `should`, `should-not` or `may`. Empty when the source gives none |
| `role` | The role that the statement addresses. For a passage without a level, the role whose engine depends on it | `holder`, `verifier` or `both`. Empty when it addresses neither |
| `flow` | The flows that the statement concerns | As described in [Flow](#flow). Empty when it concerns none of them |
| `summary` | What the statement requires or sets, in the project's own words | Text |
| `status` | Whether the requirement applies to the engines | `applicable`, `excluded` or `not-concerned` |
| `reason` | Why the requirement does not apply. For `excluded`, with the decision record or the entry of the [scope](../project/scope.md) that sets it. For `not-concerned`, with the same where one exists | Text. Empty when the status is `applicable` |
| `confirmed` | The date of the check against the published text, as described in [Confirmation](#confirmation) | A date in ISO 8601 form, such as 2026-12-31, or empty |
| `implemented_by` | The units that implement the requirement | Empty in phase 0 |
| `verified_by` | The proofs or the tests that check it. For a proof, also its object: a formal model or the code | Empty in phase 0 |
| `class` | The class of the claim for each unit, in the order of `implemented_by`, from [ADR-0004](../design/adr/0004-classify-every-claim.md) | `proved`, `tested`, `trusted` or `out-of-scope`. Empty in phase 0 |

Several values in one of the last three columns are separated by a semicolon with no space.

The three values of `status` mean:

- `applicable`: an engine must take the statement into account.
- `excluded`: the statement belongs to an option, a format or a flow that the project does not implement, or that the scope defers.
- `not-concerned`: the statement addresses a party or a function outside the two engines, such as an issuer, the transport or the user interface, or it concerns the data model of one document type only.

A row with an empty `role` is `excluded` or `not-concerned`, and so is a row with an empty `flow`.

## Flow

| Value | Flow |
| --- | --- |
| `redirect` | Presentation with OpenID4VP and redirects |
| `dc-api-openid4vp` | Presentation with OpenID4VP on the Digital Credentials API |
| `dc-api-iso` | Retrieval of ISO/IEC TS 18013-7, Annex C, on the Digital Credentials API |
| `all` | Every flow of the source, when the source has more than one |

A statement that concerns two of the three flows of a source names both in the order above, separated by a semicolon with no space: `redirect;dc-api-openid4vp`.

## Level

The level comes from the words of the source.

| Level | [OpenID4VP 1.0](https://openid.net/specs/openid-4-verifiable-presentations-1_0-final.html), section 1.3, and [HAIP 1.0](https://openid.net/specs/openid4vc-high-assurance-interoperability-profile-1_0-final.html), section 1.3 | ISO texts, by [ISO/IEC Directives, Part 2:2021](https://www.iso.org/sites/directives/current/part2/index.xhtml), 7.2 to 7.4 |
| --- | --- | --- |
| `must` | MUST, SHALL, REQUIRED | shall |
| `must-not` | MUST NOT, SHALL NOT | shall not |
| `should` | SHOULD, RECOMMENDED | should |
| `should-not` | SHOULD NOT, NOT RECOMMENDED | should not |
| `may` | MAY, OPTIONAL | may |

In the two OpenID specifications a keyword counts only in capitals. In an ISO text, "can" and "must" set no requirement of the document, by 7.5 and 7.6 of the same Directives, and an instruction in the imperative is a requirement, by 7.2. An equivalent phrase that those clauses list takes the level of its verbal form. A statement that something is not required has no level.

A passage that has no level by these rules may still set something that the engines depend on, such as a default value, a derivation or an input from the platform. It gives a row with the field `level` empty.

## Rules for a row

1. A row holds one normative statement: one obligation, recommendation or permission, on one subject, or one passage without a level that the engines depend on. A sentence that sets two obligations gives two rows. Every statement that has a level gives a row, unless [coverage.md](requirements/coverage.md) gives its whole subsection the state `excluded` or `not-concerned`. Any other passage gives none.
2. The summary says what the statement requires in the project's own words. No sentence is copied from a source. Names of parameters, algorithms and structures are written as the source writes them.
3. The rule is stricter for an ISO text. A document of the project cites its identifier and its clause number, says in the project's own words what the clause requires, and holds no text of the document. The titles of its clauses are text too, but the names of its structures and data elements are not.
4. A statement that addresses the two roles in the same way is one row, with the role `both`. When it asks something different of each, it gives one row for each role.
5. A row that narrows, changes or depends on a requirement in another row names that row at the end of its summary, in parentheses. Several identifiers are separated by a comma and a space. A row may also name the row that changes or fills it.
6. A row says what its source sets, and nothing more. When the engines need to know something that the statement does not say, such as what a receiver does with an invalid input, the question is an [open point](#open-points).
7. A statement may put an obligation partly on an engine and partly on the application that embeds it, as when a Verifier must tie a response to the session of the user (HAIP 1.0, section 5.1). The row is `applicable`. Its summary says which part is the engine's, and which the application supplies through an interface. This division is the project's, and the confirmation of the row does not cover it.

## Identifiers

An identifier is the prefix of the source, the clause, and a sequence number of two digits that starts at 01 in each clause, joined by hyphens: `VP-8.3-02`, `VP-B.2.6.1-01`. The clause in the identifier is the one in the column `clause`.

An identifier names the same statement for the life of the matrix, and is never reused:

- **A row is added.** It takes the number after the highest ever used in its clause, retired numbers included, wherever the statement stands in the clause.
- **A row is split.** Its identifier is retired, and each part takes a new one.
- **A row is removed.** Its identifier is retired.
- **A row is under the wrong clause.** Its identifier is retired, and the row takes a new one under the right clause.
- **A row is reworded.** It keeps its identifier as long as it stands for the same statement of the source.

A retired identifier leaves the CSV file and enters the table of retired identifiers in [coverage.md](requirements/coverage.md), with the date, the reason and the identifiers that replace it. The same change updates every row that names it.

A clause that needs a number above 99 needs a change of this format first.

## Confirmation

A row is confirmed when what it says of its clause has been checked against the published text of the source, and the field `confirmed` holds the date of that check. A row with the field empty is provisional.

A change to the status, the reason, the level, the role or the flow of a row, or to the meaning of its summary, needs a new check: the field takes the new date, or is emptied. A change to the identifiers that a summary names does not.

Phase 0 does not close while a provisional row remains, because the [roadmap](../project/roadmap.md) requires every citation in the matrix to be checked against the published text.

## Changes of applicability

A row can keep the right form and lose its meaning, for example when a requirement moves from `applicable` to `excluded` for a reason that does not hold. No script can judge the reason. A reader does, and must know of the change.

A change to the status, the reason, the level, the role or the flow of a row is a change of applicability. So are the removal of a row and the retirement of an identifier. An entry of the [coverage table](#coverage) that is `excluded` or `not-concerned` takes a whole subsection out of the matrix. When the subsection has no rows yet, no row changes. A change of applicability is therefore also an entry that enters or leaves one of these states, another note for an entry in one of them, and the addition or the removal of such an entry. A pull request that makes one names it in its description, with the reason. A row that stays also needs a new check, as [Confirmation](#confirmation) says.

`scripts/matrix-changes.py` lists these changes between two commits: `python3 -I scripts/matrix-changes.py "$(git merge-base main HEAD)" HEAD`. On a pull request, the job `Requirements matrix` puts the list in its summary and in its log. The list also shows an identifier that is no longer retired, or whose reason or replacement changed. The entries of the coverage table are in a table of their own, with the state and the note before and after. A change between `partial` and `complete` is not in the list, because it is the ordinary progress of an analysis.

- **The text of a confirmed row.** A new summary can reverse the meaning of a row and leave its status and its date as they were. A table of its own shows each row that was confirmed before and whose summary differs, with the text and the date before and after. The reader compares the two texts and decides whether the row needs a new [confirmation](#confirmation). An entry in this table is not a failure.
- **An identifier with no retirement.** An identifier that leaves the matrix enters the table of retired identifiers, and stays there. The script names each identifier that was in use or retired before, and is neither after, and ends with a failure.
- **A retired identifier that is used again.** The script also names each identifier that was retired before and that a row has after, and ends with a failure, whether its retirement stays in the table or not.

## Coverage

[coverage.md](requirements/coverage.md) lets a reviewer check that no part of a source was passed over. It has one table for each source that has a matrix file, under a heading that is the source as the matrix writes it.

For each of these sources, the directory `requirements/sections/` has an index: a file with the name of the matrix file and the extension `.txt`. It lists the numbers of the sections and subsections of the source, down to the deepest numbered level, one on each line, in the order of the source, and nothing else. It is written once, from the headings of the source, with the first row of that source. A new version of the source needs a new index.

The step `matrix` of the check command compares the two. It fails when a section of the index has no entry and no entry covers it, as described below, and when an entry has a number that the index lacks. A section whose analysis has not started has an entry with 0 rows, the state `partial` and the note "Not analysed yet". No other entry has this note.

| Column | Content |
| --- | --- |
| Section | The number of the section or clause, in the form of the column `clause` |
| Rows | The number of rows with exactly that value of `clause`, or 0 |
| State | `complete`, `partial` while the analysis is not finished, or `excluded` or `not-concerned` for a whole subsection, with the meaning they have in the column `status` |
| Note | The reason when there are no rows. Otherwise empty, or a remark |

An `excluded` or `not-concerned` entry has 0 rows and covers its subsections. Its note gives the reason, as the column `reason` does for a row. Every other numbered subsection has its own entry, and its rows are not counted in the section that contains it.

An annex that its source marks as informative gives no rows. Its coverage entry says so, and names, by clause, the passages that concern the engines. They are sources for the properties that phase 1 fixes. The entry is `excluded` when the scope excludes the subject of the annex. Otherwise it is `not-concerned`, which here says only that the annex sets no requirement on the engines.

At the gate of a phase, `python3 -I scripts/check-matrix.py --gate` also fails on every entry that is `partial`, on every row that is provisional, and on every source of the table of [files](#files) that has no matrix file. The ordinary run does not use the option.

The table of retired identifiers, at the end of the file, has the columns Identifier, Date, Reason and Replaced by.

## Open points

An ambiguity in a source, a conflict between two sources, or a question on what the engines need to know is recorded in `docs/specification/open-points.md`, which is created with its first entry. Each point is one entry. An entry has the question, the texts that raise it and the rows concerned. It does not say that no text answers. A text found later that answers the question, in whole or in part, is added to the entry. When the epic of a source closes, each of its entries is read against the whole source, and only then an entry says that the source leaves the question open. The rows concerned stay as the sources state them. An entry is open until it names what settles it: for an ambiguity or a conflict, the decision record that the [charter](../project/charter.md) requires; for a question, the text or the document that answers it.

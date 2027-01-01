# Contributing to Symbolon

Thank you for your interest. This document sets out the rules that keep the project's code legally clean, its behaviour verifiable and its review manageable.

Everyone taking part in the project follows the [code of conduct](CODE_OF_CONDUCT.md). Review requests are routed through [CODEOWNERS](.github/CODEOWNERS).

## Before you start

Check [docs/project/scope.md](docs/project/scope.md). Features listed as deferred or excluded are not accepted without a prior discussion in an issue. For anything larger than a small fix, open an issue first so the approach can be agreed before you invest time.

How work is planned and accepted is described in the [development process](docs/development/process.md); the checks every change must pass are in [quality gates](docs/development/quality-gates.md); writing conventions are in the [style guide](docs/development/style-guide.md). Significant decisions are recorded as [architecture decision records](docs/design/adr/README.md).

## The provenance rule

Symbolon is an independent implementation of published standards, distributed under Apache-2.0:

- Implement from the specifications: OpenID for Verifiable Presentations 1.0 (OpenID4VP), the OpenID4VC High Assurance Interoperability Profile 1.0 (HAIP), ISO/IEC 18013-5 and Annex C of ISO/IEC TS 18013-7. Cite the clauses you implement.
- Do not include code or test data from projects whose licence is incompatible with Apache-2.0. Other implementations may be read, and no code is copied from them.
- Do not include text from an ISO document. Cite its identifier and clause, and say in your own words what the clause requires.

By signing off your commits (below) you confirm that your contribution complies with this rule.

## Developer Certificate of Origin

All commits must carry a `Signed-off-by` line certifying the [Developer Certificate of Origin 1.1](https://developercertificate.org/):

```
Signed-off-by: Your Name <your.email@example.org>
```

Use `git commit -s` to add it. There is no contributor licence agreement. Contributions are licensed under Apache-2.0, as stated in the [README](README.md).

## Signed commits

Every commit must also carry a cryptographic signature that GitHub shows as *Verified*. The sign-off states that you have the right to contribute; the signature shows that the commit was made with your key.

You can sign with an SSH or a GPG key:

1. Add the public key to your GitHub account. An SSH key must be added with the key type *Signing Key*, separately from any authentication key. The email address you commit with must be verified on your account.
2. Configure git to sign every commit, for example with an SSH key whose private key is loaded in `ssh-agent`:

   ```
   git config --global gpg.format ssh
   git config --global user.signingkey ~/.ssh/id_ed25519.pub
   git config --global commit.gpgsign true
   ```

3. Commit with `git commit -s`. Without `commit.gpgsign`, add `-S`.

The "Verified commit signatures" check fails a pull request that contains any commit without a verified signature. Commits made through the GitHub web interface, including those from Dependabot, are signed by GitHub and pass the check.

Pull requests are merged by squash, as described in the [development process](docs/development/process.md), and GitHub signs the resulting commit on `main`. The ruleset on `main` rejects commits pushed directly to `main` without a verified signature. Repository administrators can bypass the ruleset, including its required checks.

## Contributions made with AI tools

AI tools are used in the development of Symbolon, and a contributor may use them. Every change passes the same gates whatever wrote it, and the maintainer answers for what is merged.

- You answer for what you submit. Read it, understand it and test it before you open the pull request, and be ready to explain it in review.
- The sign-off and the provenance rule apply as they do to any contribution. What a tool produced is yours to check against them: no code from a project whose licence is incompatible with Apache-2.0, and no text from an ISO document.
- A person takes part on your side of the review. A pull request, an issue or a comment that you send and that no person read first is closed.
- Do not attribute a change to a tool. No trailer and no line of a commit message or of a pull request description names an AI tool, an agent, a model or its vendor.

## Code standards

- The toolchain is pinned in `alire.toml`; build and test with the versions it names, through Alire.
- No `pragma Assume`, anywhere, ever.
- A contract is not weakened, and the assurance level of a unit is not changed, without the maintainer's explicit agreement, recorded in the record that governs the unit.
- The prover settings (`symbolon.gpr`, package `Prove`) change only with a recorded rationale.
- No new dependency without a short justification in the pull request.

## Tests

- Every behaviour change comes with tests.
- Every test harness under `tests/` compiles the library with assertions on, so every executable contract and invariant runs; a contract violation is a test failure.
- `scripts/check.sh` runs the tests and gates locally with the same steps as continuous integration. See "The check command" in [docs/development/quality-gates.md](docs/development/quality-gates.md).
- Test data never contains a real credential, a real key or the personal data of a real person.
- A test vector records where it comes from: an example of a standard, a generator of the project, or a run of a peer implementation. No text from an ISO document is copied into the repository.

## Documentation and language

Documentation and comments are written in British English, following the [style guide](docs/development/style-guide.md). Keep the documents in `docs/` in step with the code: a change to scope or goals needs an update to the relevant document in the same pull request.

## Commit messages

A short imperative summary line (at most 72 characters), a blank line, then the reason for the change. Reference issues as `Refs #12` or `Closes #12`.

## Changelog

Do not edit `CHANGELOG.md` directly. Add a changelog fragment for your issue under `changelog.d/`, as described in [changelog.d/README.md](changelog.d/README.md). Fragments are compiled into the changelog when a release is prepared.

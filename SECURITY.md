# Security policy

## Status

Symbolon is pre-alpha. No version is supported for production use, and no security guarantees are offered for any current code. This policy nevertheless applies from the start. There is no protocol code yet, but the documents already state what the engines must guarantee.

## Reporting a vulnerability

Report vulnerabilities privately through GitHub's private vulnerability reporting for this repository: <https://github.com/cyberverso-net/symbolon/security/advisories/new> (Security tab, "Report a vulnerability"). Do not open a public issue.

Please include the affected component and version or commit, a description of the issue and its impact, and, where possible, a test vector or steps to reproduce.

## What to expect

- Acknowledgement within 7 days.
- An initial assessment within 30 days.
- Coordinated disclosure: a fix and an advisory are published together; reporters are credited unless they prefer otherwise.

## Scope

Of particular interest are issues that could lead to:

- the disclosure of an attribute without authorisation;
- the acceptance of an invalid or replayed presentation;
- the acceptance of an invalid request;
- a transition that bypasses a check;
- a response bound to the wrong request, session or destination;
- a claim of the [trust model](docs/design/trust-model.md) that the code does not meet.

Vulnerabilities in third-party dependencies should be reported to their maintainers; please also let us know if Symbolon is affected.

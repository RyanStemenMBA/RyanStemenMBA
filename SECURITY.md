# Security Policy

This repository is my GitHub profile README, maintained by [@RyanStemenMBA](https://github.com/RyanStemenMBA).

## Reporting a vulnerability

Please do not open a public issue for security problems.

Use GitHub's "Report a vulnerability" option on the Security tab of this repository where available, or contact the maintainer through GitHub. Please include steps to reproduce and the potential impact, and never include live credentials in a report. You can expect an initial response within a few business days.

## Handling secrets

- Never commit `.env` files, API keys, tokens, or signing keys. Use `.env.example` with placeholder values.
- If a secret is ever committed, revoke and rotate it first, then remove it from history.

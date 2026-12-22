# Security Policy

## Supported versions

Only the latest version on the `main` branch is supported with security fixes.

## Reporting a vulnerability

Please do not open a public issue for a security problem.

Use GitHub private reporting instead:
1. Go to the **Security** tab of this repository.
2. Click **Report a vulnerability**.
3. Describe the problem and how to reproduce it.

You will get a first answer within 7 days. Fixes follow the deadlines in [SECURITY_POLICY.md](SECURITY_POLICY.md):
critical in 24 hours, high in 7 days, medium in 30 days.

## What this repository does for security

Every pull request goes through automatic checks (secrets, SAST, SCA, container scan, IaC scan, DAST) and
cannot be merged if one fails. See [SECURITY_POLICY.md](SECURITY_POLICY.md) for the full rules.

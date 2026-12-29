# Contribute a gate check

Use the [smoke workflow](.github/workflows/test.yml) as a reference. The fixture builder writes to the working directory, so start in a new disposable checkout. Use synthetic exports only.

| Input | Expected outcome |
| --- | --- |
| Reviewed audit and unchanged page | `CLEAR` |
| Same page with a new robots noindex tag | `BLOCK` with `NOINDEX` |
| A snapshot manifest supplied as the audit | `ERROR` |

For a pull request, explain which outcome changed and how consumers can reproduce it. Keep permissions read-only. The baseline belongs outside the candidate folder. Check what happens when an input is missing.

For an [issue](https://github.com/autominhlinh/web-growth-guard-action/issues/new), include the action revision and runner with a minimal fictional snippet. Omit logs, internal paths, real HTML and account details. Keep suspected vulnerabilities out of public issues.

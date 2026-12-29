# Web Growth Guard Snapshot Gate

[![Snapshot gate tests](https://github.com/autominhlinh/web-growth-guard-action/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/autominhlinh/web-growth-guard-action/actions/workflows/test.yml)

Catch an accidental `noindex`, a canonical change or a missing translation link in exported HTML before you merge. This composite action compares local files with a reviewed Web Growth Guard audit. It does not crawl your site or deploy anything.

**[GitHub Marketplace](https://github.com/marketplace/actions/web-growth-guard-snapshot-gate)** · **[Try the three examples](https://github.com/autominhlinh/web-growth-guard-examples)** · [Browser tools](https://autominhlinh.github.io/web-growth-guard/) · [Tiếng Việt](https://autominhlinh.github.io/web-growth-guard/vi/)

## Try a regression before you install

Pick a saved export, inspect the line that breaks the check and replay the repair. Each guide includes a downloadable workflow pinned to the v1.0.0 commit.

[Catch noindex in WordPress](https://autominhlinh.github.io/web-growth-guard/noindex-github-actions/) · [Check a Next.js canonical](https://autominhlinh.github.io/web-growth-guard/canonical-github-actions/) · [Test hreflang return links](https://autominhlinh.github.io/web-growth-guard/hreflang-github-actions/)

For a quick check before opening a pull request, [try the same HTML in VS Code](https://marketplace.visualstudio.com/items?itemName=autominhlinh.web-growth-guard). The editor checks the current file. The Action compares the export with your reviewed baseline.

## Add a check

Action **v1.0.0** uses Web Growth Guard **0.7.1**. These versions are independent. The action is free to use. Your GitHub Actions plan governs runner usage.

Save this as `.github/workflows/snapshot.yml` for a repository containing `export/` and `policy/audit.json`. If you generate HTML in CI, build it after checkout and before the check. Use Ubuntu with Python 3.11 or newer. The example pins the full commit SHA of the [release](https://github.com/autominhlinh/web-growth-guard-action/releases/tag/v1.0.0).

```yaml
name: Check saved HTML
on: [push, pull_request]
permissions:
  contents: read
jobs:
  check:
    runs-on: ubuntu-latest
    timeout-minutes: 5
    steps:
      - uses: actions/checkout@11d5960a326750d5838078e36cf38b85af677262
        with:
          persist-credentials: false
      - uses: autominhlinh/web-growth-guard-action@4c742053ab3b3aa72a6c0d4a0d4575472b03f677 # v1.0.0
        id: seo
        with:
          snapshot: export
          baseline: policy/audit.json
```

Both inputs are required. Use ordinary workspace-relative paths without symlinks. Keep the baseline outside the candidate directory. The candidate includes `manifest.json` and its declared files. The manifest sets the expected URLs, canonical links, languages and indexing intent. Use a dedicated export, up to 100 pages, 1 MiB per file and 16 MiB in total.

## Prepare a trusted baseline

On Linux, use a reviewed export and the [0.7.1 CLI](https://github.com/autominhlinh/web-growth-guard/tree/v0.7.1). Start with a new working directory and a copy of your known-good `export/`. The following commands refuse to overwrite the audit.

```sh
set -euC
python3 -m venv .venv
.venv/bin/python -m pip install --no-deps --only-binary=:all: web-growth-guard==0.7.1
mkdir -p policy
.venv/bin/python -I -m web_growth_guard audit --root export > policy/audit.json
```

Review findings before committing any baseline. Protect changes to workflows, policy and manifest with code review. Never rebuild the baseline from the candidate in the pull request check. Redact private content before committing exports or reports. They can contain URLs. [Manifest guide](https://github.com/autominhlinh/web-growth-guard/blob/v0.7.1/docs/manifest-and-ci.md)

## Read the job summary

| Output decision | Step | Meaning |
| --- | --- | --- |
| CLEAR | Pass | Complete coverage, no current errors and no new warnings. Existing warnings can remain. |
| REVIEW | Fail | Inspect new warnings such as a missing description. |
| BLOCK | Fail | A current error or incomplete coverage needs attention. |
| ERROR | Fail | Check inputs, scope, Python version or wheel access. |

Read `steps.seo.outputs.decision`, `added`, `errors` and `codes` in a following step with `if: always()`. Counts are findings, not page counts. ERROR omits counts. A runner failure may produce no outputs. Keep failures blocking in normal use. The fixture tests expect certain steps to fail and assert their outcomes.

## Data and trust

The action downloads the 0.7.1 wheel from files.pythonhosted.org and checks SHA-256 `80e35e91f5384c3608a4af547522d39d057e7d58403dc2824963c5a19ed32043` before loading it from a temporary directory. No dependency installation or API token is needed. The engine reads local snapshots. The adapter writes a decision, aggregate counts and check codes to the summary and outputs. GitHub may display configured input paths in workflow logs. Do not put secrets in paths or inputs.

A passing check covers the manifest only. It cannot prove search rankings, HTTP headers, page rendering or indexing. See [the source project](https://github.com/autominhlinh/web-growth-guard) for other workflows.

The action does not transmit your HTML or baseline to the maintainer. The wheel host receives a normal download request from your runner. GitHub processes workflow logs and summaries under your repository settings. Only check exports you are authorized to use. Use a trusted runner and keep secrets out of untrusted builds.

## License and technical feedback

The [MIT license](https://github.com/autominhlinh/web-growth-guard-action/blob/v1.0.0/LICENSE) governs use of the action between the maintainer and each end user. The [engine](https://github.com/autominhlinh/web-growth-guard/tree/v0.7.1) has its own MIT license.

[Report a reproducible technical issue](https://github.com/autominhlinh/web-growth-guard-action/issues/new) with the action version, runner, expected decision and a minimal fictional example. Issues are public. Omit private URLs, real exports, credentials and raw logs. For GitHub platform problems use [GitHub Support](https://support.github.com/).

The test badge describes this repository. [Create a badge for your own workflow](https://github.com/autominhlinh/web-growth-guard-examples/blob/main/BADGES.md).

[Contribute a check](CONTRIBUTING.md)

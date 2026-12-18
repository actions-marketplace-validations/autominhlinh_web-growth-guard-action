# Web Growth Guard Snapshot Gate

[![Snapshot gate tests](https://github.com/autominhlinh/web-growth-guard-action/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/autominhlinh/web-growth-guard-action/actions/workflows/test.yml)

Catch an accidental `noindex`, a canonical change or a missing translation link in exported HTML before you merge. This composite action compares local files with a reviewed Web Growth Guard audit. It does not crawl your site or deploy anything.

**[Try the three examples](https://github.com/autominhlinh/web-growth-guard-examples)** · [Browser tools](https://autominhlinh.github.io/web-growth-guard/) · [Tiếng Việt](https://autominhlinh.github.io/web-growth-guard/vi/)

## Add a check

On a standard Ubuntu runner with Python 3.11 or newer, check out your repository, build the HTML and add this step. For reproducible builds replace `main` with a reviewed full commit SHA. The example repository shows a pinned workflow.

```yaml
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
      - uses: autominhlinh/web-growth-guard-action@main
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

MIT licensed. The status badge above describes this repository’s tests. For a badge of your site, link to the workflow that actually runs in your own repository.

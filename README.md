# Pull Request Screenshot Alt Text Auditor

## Pain point
PRs increasingly include screenshots and generated media, but missing alt text and vague captions make reviews inaccessible and hard to search later.

## Why now
Developer workflows are becoming more visual with browser agents, UI checks, and multimedia tooling; small accessibility gates can ship immediately.

## Install / run
Requires Python 3.9+ and no runtime third-party packages.

```bash
python pr_screenshot_alt_auditor.py --help
```

## Example
Input:
```text
![screenshot](after.png)
![Checkout page showing coupon error](coupon.png)
```

Command:
```bash
python pr_screenshot_alt_auditor.py examples/pr.md --json
```

The first image has a generic label. The report points to its opening line.
```json
{
  "examples/pr.md": {
    "images_checked": 2,
    "findings": [
      {"line": 1, "type": "markdown", "src": "after.png", "problem": "missing_or_vague_alt_text"}
    ],
    "passed": false
  }
}
```

## Using the report in CI

Text mode exits 1 if any file has findings. By default, `--json` writes the report and exits 0 on a completed scan. Add `--fail-on-findings` to keep the JSON and fail the build on findings.

```bash
python pr_screenshot_alt_auditor.py examples/pr.md --json --fail-on-findings
```

The scanner checks inline Markdown images and HTML `<img>` tags, including multiline tags. Only the actual `alt` attribute supplies the HTML description. Empty labels, `image`, `screenshot` and `screen shot` are flagged regardless of case.

HTML comments, single-line backtick spans and top-level fenced code blocks are skipped. Check reference-style images and deeply nested Markdown manually.

## Self-check
```bash
python -m unittest discover -v
```

## Roadmap
- Add more ecosystem-specific rules.
- Emit GitHub Actions annotations.
- Support SARIF/JSON Lines output for CI ingestion.

## License
MIT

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

Example output:
```json
{"examples/pr.md": {"images_checked": 2, "passed": false}}
```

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

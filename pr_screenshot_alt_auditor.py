#!/usr/bin/env python
import argparse
import json
import re
from html import unescape
from html.parser import HTMLParser
from pathlib import Path

VAGUE_ALT = {"image", "screenshot", "screen shot"}
# Match the outer construct first, so fences in comments and tags in code
# cannot hide or create findings. Closing fences may be longer than openers.
TOKEN = re.compile(
    r"^ {0,3}(?P<backticks>`{3,})[^`\n]*$.*?(?:^ {0,3}(?P=backticks)`*[ \t]*$|\Z)"
    r"|^ {0,3}(?P<tildes>~{3,})[^\n]*$.*?(?:^ {0,3}(?P=tildes)~*[ \t]*$|\Z)"
    r"|<!--.*?(?:-->|\Z)"
    r"|\\[!\\`]"
    r"|(?<!`)(?P<ticks>`+)(?!`)[^\n]*?(?<!`)(?P=ticks)(?!`)"
    # Inline Markdown with one level of nested brackets or parentheses.
    r"|!\[(?P<alt>(?:[^\[\]\\]|\\.|\[[^\[\]]*\])*)\]"
    r"\((?P<src>(?:[^()\n\\]|\\.|\([^()\n]*\)|\n(?![ \t]*\n))+)\)"
    # Quoted HTML attributes can contain a literal '>'.
    r"""|(?P<html><img(?=[\s/>])(?:[^"'<>]|"[^"]*"|'[^']*')*>)""",
    re.IGNORECASE | re.DOTALL | re.MULTILINE,
)


class ImageTag(HTMLParser):
    alt = ""

    def handle_starttag(self, tag, attrs):
        self.alt = next((value or "" for key, value in attrs if key == "alt"), "")


def audit_text(text):
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    findings = []
    checked = 0
    line = 1
    offset = 0
    for match in TOKEN.finditer(text):
        if match["html"]:
            tag = ImageTag()
            tag.feed(match["html"])
            alt, kind, src = tag.alt, "html", match["html"]
        elif match["src"]:
            alt, kind, src = unescape(match["alt"]), "markdown", match["src"]
        else:
            continue

        checked += 1
        line += text.count("\n", offset, match.start())
        offset = match.start()
        label = " ".join(alt.lower().split())
        if not label or label in VAGUE_ALT:
            findings.append(
                {
                    "line": line,
                    "type": kind,
                    "src": src,
                    "problem": "missing_or_vague_alt_text",
                }
            )

    return {"images_checked": checked, "findings": findings, "passed": not findings}


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Audit PR markdown for screenshots without useful alt text."
    )
    parser.add_argument("files", nargs="+")
    parser.add_argument("--json", action="store_true")
    parser.add_argument(
        "--fail-on-findings",
        action="store_true",
        help="Exit 1 on findings even in JSON mode. Text reports already do this.",
    )
    args = parser.parse_args(argv)
    report = {
        f: audit_text(Path(f).read_text(encoding="utf-8-sig")) for f in args.files
    }
    if args.json:
        print(json.dumps(report, indent=2))
        if not args.fail_on_findings:
            return
    else:
        for path, result in report.items():
            print(
                f"{path}: {result['images_checked']} images, {'PASS' if result['passed'] else 'FAIL'}"
            )
            for finding in result["findings"]:
                print(f"  line {finding['line']}: {finding['problem']}")
    raise SystemExit(1 if any(not r["passed"] for r in report.values()) else 0)


if __name__ == "__main__":
    main()

import json
import subprocess
import sys
import unittest
from pathlib import Path

from pr_screenshot_alt_auditor import audit_text


class ScreenshotAltAuditorTests(unittest.TestCase):
    def test_finds_bad_alt(self):
        r = audit_text(
            '![screenshot](a.png)\n![Login dialog with error](b.png)\n<img src="c.png">'
        )
        self.assertEqual(r["images_checked"], 3)
        self.assertEqual(len(r["findings"]), 2)
        self.assertFalse(r["passed"])

    def test_multiline_images_are_checked_at_their_opening_line(self):
        tag = '<img\n  src="login.png"\n  width="500" />'
        report = audit_text(f"Before\n{tag}\n![\n](after.png)\n")
        self.assertEqual(report["images_checked"], 2)
        self.assertFalse(report["passed"])
        self.assertEqual(
            [(f["line"], f["type"], f["src"]) for f in report["findings"]],
            [(2, "html", tag), (5, "markdown", "after.png")],
        )

    def test_only_a_real_alt_attribute_counts(self):
        text = (
            '<img data-alt="Login screen" src="a.png">'
            '<img title=\'alt="Dashboard"\' src="b.png">'
            '<img alt="&#32;" src="c.png">'
            '<img alt src="d.png">'
            '<img alt=" SCREEN Shot " src="e.png">'
        )
        report = audit_text(text)
        self.assertEqual(report["images_checked"], 5)
        self.assertEqual(len(report["findings"]), 5)

    def test_attributes_can_be_spaced_unquoted_or_contain_punctuation(self):
        text = (
            '<IMG src="a.png" title="A > B"\n ALT = "User\'s purchase history">'
            "<img alt=Checkout src=b.png />\n"
            "![Checkout error](https://example.org/c.png?a=1&b=2)"
        )
        self.assertEqual(
            audit_text(text), {"images_checked": 3, "findings": [], "passed": True}
        )

    def test_examples_and_comments_are_not_screenshots(self):
        text = (
            "<!--\n<img src=hidden>\n-->\n"
            "````md\n![](hidden)\n```\n<img src=hidden>\n````\n"
            "~~~html\n<img src=hidden>\n~~~~\n"
            "Try `![](example)` then ![](real.png)\n"
            "```\n![](unfinished)"
        )
        report = audit_text(text)
        self.assertEqual(report["images_checked"], 1)
        self.assertEqual(report["findings"][0]["line"], 12)
        self.assertEqual(report["findings"][0]["src"], "real.png")

    def test_literal_fences_and_escaped_examples_do_not_hide_real_images(self):
        text = (
            "<!--\r\n```\r\n-->\r\n"
            "```![](example)```\r\n"
            r"\![](example) ![](photo(2).jpg) ![Before [iOS]](b.png)"
        )
        report = audit_text(text)
        self.assertEqual(report["images_checked"], 2)
        self.assertEqual(len(report["findings"]), 1)
        self.assertEqual(report["findings"][0]["line"], 5)
        self.assertEqual(report["findings"][0]["src"], "photo(2).jpg")

    def test_unclosed_destination_does_not_swallow_next_paragraph(self):
        report = audit_text("![](unfinished\n\n<img src='a'> ![](b)")
        self.assertEqual(report["images_checked"], 2)
        self.assertEqual([f["line"] for f in report["findings"]], [3, 3])

    def test_mixed_images_keep_source_order(self):
        report = audit_text('<img src="a"> ![](b) <img alt="Image" src="c">')
        self.assertEqual(report["images_checked"], 3)
        self.assertEqual(
            [f["type"] for f in report["findings"]], ["html", "markdown", "html"]
        )

    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, "-B", "pr_screenshot_alt_auditor.py", *args],
            cwd=Path(__file__).resolve().parent,
            capture_output=True,
            text=True,
        )

    def test_json_gate_is_opt_in_and_checks_all_files(self):
        report = self.run_cli("examples/pr.md", "README.md", "--json")
        gate = self.run_cli(
            "examples/pr.md", "README.md", "--json", "--fail-on-findings"
        )
        self.assertEqual(report.returncode, 0, report.stderr)
        self.assertEqual(gate.returncode, 1, gate.stderr)
        self.assertEqual(report.stdout, gate.stdout)
        results = json.loads(gate.stdout)
        self.assertFalse(results["examples/pr.md"]["passed"])
        self.assertTrue(results["README.md"]["passed"])
        self.assertEqual(
            self.run_cli("README.md", "--json", "--fail-on-findings").returncode, 0
        )

    def test_plain_output_still_fails_on_findings(self):
        result = self.run_cli("examples/pr.md")
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("2 images, FAIL", result.stdout)
        self.assertIn("line 1: missing_or_vague_alt_text", result.stdout)


if __name__ == "__main__":
    unittest.main()

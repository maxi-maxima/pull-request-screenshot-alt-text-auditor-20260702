import unittest
from pr_screenshot_alt_auditor import audit_text

class ScreenshotAltAuditorTests(unittest.TestCase):
    def test_finds_bad_alt(self):
        r=audit_text('![screenshot](a.png)\n![Login dialog with error](b.png)\n<img src="c.png">')
        self.assertEqual(r['images_checked'], 3)
        self.assertEqual(len(r['findings']), 2)
        self.assertFalse(r['passed'])

if __name__ == '__main__':
    unittest.main()

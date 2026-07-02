from pr_screenshot_alt_auditor import audit_text

def test_finds_bad_alt():
    r=audit_text('![screenshot](a.png)\n![Login dialog with error](b.png)\n<img src="c.png">')
    assert r['images_checked']==3
    assert len(r['findings'])==2
    assert not r['passed']

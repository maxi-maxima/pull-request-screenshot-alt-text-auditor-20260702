#!/usr/bin/env python
import argparse, json, re
from pathlib import Path
MD_IMG=re.compile(r'!\[([^\]]*)\]\(([^)]+)\)')
HTML_IMG=re.compile(r'<img\b[^>]*>', re.I)
ALT=re.compile(r'alt=["\']([^"\']*)["\']', re.I)
def audit_text(text):
    findings=[]
    for i,line in enumerate(text.splitlines(),1):
        for alt,src in MD_IMG.findall(line):
            if not alt.strip() or alt.lower().strip() in {'image','screenshot','screen shot'}:
                findings.append({'line':i,'type':'markdown','src':src,'problem':'missing_or_vague_alt_text'})
        for tag in HTML_IMG.findall(line):
            m=ALT.search(tag); alt=m.group(1).strip() if m else ''
            if not alt or alt.lower() in {'image','screenshot','screen shot'}:
                findings.append({'line':i,'type':'html','src':tag,'problem':'missing_or_vague_alt_text'})
    return {'images_checked':len(MD_IMG.findall(text))+len(HTML_IMG.findall(text)),'findings':findings,'passed':not findings}
def main(argv=None):
    p=argparse.ArgumentParser(description='Audit PR markdown for screenshots without useful alt text.')
    p.add_argument('files', nargs='+'); p.add_argument('--json', action='store_true')
    a=p.parse_args(argv); report={}
    for f in a.files: report[f]=audit_text(Path(f).read_text(encoding='utf-8'))
    if a.json: print(json.dumps(report, indent=2))
    else:
        failed=0
        for f,r in report.items():
            print(f"{f}: {r['images_checked']} images, {'PASS' if r['passed'] else 'FAIL'}")
            for x in r['findings']: failed+=1; print(f"  line {x['line']}: {x['problem']}")
        raise SystemExit(1 if failed else 0)
if __name__=='__main__': main()

#!/usr/bin/env python3
"""Regenerate the README navigation and local preview using one shared width.
Usage: python3 update_layout.py 800
"""
from pathlib import Path
import argparse
import re
import xml.etree.ElementTree as ET
from html import escape

ROOT = Path(__file__).resolve().parent
NAV = ROOT / 'assets/research-nav'
NS = '{http://www.w3.org/2000/svg}'
GROUPS = [
    [('FCIS','FCIS'), ('SEINE','SEINE'), ('DAWN','DAWN')],
    [('PathMR','PathMR'), ('HistoTrace','HistoTrace')],
    [('ATLAS','ATLAS'), ('GLOAM','GLOAM')],
    [('Literature','Literature'), ('Archive','Archive')],
]

def dimensions(name):
    svg = ET.parse(NAV / f'{name}-light.svg').getroot()
    return int(svg.attrib['width']), int(svg.attrib['height'])

def picture(name, alt):
    w,h = dimensions(name)
    return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="./assets/research-nav/{name}-dark.svg">'
            f'<img src="./assets/research-nav/{name}-light.svg" width="{w}" height="{h}" alt="{escape(alt, quote=True)}"></picture>')

def spacer(width):
    return f'<img src="./assets/research-nav/spacer.svg" width="{width}" height="20" alt="">' if width else ''

PROJECT_WEBSITES = {
    'HistoTrace': 'https://zhangye-zoe.github.io/HistoTrace/explorer/',
    'Literature': 'https://zhangye-zoe.com/Literature/',
    'Archive': 'https://zhangye-zoe.com/Archive/',
}

def repo_url(repo):
    return PROJECT_WEBSITES.get(repo, f'https://github.com/zhangye-zoe/{repo}')

def generate(width):
    if width % 4 or not 688 <= width <= 800:
        raise ValueError('Choose a multiple of 4 between 688 and 800 (recommended: 800).')
    col = width // 4
    for theme in ('light','dark'):
        p = NAV / f'headings-{theme}.svg'
        s = p.read_text()
        s = re.sub(r'width="[\d.]+" height="50" viewBox="0 0 [\d.]+ 50"',f'width="{width}" height="50" viewBox="0 0 {width} 50"',s,count=1)
        centers = [col*(i+.5) for i in range(4)]
        it = iter(centers)
        s,n = re.subn(r'translate\([\d.]+,5\)',lambda m:f'translate({next(it)-11:g},5)',s); assert n==4
        it = iter(centers)
        s,n = re.subn(r'<text x="[\d.]+"',lambda m:f'<text x="{next(it):g}"',s); assert n==4
        it = iter([col,2*col,3*col])
        s,n = re.subn(r'<path d="M[\d.]+ 14v30"',lambda m:f'<path d="M{next(it)} 14v30"',s); assert n==3
        p.write_text(s)
    rows=[]
    for group in GROUPS:
        used=sum(dimensions(repo)[0] for repo,_ in group)+dimensions('dot')[0]*(len(group)-1)
        left=(col-used)//2; right=col-used-left
        assert left>=0 and right>=0
        links=picture('dot','').join(f'<a href="{repo_url(repo)}">{picture(repo,label)}</a>' for repo,label in group)
        rows.append(spacer(left)+links+spacer(right))
        print(f'{group[0][0]:12s}: {left} + {used} + {right} = {col}px')
    headings=picture('headings','Cellular Morphology | Digital Pathology | Multiomics Analysis | Literature Library')
    block=f'<p align="center">\n  {headings}<br>\n  {"".join(rows)}\n</p>'
    readme=ROOT/'README.md'
    # Keep the original (currently commented out) personal introduction unchanged.
    intro=readme.read_text().split('<!-- Borderless research navigation.',1)[0].strip()
    comment=f'<!-- Borderless research navigation. Width: {width}px ({col}px per column).\n     To change width: python3 update_layout.py 800 (replace 800 with your desired width).\n     Keep the link row on one source line to avoid extra whitespace. -->'
    readme.write_text((intro+'\n\n' if intro else '')+comment+'\n'+block+'\n')
    preview='''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Ye Zhang · README preview</title>
<style>
:root{color-scheme:light dark;--bg:#fff;--fg:#1f2328;--border:#d1d9e0} @media(prefers-color-scheme:dark){:root{--bg:#0d1117;--fg:#e6edf3;--border:#30363d}}
body{margin:0;background:var(--bg);color:var(--fg);font:14px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",Arial,sans-serif}main{max-width:840px;margin:32px auto;padding:24px 24px 28px;border:1px solid var(--border);border-radius:8px}.repo{font:600 12px ui-monospace,monospace;margin-bottom:24px}.nav{overflow-x:auto}.nav p{margin:0;white-space:nowrap}.nav img{vertical-align:middle}a:hover img{opacity:.76}a:focus-visible{outline:2px solid #648DAE;outline-offset:1px}@media(max-width:900px){main{margin:16px;padding:20px 12px}}
</style></head><body><main><div class="repo">zhangye-zoe / README.md</div><div class="nav">'''
    preview+=block+'\n</div></main></body></html>\n'
    (ROOT/'preview.html').write_text(preview)
    print(f'Both rows: {width}px. Updated README.md, preview.html and both heading SVGs.')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('width',type=int,nargs='?',default=800)
    generate(parser.parse_args().width)

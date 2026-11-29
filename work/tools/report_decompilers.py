#!/usr/bin/env python3
"""Report method-level diagnostics in the three offline decompilers."""
from pathlib import Path
import argparse
import re

parser = argparse.ArgumentParser()
parser.add_argument('--work', type=Path, default=Path(__file__).resolve().parents[1])
parser.add_argument('--output', type=Path)
args = parser.parse_args()
out = args.work / 'decompiled'
rows = ['工具\t状态\t类与方法\t证据\t字节码']
def add(tool, status, cls, method, path, lineno):
    rows.append(f'{tool}\t{status}\t{cls}.{method}\t{path.relative_to(args.work)}:{lineno}\tdecompiled/javap/{cls}.txt')
summary = out / 'cfr/summary.txt'
lines = summary.read_text().splitlines()
for i, line in enumerate(lines):
    if line.startswith('------'):
        cls = lines[i-1]
    if line.startswith('  '):
        add('CFR', '失败' if 'Exception :' in line else '控制流警告', cls, lines[i-1], summary, i+1)
for path in sorted((out/'jadx').rglob('*.java')):
    for i,line in enumerate(path.read_text().splitlines(),1):
        m = re.search(r'Method not decompiled: (?:defpackage\.)?([\w$]+)\.([^"]+)',line)
        if m:
            add('JADX','失败',m[1],m[2],path,i)
for path in sorted((out/'vineflower').glob('*.java')):
    lines = path.read_text().splitlines()
    for i,line in enumerate(lines):
        if 'Could not verify finally' in line:
            sig = next((x.strip() for x in lines[i+1:] if re.search(r'(public|private|protected).*\(',x)), '待核')
            add('Vineflower','finally 控制流警告',path.stem,sig[:sig.index('(')].split()[-1]+sig[sig.index('('):sig.index(')')+1] if '(' in sig else sig,path,i+1)
        if "couldn't be decompiled" in line:
            sig = next((x.strip() for x in reversed(lines[:i]) if re.search(r'(public|private|protected).*\(',x)),'待核')
            add('Vineflower','失败',path.stem,sig[:sig.index('(')].split()[-1]+sig[sig.index('('):sig.index(')')+1] if '(' in sig else sig,path,i+1)
(args.output or out/'method_issues.tsv').write_text('\n'.join(rows)+'\n')

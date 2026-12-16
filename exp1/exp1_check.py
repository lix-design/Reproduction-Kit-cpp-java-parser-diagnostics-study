#!/usr/bin/env python3
"""Collect all Experiment 1 output into exp1_output.txt (works on Windows, Linux, macOS).
Run from inside the exp1 folder:   python exp1_check.py      (or: py exp1_check.py)
Requires clang++, g++, javac, java in PATH."""
import os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
out = []

def run(cmd, cwd=HERE):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace', cwd=cwd, timeout=120)
        return (r.stdout + r.stderr)
    except FileNotFoundError:
        return f"[command not found: {cmd[0]}]"

def clean(text):
    text = re.sub(r'\x1b\[[0-9;]*m', '', text)
    return re.sub(r'0x[0-9a-f]+ ', '', text)

def diag_lines(text):
    return '\n'.join(l for l in text.splitlines() if re.search(r'error|warning', l))

def from_marker(text, pattern, n):
    lines = clean(text).splitlines()
    for i, l in enumerate(lines):
        if re.search(pattern, l):
            return '\n'.join(lines[i:i + n])
    return '[marker not found]'

out.append('== versions')
out.append(run(['clang++', '--version']).splitlines()[0])
out.append(run(['g++', '--version']).splitlines()[0])
out.append(run(['javac', '-version']).strip())

cpp_cases = ['mvp', 'mvp_nouse', 'mvp_brace', 'mvp_paren', 'star_type', 'star_var', 'cast_type', 'cast_var']
for f in cpp_cases:
    out.append(f'######## {f}.cpp')
    out.append('-- clang++'); out.append(diag_lines(run(['clang++', '-std=c++17', '-Wall', '-fsyntax-only', f + '.cpp'])))
    out.append('-- g++');     out.append(diag_lines(run(['g++', '-std=c++17', '-Wall', '-fsyntax-only', f + '.cpp'])))

for f in ['mvp_nouse', 'mvp_brace', 'mvp_paren']:
    out.append(f'######## AST {f}.cpp (main)')
    out.append(from_marker(run(['clang++', '-std=c++17', '-Xclang', '-ast-dump', '-fsyntax-only', f + '.cpp']), r"FunctionDecl .* main 'int", 14))
for f in ['star_type', 'star_var', 'cast_type', 'cast_var']:
    out.append(f'######## AST {f}.cpp')
    out.append(from_marker(run(['clang++', '-std=c++17', '-Xclang', '-ast-dump', '-fsyntax-only', f + '.cpp']), r"FunctionDecl .* (f|main) '", 10))

tmp = tempfile.mkdtemp(); pd = os.path.join(tmp, 'pd'); o = os.path.join(tmp, 'o'); os.makedirs(pd); os.makedirs(o)
out.append(run(['javac', '-d', pd, 'ParseDump.java']).strip())
for f in ['MVP', 'CastJ', 'CastRef', 'StarJ']:
    out.append(f'######## javac {f}.java')
    out.append('\n'.join(run(['javac', '-d', o, f + '.java']).splitlines()[:6]))
    out.append('-- parse-phase tree')
    out.append('\n'.join(run(['java', '-cp', pd, 'ParseDump', f + '.java']).splitlines()[:24]))

with open(os.path.join(HERE, 'exp1_output.txt'), 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(out) + '\n')
print('selesai: exp1_output.txt')

#!/usr/bin/env python3
"""Side-by-side example for the paper: delete the opening brace of totalValue() in program P1
and compare what Clang, G++ and javac print.

Put it in the kit folder (next to cpp, java, exp1, exp2) or in exp2, then run it from there:

  python brace_example.py                  # recompile the two mutants with the compilers installed on this machine
  python brace_example.py --from-results   # print the diagnostics stored in results.json (no compiler needed)

Either way the table is also written to brace_example_output.txt.
"""
import json, os, re, shutil, subprocess, sys, tempfile, textwrap

HERE = os.path.dirname(os.path.abspath(__file__))
# The script works from the kit root or from the exp2 folder: find the folder that contains cpp/P1.cpp.
ROOT = next((c for c in (HERE, os.path.dirname(HERE)) if os.path.isfile(os.path.join(c, 'cpp', 'P1.cpp'))), None)
if ROOT is None:
    sys.exit("ERROR: cannot find cpp/P1.cpp. Put brace_example.py inside the kit folder (next to the cpp and java folders) or inside exp2.")
RESULTS = next((p for p in (os.path.join(HERE, 'results.json'), os.path.join(ROOT, 'exp2', 'results.json')) if os.path.isfile(p)), None)
SPEC = {   # tool -> (source dir, extension, line that holds the method header, command builder)
    'clang++': ('cpp', 'cpp', 'double totalValue() const {',
                lambda f, d: ['clang++', '-std=c++17', '-fsyntax-only', '-ferror-limit=0', '-fno-color-diagnostics', f]),
    'g++':     ('cpp', 'cpp', 'double totalValue() const {',
                lambda f, d: ['g++', '-std=c++17', '-fsyntax-only', '-fno-diagnostics-color', f]),
    'javac':   ('java', 'java', 'double totalValue() {',
                lambda f, d: ['javac', '-Xmaxerrs', '1000', '-d', d, f]),
}
ERR_GNU = re.compile(r'^(?P<file>(?:[A-Za-z]:)?[^:]+):(?P<line>\d+):(?:(?P<col>\d+):)?\s*(?:fatal )?error:\s*(?P<msg>.*)$')
ERR_MSVC = re.compile(r'^(?P<file>.+?)\((?P<line>\d+)(?:,(?P<col>\d+))?\)\s*:\s*(?:fatal )?error:\s*(?P<msg>.*)$')
SEM = re.compile(r"undeclared|not declared|no member|has no member|does not name|does not have any field|unknown type|no matching|"
                 r"not a member|cannot find symbol|is not a structure|does not name a type|incomplete type|invalid use|no viable|"
                 r"cannot be used|redefinition|non-class|cv-qualifier", re.I)   # same keyword heuristic as in the paper

def source(tool):
    d, ext, header, _ = SPEC[tool]
    path = os.path.join(ROOT, d, f'P1.{ext}')
    lines = open(path, encoding='utf-8').read().splitlines()
    idx = next(i for i, l in enumerate(lines) if l.strip() == header)
    return lines, idx          # idx is 0-based

def mutate(tool):
    lines, idx = source(tool)
    k = lines[idx].rfind('{')
    mutated = lines[:]; mutated[idx] = lines[idx][:k] + lines[idx][k + 1:]
    return '\n'.join(mutated) + '\n', idx + 1, lines[idx], mutated[idx]

def compile_it(tool):
    text, line_no, _, _ = mutate(tool)
    d = tempfile.mkdtemp(prefix='brace_')
    try:
        fn = os.path.join(d, 'P1.' + SPEC[tool][1])
        open(fn, 'w', encoding='utf-8', newline='\n').write(text)
        r = subprocess.run(SPEC[tool][3](fn, d), capture_output=True, text=True, encoding='utf-8', errors='replace', cwd=d, timeout=120)
        out = []
        for ln in (r.stderr + r.stdout).splitlines():
            m = ERR_GNU.match(ln) or ERR_MSVC.match(ln)
            if m: out.append((int(m.group('line')), m.group('msg').strip()))
        return out
    finally:
        shutil.rmtree(d, ignore_errors=True)

def from_results():
    if RESULTS is None:
        sys.exit('ERROR: results.json not found (looked next to the script and in exp2).')
    R = json.load(open(RESULTS, encoding='utf-8'))
    got = {}
    for tool in SPEC:
        line_no = source(tool)[1] + 1
        for r in R:
            if r['kind'] == 'single' and r['prog'] == 'P1' and r['op'] == 'open_brace' and r['tool'] == tool and r['fault_lines'] == [line_no]:
                got[tool] = [tuple(x) for x in r['diags']]
    return got

def main():
    stored = '--from-results' in sys.argv
    if stored:
        diags = from_results()
    else:
        diags = {}
        for tool in SPEC:
            if shutil.which(tool) is None:
                print(f'NOTE: {tool} is not installed here, skipped.'); continue
            diags[tool] = compile_it(tool)
    out = []
    for tool in ('clang++', 'g++', 'javac'):
        if tool in SPEC:
            text, line_no, before, after = mutate(tool)
            out.append(f'{tool:8s} line {line_no}:  {before.strip()}   ->   {after.strip()}')
    out.append('')
    tools = [t for t in ('clang++', 'g++', 'javac') if t in diags]
    W = 38
    out.append('  '.join(f'{t + " (" + str(len(diags[t])) + ")":<{W}}' for t in tools))
    out.append('  '.join('-' * W for _ in tools))
    n = max(len(diags[t]) for t in tools)
    for i in range(n):
        cells = []
        for t in tools:
            if i < len(diags[t]):
                ln, msg = diags[t][i]
                cells.append(textwrap.wrap(f'{ln}: {msg}' + (' †' if SEM.search(msg) else ''), W) or [''])
            else:
                cells.append([''])
        for j in range(max(len(c) for c in cells)):
            out.append('  '.join(f'{(c[j] if j < len(c) else ""):<{W}}' for c in cells))
        out.append('')
    out.append('† = name-lookup (semantic) message by the keyword heuristic used in the paper')
    for t in tools:
        c = len(diags[t]) - 1
        s = sum(1 for _, m in diags[t][1:] if SEM.search(m))
        out.append(f'{t:8s} diagnostics: {len(diags[t]):2d}   cascades after the first: {c:2d}   of which name-lookup: {s}')
    text = '\n'.join(out)
    print(text)
    open(os.path.join(HERE, 'brace_example_output.txt'), 'w', encoding='utf-8').write(text + '\n')

if __name__ == '__main__':
    main()

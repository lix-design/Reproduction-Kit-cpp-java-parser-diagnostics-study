#!/usr/bin/env python3
"""Single-fault and double-fault syntax mutation experiment (C++: clang++, g++ ; Java: javac)."""
import os, re, sys, json, random, shutil, subprocess, tempfile
from multiprocessing import Pool

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
CHARS = {';': 'semicolon', '{': 'open_brace', '}': 'close_brace',
         '(': 'open_paren', ')': 'close_paren', '[': 'open_bracket', ']': 'close_bracket'}
PROGS = ['P1', 'P2', 'P3']
TOOLS = {
    'clang++': ('cpp', 'cpp', lambda f, d: ['clang++', '-std=c++17', '-fsyntax-only', '-ferror-limit=0', '-fno-color-diagnostics', f]),
    'g++':     ('cpp', 'cpp', lambda f, d: ['g++', '-std=c++17', '-fsyntax-only', '-fno-diagnostics-color', f]),
    'javac':   ('java', 'java', lambda f, d: ['javac', '-Xmaxerrs', '1000', '-d', d, f]),
}
ERR_GNU = re.compile(r'^(?P<file>(?:[A-Za-z]:)?[^:]+):(?P<line>\d+):(?:(?P<col>\d+):)?\s*(?:fatal )?error:\s*(?P<msg>.*)$')
ERR_MSVC = re.compile(r'^(?P<file>.+?)\((?P<line>\d+)(?:,(?P<col>\d+))?\)\s*:\s*(?:fatal )?error:\s*(?P<msg>.*)$')

def sites(src):
    """All (offset, char, line) positions of the target characters (none occur in strings/comments in these programs)."""
    out = []
    line = 1
    for i, ch in enumerate(src):
        if ch == '\n':
            line += 1
        elif ch in CHARS:
            out.append((i, ch, line))
    return out

def delete_chars(src, offsets):
    return ''.join(c for i, c in enumerate(src) if i not in set(offsets))

def compile_one(args):
    tool, prog, text, tag = args
    lang, ext, cmd = TOOLS[tool]
    d = tempfile.mkdtemp(prefix='mut_')
    try:
        fn = os.path.join(d, f'{prog}.{ext}')
        open(fn, 'w', encoding='utf-8', newline='\n').write(text)
        r = subprocess.run(cmd(fn, d), capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=120, cwd=d)
        diags = []
        for ln in (r.stderr + r.stdout).splitlines():
            m = ERR_GNU.match(ln) or ERR_MSVC.match(ln)
            if m:
                diags.append((int(m.group('line')), m.group('msg').strip()))
        return (tool, prog, tag, diags, r.returncode)
    finally:
        shutil.rmtree(d, ignore_errors=True)

def build_jobs(seed=2026, n_pairs=150):
    rng = random.Random(seed)
    single, double = [], []
    meta = {}
    for tool, (lang, ext, _) in TOOLS.items():
        for p in PROGS:
            src = open(os.path.join(ROOT, lang, f'{p}.{ext}'), encoding='utf-8', newline=None).read()
            ss = sites(src)
            for k, (off, ch, ln) in enumerate(ss):
                tag = f'S|{p}|{k}'
                meta[(tool, tag)] = dict(kind='single', op=CHARS[ch], fault_lines=[ln])
                single.append((tool, p, delete_chars(src, [off]), tag))
            # double faults: pairs on lines >= 6 apart, same sampling seed per language/program
            pairs = []
            for a in range(len(ss)):
                for b in range(a + 1, len(ss)):
                    if abs(ss[a][2] - ss[b][2]) >= 6:
                        pairs.append((a, b))
            rng2 = random.Random(f'{seed}-{lang}-{p}')
            rng2.shuffle(pairs)
            for (a, b) in pairs[:n_pairs]:
                tag = f'D|{p}|{a}|{b}'
                meta[(tool, tag)] = dict(kind='double', op=CHARS[ss[a][1]] + '+' + CHARS[ss[b][1]], fault_lines=[ss[a][2], ss[b][2]])
                double.append((tool, p, delete_chars(src, [ss[a][0], ss[b][0]]), tag))
    return single, double, meta

if __name__ == '__main__':
    for t in TOOLS:
        if shutil.which(t) is None:
            sys.exit(f"ERROR: '{t}' not found in PATH. Install it or fix PATH, then retry.")
    # sanity 1: unmodified programs must compile with zero errors
    for t, (lang, ext, _) in TOOLS.items():
        for p_ in PROGS:
            src0 = open(os.path.join(ROOT, lang, f'{p_}.{ext}'), encoding='utf-8').read()
            _, _, _, dg, rc = compile_one((t, p_, src0, 'baseline'))
            if rc != 0 or dg:
                sys.exit(f"ERROR: baseline {p_} fails with {t} (rc={rc}, {len(dg)} errors). Check the toolchain/headers first.")
    # sanity 2: a known-broken file must yield parsed diagnostics (detects unknown output formats)
    for t, (lang, ext, _) in TOOLS.items():
        src0 = open(os.path.join(ROOT, lang, f'P1.{ext}'), encoding='utf-8').read()
        broken = src0.replace(';', '', 1) if lang == 'cpp' else src0.replace(';', '', 1)
        _, _, _, dg, rc = compile_one((t, 'P1', broken, 'selftest'))
        if rc != 0 and not dg:
            sys.exit(f"ERROR: {t} failed but no diagnostic line was recognised. Send me the raw compiler output so I can adapt the parser.")
    print('sanity checks passed', flush=True)
    single, double, meta = build_jobs()
    jobs = single + double
    print(f'{len(single)} single-fault jobs, {len(double)} double-fault jobs', flush=True)
    results = []
    with Pool(int(sys.argv[1]) if len(sys.argv) > 1 else 4) as pool:
        for i, res in enumerate(pool.imap_unordered(compile_one, jobs, chunksize=4)):
            tool, prog, tag, diags, rc = res
            m = meta[(tool, tag)]
            results.append(dict(tool=tool, prog=prog, tag=tag, rc=rc, diags=diags, **m))
            if (i + 1) % 300 == 0:
                print(f'{i+1}/{len(jobs)}', flush=True)
    json.dump(results, open('results.json', 'w', encoding='utf-8'))
    print('done', len(results))

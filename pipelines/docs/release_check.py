"""Release checks over everything that ships: SHA256SUMS per dataset, and no private or machine-specific
text in any file.

    uv run python docs/release_check.py sums     write datasets/<id>/SHA256SUMS (all six datasets) and datasets/_shared/SHA256SUMS
                                                 (every file of the folder)
    uv run python docs/release_check.py scan     fail if a shipped file contains an absolute home path, an
                                                 e-mail address, or a Stata licence line; or if a Stata
                                                 batch log exists outside legacy/

Scanned: datasets/, evaluation/, pipelines/ (not .venv/, work/, node/node_modules/), the root README and
legacy/README.md. Text files are read as text; PDFs through their compressed streams; other binaries as bytes.
Matches are reported by file and pattern, never by printing the matched text.
"""
import hashlib
import re
import sys
import zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE.parent))
from registry import ALL_DS  # noqa: E402

TEXT = {'.csv', '.md', '.json', '.py', '.do', '.yaml', '.yml', '.txt', '.ipynb', '.html', '.cff', '.bib', '.sh', '.js',
        '.mjs', '.j2', '.toml', '.lock', '.geojson'}
PATTERNS = {
    'absolute home path': re.compile(rb'/(Users|home)/[A-Za-z0-9._-]+/'),
    'e-mail address': re.compile(rb'[A-Za-z0-9._%+-]+@(?!2x\b)[A-Za-z0-9-]+\.(?:com|org|net|edu|jp|ac\.jp|io|bo|gov)\b'),
    # \x20 and [r] keep this file from matching its own patterns
    'Stata licence': re.compile(rb'(Serial\x20number|Licensed\x20to:|Single-use[r]|Network\x20perpetual)'),
}
ALLOW = {'e-mail address': [re.compile(rb'noreply@anthropic\.com')]}
SKIP_DIRS = {'.venv', 'work', 'node_modules', '__pycache__', '.git'}


def files(root):
    for p in sorted(root.rglob('*')):
        if p.is_file() and not (set(p.relative_to(REPO).parts) & SKIP_DIRS):
            yield p


def content(p):
    b = p.read_bytes()
    if p.suffix == '.pdf':
        parts = [b]
        for m in re.finditer(rb'stream\r?\n(.*?)\r?\nendstream', b, re.S):
            try:
                parts.append(zlib.decompress(m.group(1)))
            except zlib.error:
                pass
        return b'\n'.join(parts)
    return b


def scan():
    roots = [REPO / 'datasets', REPO / 'evaluation', REPO / 'pipelines']
    singles = [REPO / 'README.md', REPO / 'legacy' / 'README.md']
    bad = []
    for p in [f for r in roots for f in files(r)] + singles:
        if p.suffix in ('.tif', '.zip'):
            continue
        b = content(p)
        for name, rx in PATTERNS.items():
            for mt in rx.finditer(b):
                if any(a.search(mt.group(0)) for a in ALLOW.get(name, [])):
                    continue
                bad.append((str(p.relative_to(REPO)), name))
                break
    logs = [p for p in REPO.rglob('*.log') if 'legacy' not in p.parts and not (set(p.parts) & SKIP_DIRS)]
    for p in logs:
        bad.append((str(p.relative_to(REPO)), 'a .log file outside legacy/'))
    for f, why in bad:
        print(f'  {f}: {why}')
    print('release scan: clean' if not bad else f'release scan: {len(bad)} problem(s)')
    return 1 if bad else 0


def sums():
    folders = [(d.id, d.folder) for d in ALL_DS.values()] + [('_shared', REPO / 'datasets' / '_shared')]
    for name, folder in folders:
        lines = []
        for p in files(folder):
            if p.name == 'SHA256SUMS':
                continue
            lines.append(f'{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(folder).as_posix()}')
        (folder / 'SHA256SUMS').write_text('\n'.join(lines) + '\n')
        print(name, len(lines), 'files')
    return 0


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'scan'
    sys.exit({'scan': scan, 'sums': sums}[cmd]())

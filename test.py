"""Compare projection and compact JSON output against Python's standard library."""
import json
import os
import random
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

binary = Path(__file__).resolve().parent / 'out' / 'cleverquery'
rng = random.Random(514)
checks = 0


def check(args, expected, status=0):
    global checks
    p = subprocess.run([binary, src.name, *args], cwd=src.parent,
                       env=dict(os.environ, CLEVER_ROOT=str(src.parent)), capture_output=True)
    assert p.returncode == status, (args, p.returncode, p.stderr)
    if expected is not None:
        assert p.stdout == expected, (args, len(p.stdout), len(expected), p.stdout[:80])
    checks += 1


with TemporaryDirectory() as tmp:
    src = Path(tmp).resolve() / 'rows'
    rows = []
    for i in range(8000):
        name = rng.choice(['a\nb', '🟧', 'He said "no"', 'hi\tthere', '汉字', '', 'A' * 100])
        pairs = [('user', {'name': name, 'num': i}), ('n', -i), ('a/b', {'~': ['z']}),
                 ('bool', True), ('list', [None, 'a', i])]
        rng.shuffle(pairs)
        rows.append(dict(pairs))

    lines = [json.dumps(r, ensure_ascii=i % 2 == 0).encode() for i, r in enumerate(rows)]
    names = ''.join(r['user']['name'] + '\n' for r in rows).encode()
    compact = ''.join(json.dumps(r, ensure_ascii=False, separators=(',', ':')) + '\n'
                      for r in rows).encode()

    src.write_bytes(b'\r\n'.join(lines))
    check([], names)
    check(['/a~1b/~0/0'], b'z\n' * len(rows))
    check(['format'], compact)
    check(['/n'], None, 4)
    check(['/missing'], None, 4)

    with src.open('wb') as f:
        for _ in range(34):
            f.write(b'\n'.join(lines) + b'\n')
    assert src.stat().st_size > 32 * 1024 * 1024
    check([], names * 34)
    check(['format'], compact * 34)

    large = b'X' * 570000
    src.write_bytes((b'{"user":{"name":"' + large + b'"}}\n') * 3)
    check([], (large + b'\n') * 3)
    check(['format'], src.read_bytes())
    for invalid in (b'{"missing":3', b'"' + b'x' * 4194304 + b'"'):
        src.write_bytes(invalid)
        check(['format'], None, 4)
    for empty in (b'', b'\n\n'):
        src.write_bytes(empty)
        check([], b'')
        check(['format'], b'')

print(checks, 'tests passed')

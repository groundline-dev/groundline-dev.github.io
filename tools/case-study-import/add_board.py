#!/usr/bin/env python3
"""Add or update diagram boards from the Groundline Diagrams artifact.

    python3 -I tools/case-study-import/add_board.py <files or folders>

Give it each board's light and dark files (<name>-light.dc.html and
<name>-dark.dc.html), or a folder that holds them. For each board it copies the
light file into boards/ and saves the dark file's colour values in
boards/dark-wrappers.json. Run the importer afterwards.
"""
import json, re, shutil, sys
from pathlib import Path

BOARDS = Path(__file__).resolve().parent / 'boards'
DARK_JSON = BOARDS / 'dark-wrappers.json'
# the board's wrapper: the first div with a style that sets --bg
WRAPPER = re.compile(r'<div class="[\w-]+" style="([^"]*--bg:[^"]*)"')


def dark_values(path):
    m = WRAPPER.search(path.read_text(encoding='utf8'))
    if not m:
        sys.exit(f'{path.name}: no wrapper div with colour values found')
    return ';'.join(f'{k}:{v.strip()}' for k, v in re.findall(r'(--[\w-]+):([^;]+)', m.group(1))
                    if k not in ('--font', '--mono'))


def main(args):
    files = []
    for a in map(Path, args):
        files += sorted(a.glob('*.dc.html')) if a.is_dir() else [a]
    by_name = {}
    for f in files:
        m = re.fullmatch(r'(.+)-(light|dark)\.dc\.html', f.name)
        if not m:
            sys.exit(f'{f.name}: expected <name>-light.dc.html or <name>-dark.dc.html')
        by_name.setdefault(m.group(1), {})[m.group(2)] = f
    if not by_name:
        sys.exit(__doc__)
    dark = json.loads(DARK_JSON.read_text(encoding='utf8'))
    for name, pair in sorted(by_name.items()):
        if set(pair) != {'light', 'dark'}:
            missing = ({'light', 'dark'} - set(pair)).pop()
            sys.exit(f'{name}: the {missing} file is missing; give both')
        new = not (BOARDS / pair['light'].name).exists()
        shutil.copyfile(pair['light'], BOARDS / pair['light'].name)
        values = dark_values(pair['dark'])
        changed = dark.get(name) != values
        dark[name] = values
        print(f'{name}: {"added" if new else "updated"}'
              f'{", dark colours changed" if changed and not new else ""}')
    DARK_JSON.write_text(json.dumps(dark, indent=2, ensure_ascii=False) + '\n', encoding='utf8')


if __name__ == '__main__':
    main(sys.argv[1:])

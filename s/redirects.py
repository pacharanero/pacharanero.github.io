# SPDX-FileCopyrightText: 2026 Marcus Baw
# SPDX-License-Identifier: CC-BY-SA-4.0

"""Build the redirect pages or refresh the table for approved decks."""

import argparse
import json
from pathlib import Path
import re
import shutil
from tempfile import TemporaryDirectory


TABLE = Path('redirects.json')
SLIDES = 'https://slides.marcusbaw.com'
INDEX = 'https://marcusbaw.com/presentations/'
PAGE = '''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
{head}
</head>
<body><main><h1>{title}</h1><p><a href="{link}">{label}</a></p></main></body>
</html>
'''
DEEP_LINK = '''<script>
const aliases = %s;
const [alias, ...rest] = location.pathname.slice(1).split('/');
if (Object.hasOwn(aliases, alias)) {
  const base = new URL(aliases[alias] + '/', '%s/');
  const target = new URL(base.href + rest.join('/'));
  if (target.origin === base.origin && target.pathname.startsWith(base.pathname)) {
    target.search = location.search;
    target.hash = location.hash;
    location.replace(target.href);
  }
}
</script>'''


def record(pairs):
    table = {}
    for alias, deck in pairs:
        if not re.fullmatch(r'[a-z0-9][a-z0-9._-]*', alias):
            raise ValueError(f'Invalid old path: {alias}')
        if not re.fullmatch(r'[0-9]{4}-[a-z0-9]+(?:-[a-z0-9]+)*', deck):
            raise ValueError(f'Invalid deck folder: {deck}')
        if alias in table:
            raise ValueError(f'Duplicate old path: {alias}')
        table[alias] = deck
    return table


def from_inventory(inventory, decks):
    wanted = set(decks)
    pairs = []
    found = set()
    for row in inventory.read_text(encoding='utf-8').splitlines():
        fields = row.split('|')
        if len(fields) != 7:
            continue
        deck = fields[1].strip().strip('`')
        if deck in wanted:
            found.add(deck)
            pairs.extend((alias, deck) for alias in re.findall(r'`([^`]+)`', fields[5]))
    table = record(pairs)
    if wanted - set(table.values()) or wanted != found:
        raise ValueError('Some requested decks have no aliases in the inventory')
    return table


def build(table):
    output = Path('_site')
    if output.is_symlink() or (output.exists() and not output.is_dir()):
        raise ValueError('_site must be a generated directory')
    with TemporaryDirectory(dir='.', prefix='.build-') as work:
        staging = Path(work) / 'site'
        staging.mkdir()
        (staging / 'index.html').write_text(PAGE.format(title='Marcus Baw’s presentations', head='',
                                                       link=INDEX, label='Browse the presentations'), encoding='utf-8')
        (staging / '404.html').write_text(PAGE.format(title='Slide deck not found',
                                                     head=DEEP_LINK % (json.dumps(table), SLIDES),
                                                     link=INDEX, label='Browse the presentations'), encoding='utf-8')
        for alias, deck in table.items():
            target = f'{SLIDES}/{deck}/'
            head = f'''<link rel="canonical" href="{target}">
<meta http-equiv="refresh" content="0; url={target}">
<script>location.replace({json.dumps(target)} + location.search + location.hash);</script>'''
            folder = staging / alias
            folder.mkdir()
            (folder / 'index.html').write_text(PAGE.format(title='Slide deck moved', head=head,
                                                          link=target, label='Open the slide deck'), encoding='utf-8')
        if output.exists():
            shutil.rmtree(output)
        staging.rename(output)
    print(f'Built {len(table)} redirects in _site/.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--inventory', type=Path)
    parser.add_argument('decks', nargs='*')
    args = parser.parse_args()
    try:
        if args.inventory and args.decks:
            table = from_inventory(args.inventory, args.decks)
            TABLE.write_text(json.dumps(table, indent=2, sort_keys=True) + '\n', encoding='utf-8')
        elif args.inventory or args.decks:
            parser.error('provide --inventory and all approved deck names together')
        else:
            table = json.loads(TABLE.read_text(encoding='utf-8'), object_pairs_hook=record)
            if not isinstance(table, dict) or not table:
                raise ValueError('Expected a non-empty redirect table')
            build(table)
    except (OSError, TypeError, ValueError) as exc:
        parser.exit(1, f'{exc}\n')


if __name__ == '__main__':
    main()

"""Validate all works before grouping them for display."""
from pathlib import Path
import re


def select_examples(data, styles):
    selected, seen = [], set()
    for entry in data['samples']:
        style, path = entry['s'], entry['file']
        if style not in styles:
            raise ValueError('Unknown gallery style '+style)
        key = 'ref-' + entry.get('slug', Path(path).stem)
        if not re.fullmatch('ref-[a-z0-9][a-z0-9-]{0,63}', key) or (style,key) in seen:
            raise ValueError('Invalid or duplicate gallery slug '+style+'/'+key)
        seen.add((style,key))
        selected.append(dict(entry, ref=key))
    return selected

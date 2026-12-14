"""Reject ambiguous Emergency exports before a build changes any packages."""
from pathlib import Path


def check_emergency_exports(root):
    decks = Path(root) / 'decks'
    canonical = decks / 'N4 Emergency Practice.apkg'
    extras = [p.name for p in decks.glob('*.apkg')
              if 'emergency' in p.name.lower() and p != canonical]
    if extras:
        raise ValueError(
            'Duplicate Emergency exports: ' + ', '.join(sorted(extras)) +
            '. Compare and consolidate into N4 Emergency Practice.apkg first; '
            'preserve the newest corrections and all released identities.')

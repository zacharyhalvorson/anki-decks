"""Attach the reviewed illustration catalog by exact word + reading, without schema changes."""
import hashlib
import html
import json
import re
import stat
import subprocess
import tempfile
from pathlib import Path

FIGURE = re.compile(r'<figure class="vocab-visual">.*?</figure>', re.S)

def visual_lookup(catalog):
    """Exact sense overrides take precedence over legacy word/reading artwork."""
    entries = json.loads((catalog / 'manifest.json').read_text())
    general = {(e['word'], e['reading']): e for e in entries}
    assert len(general) == len(entries), 'duplicate illustration keys'
    path = catalog / 'sense-overrides.json'
    overrides = json.loads(path.read_text()) if path.exists() else []
    senses = {(e['word'], e['reading'], e['meaning']): e for e in overrides}
    assert len(senses) == len(overrides), 'duplicate illustration sense keys'
    return general, senses

def select_visual(general, senses, fields):
    return senses.get(tuple(fields[:3]), general.get(tuple(fields[:2])))

def image_bytes(catalog, entry):
    """Keep original artwork; package a small transparent copy for card display."""
    source = catalog / 'images' / entry['image']
    fingerprint = hashlib.sha256(source.read_bytes())
    crop_args = []
    if 'banner_crop' in entry:
        # The transparent source includes safe margins. The card supplies its own.
        crop_args = ['-crop', *map(str, entry['banner_crop'])]
        fingerprint.update(' '.join(crop_args).encode('ascii'))
    digest = fingerprint.hexdigest()[:16]
    optimized = catalog / 'optimized' / (digest + '.webp')
    # An iCloud placeholder exists on disk but reading it can block indefinitely.
    # This cache is disposable: regenerate it from the authoritative source PNG.
    offline = optimized.exists() and bool(getattr(optimized.stat(), 'st_flags', 0) & getattr(stat, 'SF_DATALESS', 0x40000000))
    if not optimized.exists() or offline:
        optimized.parent.mkdir(exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=optimized.parent, suffix='.tmp.webp', delete=False) as handle:
            temporary = Path(handle.name)
        try:
            subprocess.run(['cwebp', '-quiet', '-q', '85', '-m', '6', *crop_args,
                            '-resize', '1200', '0', str(source), '-o', str(temporary)], check=True)
            temporary.replace(optimized)
        finally:
            temporary.unlink(missing_ok=True)
    return optimized.read_bytes()

def apply_visuals(con, media, root, now):
    catalog = Path(root) / 'assets/card-visuals'
    lookup, senses = visual_lookup(catalog)
    added, illustrated, changed = {}, 0, 0
    models = json.loads(con.execute('select models from col').fetchone()[0])
    for nid, mid, fields, modified in con.execute('select id, mid, flds, mod from notes').fetchall():
        names = [f['name'] for f in models[str(mid)]['flds']]
        assert names[:3] == ['Word', 'Reading', 'Meaning'] and names[7] == 'KanjiBreakdown'
        f = fields.split('\x1f')
        entry = select_visual(lookup, senses, f)
        if entry is None:
            continue
        blob = image_bytes(catalog, entry)
        filename = 'vocab_visual_' + hashlib.sha256(blob).hexdigest()[:16] + '.webp'
        if filename not in media.values():
            index = str(max(map(int, media), default=-1) + 1)
            media[index] = filename
            added[index] = blob
        figure = '<figure class="vocab-visual"><img src="' + filename + '" alt="' + html.escape(entry['alt'], quote=True) + '"></figure>'
        f[7] = figure + FIGURE.sub('', f[7])
        updated = '\x1f'.join(f)
        if updated != fields:
            con.execute('update notes set flds=?, mod=?, usn=-1 where id=?', (updated, max(now, modified + 1), nid))
            changed += 1
        illustrated += 1
    return added, illustrated, changed

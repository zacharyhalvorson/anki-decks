#!/usr/bin/env python3
"""Apply reviewed sentence-reading corrections without changing identities or audio.

Run after apply_templates.py 'JLPT N4' to package the reviewed rise illustration.
The correction ledger is explicit and idempotent; unexpected source text stops
rather than overwriting someone else's edits. Pass --baseline for full release
verification against the package saved before the repair.
"""
import argparse, copy, hashlib, json, os, re, sqlite3, time, zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'assets/n4-repair'
SEP = '<hr class="ex-sep">'
FIGURE = re.compile(r'<figure class="vocab-visual">.*?</figure>', re.S)

def digest(blob): return hashlib.sha256(blob).hexdigest()
def plain(text): return re.sub(r'\[[^\]]*\]', '', text).replace(' ', '')
def refs(text): return set(re.findall(r'(?:src="|\[sound:)([^"\]]+)', text))
def read(path):
    z = zipfile.ZipFile(path)
    c = sqlite3.connect(':memory:'); c.deserialize(z.read('collection.anki21'))
    return z, c, json.loads(z.read('media'))

def repair(path, baseline=None):
    ledger = json.loads((DATA / 'furigana-corrections.json').read_text())
    z,c,media = read(path); now = int(time.time()); changed = 0
    if baseline:
        old,oc,om=read(baseline)
        try:
            before=dict(oc.execute('select id,flds from notes'))
            for nid,raw in c.execute('select id,flds from notes').fetchall():
                f=raw.split('\x1f');b=before[nid].split('\x1f')
                # Re-encoding untouched artwork is unnecessary for this repair.
                # Keep its original figure and bytes; the changed rise sense is intentional.
                if f[0]!='上がる' and f[7]!=b[7]:
                    assert FIGURE.sub('',f[7])==FIGURE.sub('',b[7])
                    assert re.search(r'alt="([^"]*)"',f[7])[1]==re.search(r'alt="([^"]*)"',b[7])[1]
                    assert refs(b[7])<=set(media.values())
                    f[7]=b[7];c.execute('update notes set flds=? where id=?',('\x1f'.join(f),nid))
        finally:old.close();oc.close()
    try:
        for entry in ledger['corrections']:
            raw,mod = c.execute('select flds,mod from notes where id=?', (entry['nid'],)).fetchone()
            f=raw.split('\x1f')
            assert f[:3]==[entry[k] for k in ['word','reading','meaning']], entry['word']
            assert f[5] in (entry['before'],entry['after'],*entry.get('unreleased_intermediate',[])), ('Source changed; review again',entry['word'])
            if f[5]==entry['after']: continue
            f[5]=entry['after']
            assert all(plain(fu)==ja for ja,fu in zip(f[4].split(SEP),f[5].split(SEP)))
            c.execute('update notes set flds=?,mod=?,usn=-1 where id=?', ('\x1f'.join(f),max(now,mod+1),entry['nid']))
            changed+=1
        used=set().union(*(refs(raw) for raw, in c.execute('select flds from notes')))
        keep={k:v for k,v in media.items() if v.startswith('_') or v in used}
        removed=len(media)-len(keep)
        if not changed and not removed: return
        c.execute('update col set mod=?',(now*1000,));c.commit()
        assert c.execute('pragma integrity_check').fetchone()[0]=='ok'
        staged=path.with_suffix('.apkg.tmp')
        with zipfile.ZipFile(staged,'w') as out:
            for info in z.infolist():
                key=info.filename
                if key in media and key not in keep: continue
                blob=c.serialize() if key=='collection.anki21' else json.dumps(keep,ensure_ascii=False).encode() if key=='media' else z.read(key)
                out.writestr(copy.copy(info),blob)
        with zipfile.ZipFile(staged) as check: assert check.testzip() is None
    finally:
        z.close();c.close()
    os.replace(staged,path)
    print('Corrected',changed,'notes; pruned',removed,'unreferenced media files')

def verify(path,baseline=None):
    ledger=json.loads((DATA/'furigana-corrections.json').read_text())
    corrections={e['nid']:e for e in ledger['corrections']}
    z,c,media=read(path); files=set(media.values())
    try:
        assert z.testzip() is None and c.execute('pragma integrity_check').fetchone()[0]=='ok'
        notes=c.execute('select * from notes order by id').fetchall()
        cards=c.execute('select * from cards order by id').fetchall()
        assert len(notes)==1150 and len(cards)==2300
        assert len(files)==len(media) and all(k in z.namelist() for k in media)
        assert all(v.isascii() for v in files)
        illustrated=0;used=set()
        for n in notes:
            f=n[6].split('\x1f'); assert len(f)==10
            assert len(f[4].split(SEP))==len(f[6].split(SEP))==2
            if f[5]:
                assert len(f[5].split(SEP))==2
                assert all(plain(fu)==ja for ja,fu in zip(f[4].split(SEP),f[5].split(SEP)))
                assert not re.search(r'\[[^\]]*/',f[5]), ('Dictionary alternatives in a sentence',f[0])
            assert len(re.findall(r'<audio src="[^"]+" preload="none"></audio>',f[9]))==2
            assert refs(n[6])<=files
            used.update(refs(n[6]));illustrated+=bool(FIGURE.search(f[7]))
            if n[0] in corrections: assert f[5]==corrections[n[0]]['after'] and n[4]==-1
        assert not [v for v in files if not v.startswith('_') and v not in used]
        first=c.execute('select n.flds from cards c join notes n on n.id=c.nid order by c.due,c.ord,c.id limit 1').fetchone()[0].split('\x1f')
        assert FIGURE.search(first[7]), 'First new card must resolve its illustration'
        models=json.loads(c.execute('select models from col').fetchone()[0])
        for m in models.values():
            assert len(m['flds'])==10 and len(m['tmpls'])==2
            for t in m['tmpls']:
                assert 'data-notap' not in t['qfmt'] and 'data-notap' in t['afmt']
        report={'package_sha256':digest(path.read_bytes()),'notes':len(notes),'cards':len(cards),'sentences_audited':2300,'corrected_notes':len(corrections),'illustrated_notes':illustrated,'first_new_card':first[0],'media_resolve':True,'unreferenced_field_media':0,'furigana_roundtrips':True,'schema_and_tap_guards':True}
        if baseline:
            old,oc,om=read(baseline)
            try:
                before=oc.execute('select * from notes order by id').fetchall()
                assert cards==oc.execute('select * from cards order by id').fetchall()
                assert c.execute('select * from revlog order by id').fetchall()==oc.execute('select * from revlog order by id').fetchall()
                assert len(before)==len(notes)
                for a,b in zip(before,notes):
                    assert all(a[i]==b[i] for i in range(len(a)) if i not in [3,4,6]), ('Identity/metadata changed',a[0])
                    af,bf=a[6].split('\x1f'),b[6].split('\x1f')
                    assert all(af[i]==bf[i] for i in range(10) if i not in [5,7]),('Content/audio changed',af[0])
                    assert FIGURE.sub('',af[7])==FIGURE.sub('',bf[7]),('Kanji changed',af[0])
                    if af[7]!=bf[7]: assert bf[0]=='上がる',('Unexpected illustration change',af[0])
                    if af[5]!=bf[5]:assert a[0] in corrections and af[5]==corrections[a[0]]['before']
                reverse={v:k for k,v in media.items()}
                audio=[v for v in om.values() if v.endswith('.mp3') and v in used]
                for k,v in om.items():
                    if v.endswith('.mp3') and v in used:assert old.read(k)==z.read(reverse[v]),('Recording changed',v)
                for name in ['collection.anki2','meta']:assert old.read(name)==z.read(name)
                report.update(baseline_sha256=digest(baseline.read_bytes()),identities_and_scheduling_preserved=True,japanese_english_and_audio_fields_preserved=True,recording_bytes_preserved=len(audio),stub_and_meta_preserved=True)
            finally:old.close();oc.close()
        report['existing_audio_defects_queued']=len(json.loads((DATA/'audio-blockers.json').read_text())['cases'])
        report['audio_repair_blocker']='ElevenLabs zero remaining credits'
        (DATA/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
        print(json.dumps(report,ensure_ascii=False))
    finally:z.close();c.close()

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('package',nargs='?',type=Path,default=ROOT/'decks/JLPT N4.apkg');p.add_argument('--verify',action='store_true');p.add_argument('--baseline',type=Path);a=p.parse_args()
    if not a.verify:repair(a.package,a.baseline)
    verify(a.package,a.baseline)

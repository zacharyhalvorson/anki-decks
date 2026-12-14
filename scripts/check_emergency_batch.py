"""Verify an Emergency batch against its pre-build snapshot and media hashes."""
from pathlib import Path
import hashlib,json,re,sys
from extend_emergency import read,refs,ROOT,SEP,save

batch=json.loads(Path(sys.argv[1]).read_text());work=ROOT/batch['work_directory']
base=json.loads((work/'baseline.json').read_text());path=ROOT/'decks/N4 Emergency Practice.apkg'
z,c,media=read(path);members={v:k for k,v in media.items()};files=set(members)
notes=c.execute('select * from notes order by id').fetchall();cards=c.execute('select * from cards order by id').fetchall()
models=json.loads(c.execute('select models from col').fetchone()[0]);decks=json.loads(c.execute('select decks from col').fetchone()[0])
expected=len(base['notes'])+len(batch['rows']);byid={n[0]:n for n in notes};bycard={x[0]:x for x in cards}
assert c.execute('pragma integrity_check').fetchone()[0]=='ok' and z.testzip() is None
assert len(notes)==expected and len(cards)==expected*2
assert len({n[1] for n in notes})==len({tuple(n[6].split(chr(31))[:2]) for n in notes})==expected
assert all(list(byid[n[0]])==n for n in base['notes'])
assert all(list(bycard[x[0]])==x for x in base['cards'])
assert decks==base['decks'] and set(models)==set(base['models'])
for key,model in models.items():
    old=base['models'][key]
    assert model['id']==old['id'] and model['flds']==old['flds'] and len(model['flds'])==10
    assert [(t['name'],t['ord']) for t in model['tmpls']]==[(t['name'],t['ord']) for t in old['tmpls']]
    assert len(model['tmpls'])==2 and model['mod']>old['mod'] and model['usn']==-1
    for t in model['tmpls']:
        assert 'data-notap' not in t['qfmt'] and 'tap-shield' not in t['qfmt']
        assert 'data-notap' in t['afmt'] and 'tap-shield' in t['afmt']
for name in ['collection.anki2','meta']:assert hashlib.sha256(z.read(name)).hexdigest()==base['stub_sha256' if name=='collection.anki2' else 'meta_sha256']
allrefs=set();originalrefs=set().union(*(refs(n[6]) for n in base['notes']))
for name in originalrefs:assert hashlib.sha256(z.read(members[name])).hexdigest()==base['media_sha256'][name]
new_keys={tuple(r['fields'][:2]) for r in batch['rows']};packaged={}
for n in notes:
    f=n[6].split(chr(31));assert len(f)==10;allrefs.update(refs(n[6]));packaged[tuple(f[:2])]=f
    assert len(f[4].split(SEP))==len(f[6].split(SEP))==2
    assert f[4].split(SEP)[0]!=f[4].split(SEP)[1]
    assert len(re.findall('<audio src=',f[9]))==2 and len(re.findall('<figure class="vocab-visual">',f[7]))==1
    assert all(fn.startswith('elevenlabs_') for fn in re.findall('src="([^"]+)"',f[9]))
    if f[5]:
        assert len(f[5].split(SEP))==2
        for ja,fu in zip(f[4].split(SEP),f[5].split(SEP)):
            assert re.sub(r'([^\s\[\]<>]+)\[([^\]]+)\]',r'\1',fu).replace(' ','')==ja
    if tuple(f[:2]) in new_keys:
        assert n[4]==-1
        assert set(re.findall('[一-龯]',f[0]))<=set(re.findall('<span class="k-char">(.*?)</span>',f[7]))
assert allrefs<=files and len(media)==len(files) and all(k in z.namelist() for k in media)
assert all(fn.isascii() for fn in files)
assert not [fn for fn in files if not fn.startswith('_') and fn not in allrefs]
for row in batch['rows']:
    f=packaged[tuple(row['fields'][:2])]
    assert all(f[i]==row['fields'][i] for i in [0,1,2,3,4,5,6])
    if row['source_deck']=='JLPT N4':
        source,sc,sm=read(ROOT/'decks/JLPT N4.apkg');sm={v:k for k,v in sm.items()}
        for name in refs(f[8]+f[9]):assert z.read(members[name])==source.read(sm[name])
        source.close();sc.close()
for nid,count,ords in c.execute('select nid,count(*),group_concat(ord) from cards group by nid'):
    assert count==2 and set(ords.split(','))=={'0','1'}
for name,digest in base['other_decks_sha256'].items():assert hashlib.sha256((ROOT/'decks'/name).read_bytes()).hexdigest()==digest
asset=(ROOT/'assets/_kanji_strokes.js').read_bytes();filename='_kanji_strokes_'+hashlib.md5(asset).hexdigest()[:8]+'.js'
assert z.read(members[filename])==asset
strokes=json.loads(asset.decode().removeprefix('window.KANJI_STROKES=').strip().removesuffix(';'))
assert len(strokes['米'])==6
audio=json.loads((ROOT/batch['audio_report']).read_text())
for sentence,item in audio.items():
    assert hashlib.sha256(z.read(members[item['filename']])).hexdigest()==item['sha256']
    assert item.get('whisper_final') and not item['isolated_tail_candidates']
report={'notes':expected,'cards':len(cards),'added_notes':len(batch['rows']),'skipped':batch['skipped'],
 'all_original_notes_unchanged':True,'original_card_rows_unchanged':len(base['cards']),
 'original_field_media_hashes_preserved':len(originalrefs),'schema_and_model_deck_ids_preserved':True,
 'other_deck_packages_unchanged':True,'legacy_stub_and_meta_unchanged':True,
 'illustrated_notes':expected,'two_examples_and_elevenlabs_clips_per_note':True,
 'new_individual_example_recordings':len(audio),'reused_verified_n4_sentences':sum(not r['needs_examples'] for r in batch['rows'])*2,
 'all_media_resolve':True,'unused_non_template_media':[],'new_kanji_stroke_paths':{'米':6},
 'isolated_audio_tail_flags':0,'size_bytes':path.stat().st_size,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
 'live_anki_imported':False,'ankiweb_synced':False}
browser=ROOT/'assets/emergency-practice'/Path(sys.argv[1]).name.replace('additions-','browser-check-')
if browser.exists():report['packaged_browser_views']=json.loads(browser.read_text())['views']
save(ROOT/batch['build_report'],report)
print(json.dumps(report,ensure_ascii=False));z.close();c.close()

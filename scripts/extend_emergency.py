"""Append the December 2026 requested vocabulary without live Anki writes."""
from pathlib import Path
import hashlib, json, re, sqlite3, time, zipfile, sys
ROOT=Path(__file__).resolve().parents[1]
from emergency_export_guard import check_emergency_exports
check_emergency_exports(ROOT)
DATA=ROOT/'assets/emergency-practice'
WORK=ROOT/'_to_delete/emergency-extension'
SEP='<hr class="ex-sep">'
REQUESTED='経験 食堂 混む 港 小説 日記 夏 春 場所 濡れる 気分 案内 用意 賛成 挨拶 相談 迎えて 拾って 安全 自由 入口 丁寧 寝坊 苦い 枯れている 腕 割る 落とす 遅刻する 連絡'.split()
ALIASES={'賛成':'賛成する','相談':'相談する','迎えて':'迎える','拾って':'拾う','枯れている':'枯れる'}

def read(path):
    z=zipfile.ZipFile(path);c=sqlite3.connect(':memory:');c.deserialize(z.read('collection.anki21'))
    return z,c,json.loads(z.read('media'))

def refs(text):return set(re.findall(r'(?:src="|\[sound:)([^"\]]+)',text))
def save(path,value):path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')

def prepare():
    WORK.mkdir(parents=True,exist_ok=True)
    z,c,m=read(ROOT/'decks/N4 Emergency Practice.apkg')
    if not (WORK/'baseline.json').exists():
        save(WORK/'baseline.json',{'notes':c.execute('select * from notes order by id').fetchall(),'cards':c.execute('select * from cards order by id').fetchall(),'models':json.loads(c.execute('select models from col').fetchone()[0]),'decks':json.loads(c.execute('select decks from col').fetchone()[0]),'stub_sha256':hashlib.sha256(z.read('collection.anki2')).hexdigest(),'meta_sha256':hashlib.sha256(z.read('meta')).hexdigest()})
    baseline=json.loads((WORK/'baseline.json').read_text())
    have={r[6].split(chr(31))[0] for r in baseline['notes']};z.close();c.close()
    sources={}
    for deck in ['JLPT N4','GENKI II Vocab','JLPT N5','GENKI I Vocab']:
        z,c,m=read(ROOT/'decks'/(deck+'.apkg'))
        for raw,tags in c.execute('select flds,tags from notes'):
            f=raw.split(chr(31));sources.setdefault(f[0],{'source_deck':deck,'source_word':f[0],'fields':f,'tags':tags})
        z.close();c.close()
    custom={
      '港':['みなと','harbor; port','Noun', ['港に船が着きました。','この港から島へ行く船が出ます。'], ['港[みなと]に船が着きました。','この 港[みなと]から島へ行く船が出ます。'], ['A ship arrived at the harbor.','Boats to the island leave from this port.']],
      '濡れる':['ぬれる','to get wet','Ichidan Verb',['雨で服が濡れました。','髪が濡れているので、乾かしてから寝ます。'],['雨で服が 濡[ぬ]れました。','髪[かみ]が 濡[ぬ]れているので、 乾[かわ]かしてから寝ます。'],['My clothes got wet in the rain.',"My hair is wet, so I'll dry it before going to bed."]],
      '気分':['きぶん','feeling; mood','Noun',['今日は気分がいいです。','気分が悪いので、少し休んでもいいですか。'],['今日は 気分[きぶん]がいいです。','気分[きぶん]が悪いので、少し休んでもいいですか。'],["I feel good today.","I feel unwell, so may I rest for a little while?"]],
      '用意':['ようい','preparation; getting ready','Noun / する-verb',['夕ご飯の用意をしています。','旅行に行く前に、必要な物を用意しておきます。'],['夕ご飯の 用意[ようい]をしています。','旅行に行く前に、 必要[ひつよう]な物を 用意[ようい]しておきます。'],["I'm preparing dinner.","I'll get the things I need ready before going on the trip."]],
      '寝坊':['ねぼう','oversleeping; sleeping in','Noun / する-verb',['今朝は寝坊してしまいました。','明日は早く出かけるので、寝坊しないようにします。'],['今朝は 寝坊[ねぼう]してしまいました。','明日は早く出かけるので、 寝坊[ねぼう]しないようにします。'],['I overslept this morning.',"I'm leaving early tomorrow, so I'll try not to oversleep."]]
    }
    rows=[];skipped=[]
    for request in REQUESTED:
        word=ALIASES.get(request,request)
        if word in have:skipped.append({'requested':request,'existing':word});continue
        if word in custom:
            reading,meaning,pos,ja,fu,en=custom[word]
            f=[word,reading,meaning,pos,SEP.join(ja),SEP.join(fu),SEP.join(en),'','','']
            row={'requested':request,'fields':f,'tags':' JLPT-N4 emergency-practice added-2026-12-01 ','source_deck':None}
        else:
            row=dict(sources['入り口' if word=='入口' else word]);row['fields']=row['fields'].copy();row['fields'][0]=word;row['requested']=request
        row['needs_examples']=row['source_deck']!='JLPT N4'
        if row['needs_examples']:row['fields'][9]=''
        rows.append(row)
    save(DATA/'additions-2026-12-01.json',{'requested':REQUESTED,'skipped':skipped,'rows':rows})
    print('Prepared',len(rows),'additions;',len(skipped),'already present;',sum(r['needs_examples'] for r in rows)*2,'new example clips')

def build():
    sys.path.insert(0,str(ROOT/'scripts'))
    from build_genki1 import kanji_resources, reuse_packaged_artwork
    from card_visuals import apply_visuals
    d=json.loads((DATA/'additions-2026-12-01.json').read_text());rows=d['rows']
    audio=json.loads((DATA/'new-audio-2026-12-01.json').read_text())
    baseline=json.loads((WORK/'baseline.json').read_text())
    path=ROOT/'decks/N4 Emergency Practice.apkg';z,c,m=read(path)
    blobs={m[k]:z.read(k) for k in m};now=int(time.time())
    original=c.execute('select * from notes order by id').fetchall();cards=c.execute('select * from cards order by id').fetchall()
    mid=original[0][2];did=cards[0][2];kanji=kanji_resources()
    kanji['濡']=(DATA/'new-kanji-2026-12-01.html').read_text().strip()
    for r in rows:
        f=r['fields'].copy()
        if r['source_deck']:
            source,_,sm=read(ROOT/'decks'/(r['source_deck']+'.apkg'))
            for k,name in sm.items():
                if name in refs(chr(31).join(f)):blobs[name]=source.read(k)
            source.close()
        else:
            f[7]='\n'.join(kanji[ch] for ch in dict.fromkeys(re.findall('[一-龯]',f[0])))
            name='emergency_wd_'+hashlib.md5(('gtts-ja:'+f[1]).encode()).hexdigest()[:16]+'.mp3'
            blobs[name]=(WORK/'audio'/name).read_bytes();f[8]='[sound:'+name+']'
        if r['needs_examples']:
            f[9]=''
            for sentence in f[4].split(SEP):
                name=audio[sentence]['filename'];blobs[name]=(WORK/'audio'/name).read_bytes()
                f[9]+='<audio src="'+name+'" preload="none"></audio>'
        guid=hashlib.sha256(('emergency:'+f[0]+':'+f[1]).encode()).hexdigest()[:20]
        existing=c.execute('select id,flds from notes where guid=?',(guid,)).fetchone()
        if existing:
            old=existing[1].split(chr(31))
            if old[9]!=f[9]:
                old[9]=f[9];c.execute('update notes set flds=?,mod=?,usn=-1 where id=?',(chr(31).join(old),now,existing[0]))
            continue
        nid=1870000000000+int(hashlib.sha256(guid.encode()).hexdigest()[:8],16)
        tags=' '.join(sorted(set(r['tags'].split())|{'emergency-practice','added-2026-12-01'}))
        c.execute('insert into notes values (?,?,?,?,?,?,?,?,?,?,?)',(nid,guid,mid,now,-1,' '+tags+' ',chr(31).join(f),f[0],int(hashlib.sha1(f[0].encode()).hexdigest()[:8],16),0,''))
        due=(c.execute('select max(due) from cards where type=0').fetchone()[0] or 0)+1
        for ordinal in [0,1]:c.execute('insert into cards values (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',(nid*2+ordinal,nid,did,ordinal,now,-1,0,0,due,0,0,0,0,0,0,0,0,''))
    for name,blob in blobs.items():
        if name not in m.values():m[str(max(map(int,m),default=-1)+1)]=name
    reuse_packaged_artwork()
    added,illustrated,_=apply_visuals(c,m,str(ROOT),now)
    for k,blob in added.items():blobs[m[k]]=blob
    # Existing Emergency artwork has reviewed framing. Keep its exact released
    # fields even when the general catalog offers another matching illustration.
    baseline_ids={n[0] for n in baseline['notes']}
    for n in original:
        if n[0] in baseline_ids:c.execute('update notes set flds=?,mod=?,usn=? where id=?',(n[6],n[3],n[4],n[0]))
    c.execute('update col set mod=?',(now*1000,));c.commit()
    needed=set().union(*(refs(f) for f, in c.execute('select flds from notes')))
    m={k:v for k,v in m.items() if v.startswith('_') or v in needed}
    assert len(baseline['notes'])==40 and len(baseline['cards'])==80
    for n in original:
        after=c.execute('select * from notes where id=?',(n[0],)).fetchone()
        if n[0] in baseline_ids:assert after==n,('Existing note changed',n[0])
        else:assert all(n[i]==after[i] for i in range(len(n)) if i not in (3,4,6)),('Note identity changed',n[0])
    for card in cards:assert c.execute('select * from cards where id=?',(card[0],)).fetchone()==card
    assert illustrated==66 and len(needed-set(m.values()))==0
    assert c.execute('select count(*) from notes').fetchone()[0]==66
    temp=path.with_suffix('.apkg.tmp')
    with zipfile.ZipFile(temp,'w') as out:
        for name in ['collection.anki2','meta']:out.writestr(name,z.read(name))
        out.writestr('collection.anki21',c.serialize(),zipfile.ZIP_DEFLATED)
        out.writestr('media',json.dumps(m),zipfile.ZIP_DEFLATED)
        for k,name in m.items():out.writestr(k,blobs[name],zipfile.ZIP_STORED if name.endswith(('.mp3','.webp')) else zipfile.ZIP_DEFLATED)
    z.close();c.close();temp.replace(path)
    print('Built 66 notes / 132 cards; 66 illustrations; original 40 notes and 80 cards unchanged')

def add_batch(batch_path):
    """Append a reviewed batch; preserve all already released content and media."""
    from build_genki1 import kanji_resources, reuse_packaged_artwork
    from card_visuals import apply_visuals
    batch=json.loads(Path(batch_path).read_text());work=ROOT/batch['work_directory']
    baseline=json.loads((work/'baseline.json').read_text())
    audio=json.loads((ROOT/batch['audio_report']).read_text())
    path=ROOT/'decks/N4 Emergency Practice.apkg';z,c,media=read(path)
    original=c.execute('select * from notes order by id').fetchall();cards=c.execute('select * from cards order by id').fetchall()
    mid=original[0][2];did=cards[0][2];now=int(time.time());blobs={name:z.read(k) for k,name in media.items()}
    kanji=kanji_resources()
    for char,name in batch.get('kanji_html',{}).items():kanji[char]=(ROOT/name).read_text().strip()
    have={tuple(n[6].split(chr(31))[:2]) for n in original}
    for row in batch['rows']:
        f=row['fields'].copy()
        if tuple(f[:2]) in have:continue
        if row['source_deck']:
            source,con,sm=read(ROOT/'decks'/(row['source_deck']+'.apkg'))
            for k,name in sm.items():
                if name in refs(chr(31).join(f)):blobs[name]=source.read(k)
            source.close();con.close()
        else:
            f[7]='\n'.join(kanji[ch] for ch in dict.fromkeys(re.findall('[一-龯]',f[0])))
            name='emergency_wd_'+hashlib.md5(('gtts-ja:'+f[1]).encode()).hexdigest()[:16]+'.mp3'
            blobs[name]=(work/'audio'/name).read_bytes();f[8]='[sound:'+name+']'
        if row['needs_examples']:
            f[9]=''
            for sentence in f[4].split(SEP):
                name=audio[sentence]['filename'];blobs[name]=(work/'audio'/name).read_bytes()
                f[9]+='<audio src="'+name+'" preload="none"></audio>'
        guid=hashlib.sha256(('emergency:'+f[0]+':'+f[1]).encode()).hexdigest()[:20]
        nid=1870000000000+int(hashlib.sha256(guid.encode()).hexdigest()[:8],16)
        pos={'Particle':'particle','Expression':'expression','Noun':'noun','Noun / する-verb':'noun'}.get(f[3])
        tags=set(row['tags'].split())|{'emergency-practice','added-2026-12-01-batch2'}
        if pos:tags.add(pos)
        c.execute('insert into notes values (?,?,?,?,?,?,?,?,?,?,?)',(nid,guid,mid,now,-1,' '+' '.join(sorted(tags))+' ',chr(31).join(f),f[0],int(hashlib.sha1(f[0].encode()).hexdigest()[:8],16),0,''))
        due=(c.execute('select max(due) from cards where type=0').fetchone()[0] or 0)+1
        for ordinal in [0,1]:c.execute('insert into cards values (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',(nid*2+ordinal,nid,did,ordinal,now,-1,0,0,due,0,0,0,0,0,0,0,0,''))
        have.add(tuple(f[:2]))
    for name,blob in blobs.items():
        if name not in media.values():media[str(max(map(int,media),default=-1)+1)]=name
    reuse_packaged_artwork()
    added,illustrated,_=apply_visuals(c,media,str(ROOT),now)
    for k,blob in added.items():blobs[media[k]]=blob
    # Keep each released note's exact artwork, fields, metadata and scheduling.
    for n in original:c.execute('update notes set flds=?,mod=?,usn=? where id=?',(n[6],n[3],n[4],n[0]))
    c.execute('update col set mod=?',(now*1000,));c.commit()
    for n in original:assert c.execute('select * from notes where id=?',(n[0],)).fetchone()==n
    for card in cards:assert c.execute('select * from cards where id=?',(card[0],)).fetchone()==card
    expected=len(baseline['notes'])+len(batch['rows'])
    assert c.execute('select count(*) from notes').fetchone()[0]==expected
    assert c.execute('select count(*) from cards').fetchone()[0]==expected*2
    needed=set().union(*(refs(f) for f, in c.execute('select flds from notes')))
    media={k:v for k,v in media.items() if v.startswith('_') or v in needed}
    assert needed<=set(media.values()) and illustrated==expected
    for name in needed:
        if name in baseline['media_sha256']:assert hashlib.sha256(blobs[name]).hexdigest()==baseline['media_sha256'][name]
    temp=path.with_suffix('.apkg.tmp')
    with zipfile.ZipFile(temp,'w') as out:
        for name in ['collection.anki2','meta']:out.writestr(name,z.read(name))
        out.writestr('collection.anki21',c.serialize(),zipfile.ZIP_DEFLATED)
        out.writestr('media',json.dumps(media),zipfile.ZIP_DEFLATED)
        for k,name in media.items():out.writestr(k,blobs[name],zipfile.ZIP_STORED if name.endswith(('.mp3','.webp')) else zipfile.ZIP_DEFLATED)
    z.close();c.close()
    with zipfile.ZipFile(temp) as check:assert check.testzip() is None
    temp.replace(path)
    print('Built',expected,'notes /',expected*2,'cards;',illustrated,'illustrations; released notes, media and scheduling preserved')

if __name__=='__main__':
    if sys.argv[1]=='add-batch':add_batch(sys.argv[2])
    else:globals()[sys.argv[1]]()

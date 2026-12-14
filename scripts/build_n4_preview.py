#!/usr/bin/env python3
"""Extract the complete N4 package for phone-width browser verification."""
import hashlib,json,sqlite3,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'_to_delete/n4-repair/preview'
OUT.mkdir(parents=True,exist_ok=True);(OUT/'media').mkdir(exist_ok=True)
p=ROOT/'decks/JLPT N4.apkg'
with zipfile.ZipFile(p) as z:
 c=sqlite3.connect(':memory:');c.deserialize(z.read('collection.anki21'))
 models=json.loads(c.execute('select models from col').fetchone()[0]);media=json.loads(z.read('media'))
 notes=[{'nid':nid,'mid':str(mid),'fields':raw.split('\x1f')} for nid,mid,raw in c.execute('select n.id,n.mid,n.flds from notes n order by (select min(due) from cards where nid=n.id),n.id')]
 for member,name in media.items():(OUT/'media'/name).write_bytes(z.read(member))
 data={'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'models':models,'notes':notes}
 (OUT/'cards.js').write_text('window.deck='+json.dumps(data,ensure_ascii=False).replace('</','<\\/')+';\n')
(OUT/'index.html').write_text(r'''<!doctype html><meta charset="utf-8"><style>body{margin:0}iframe{display:block;width:375px;border:0;height:1800px}</style><iframe id="frame"></iframe><script src="cards.js"></script><script>
const frame=document.querySelector('iframe');let selected,ordinal;
function render(template,fields){for(const [key,value] of Object.entries(fields)){for(const [marker,keep] of [['#',!!value],['^',!value]]){const re=new RegExp('{{'+(marker==='^'?'\\^':marker)+key+'}}([\\s\\S]*?){{/'+key+'}}','g');template=template.replace(re,(_,body)=>keep?body:'');}}return template.replace(/{{([^{}]+)}}/g,(_,name)=>name.startsWith('furigana:')?fields[name.slice(9)].replace(/([^\s<>\[\]]+)\[([^\]]+)\]/g,'<ruby>$1<rt>$2</rt></ruby>'):fields[name]);}
function content(answer){const model=deck.models[selected.mid],fields=Object.fromEntries(model.flds.map((f,i)=>[f.name,selected.fields[i]]));let body=render(model.tmpls[ordinal][answer?'afmt':'qfmt'],fields);body=body.replace(/\[sound:([^\]]+)\]/g,'<a href="#" onclick="event.preventDefault();this.nextElementSibling.play()">Play</a><audio src="$1"></audio>');return '<!doctype html><html><head><meta charset="utf-8"><base href="media/"><style>'+model.css+'</style></head><body>'+body+'</body></html>';}
let paints=0;
function paint(doc){const parsed=new DOMParser().parseFromString(doc,'text/html'),live=frame.contentDocument;live.head.innerHTML=parsed.head.innerHTML;live.body.replaceChildren(...Array.from(parsed.body.childNodes).map(n=>live.importNode(n,true)));live.querySelectorAll('script').forEach(old=>{const fresh=live.createElement('script');for(const a of old.attributes)fresh.setAttribute(a.name,a.value);fresh.textContent=old.textContent;old.replaceWith(fresh);});}
window.selectCard=async(i,ord)=>{selected=deck.notes[i];ordinal=ord;if(frame.contentDocument?.querySelector('.card')&&++paints%40!==0){paint(content(false));}else{await new Promise(resolve=>{frame.onload=()=>{frame.onload=null;resolve()};frame.srcdoc=content(false);});}await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));};
window.flipCard=()=>paint(content(true));
</script>''')
print('Extracted',len(notes),'notes to',OUT)

(OUT/'gallery.html').write_text(r'''<!doctype html><meta charset="utf-8"><script src="cards.js"></script><style id="model"></style><style>body{margin:0!important;padding:0!important;max-width:none!important;background:white}body.nightMode{background:#1f1f1f}#grid{display:grid;grid-template-columns:repeat(3,375px);width:1125px}.tile{width:375px;height:151px;overflow:hidden}.tile figure{width:351px;margin:0 auto!important}.caption{font:11px system-ui;line-height:15px;margin:0 12px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}</style><div id="grid"></div><script>
document.querySelector('#model').textContent=Object.values(deck.models)[0].css;
const seen=new Set();window.images=deck.notes.filter(n=>{const name=n.fields[7].match(/<figure class="vocab-visual"><img src="([^"]+)"/);if(!name||seen.has(name[1]))return false;seen.add(name[1]);return true;});
window.showGallery=async(start,dark)=>{document.body.classList.toggle('nightMode',dark);const grid=document.querySelector('#grid');grid.replaceChildren();for(const n of images.slice(start,start+36)){const tile=document.createElement('div');tile.className='tile';tile.innerHTML=n.fields[7].match(/<figure class="vocab-visual">.*?<\/figure>/s)[0].replace(/src="/,'src="media/');const caption=document.createElement('div');caption.className='caption';caption.textContent=n.nid+' '+n.fields[0]+' — '+n.fields[2];tile.append(caption);grid.append(tile);}await Promise.all([...grid.querySelectorAll('img')].map(i=>i.decode()));};
</script>''')

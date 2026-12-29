"""Build the relative gallery in assets/ and optionally a portable offline file."""
import base64
import json
from pathlib import Path
import struct
import sys

root=Path(__file__).resolve().parent.parent
assets=root/'assets'
def load(file):
    return json.loads((root/file).read_text(encoding='utf8'))

data=load('assets/examples/works.json')
catalog=load('references/catalog.json')
styles={i['name'][6:]:i for i in catalog if i['name'].startswith('style-')}
# Gallery presentation order only. Keep the skill catalog unchanged.
for name in ('clean', 'minimal-sketch'):
    if name in styles:
        styles[name]=styles.pop(name)
data['styles']={k:i['aliases'][0] for k,i in styles.items()}
data['aliases']={k:i['aliases'] for k,i in styles.items()}
data['traits']={k:i['signature'] for k,i in styles.items()}
data['checks']={k:i['visualCheck'] for k,i in styles.items()}
data['imgs']={}
from gallery_data import select_examples
data['samples']=select_examples(data, styles)
raw={}
for i,entry in enumerate(data['samples']):
    key=str(i)
    rel=entry.pop('file')
    src=(assets/rel).resolve()
    assert src.is_relative_to(assets) and src.suffix=='.png'
    raw[key]=src.read_bytes()
    w,h=struct.unpack('>II',raw[key][16:24])
    assert h>entry['stride']*(entry['n']-1)+2*entry.get('inset',0)
    style=entry['s']
    assert style in data['aliases']
    entry.update(img=key,w=w,h=h)
    data['imgs'][key]=rel
assert {a['s'] for a in data['samples']} == set(data['aliases'])
for topic in {a['topic'] for a in data['samples'] if 'topic' in a}:
    group=[a for a in data['samples'] if a.get('topic')==topic]
    assert len({(a['s'],a.get('variant')) for a in group})==len(group)
    assert len({(a['t'],a['form'],a['k']) for a in group})==1
template=(root/'tools/gallery-template.html').read_text()
def write(out, prefix=""):
    data["prefix"]=prefix
    payload=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    out.write_text(template.replace('__DATA__',payload),encoding='utf8')
write(assets/'gallery.html')
write(assets/'styles/styles.html','../')
if len(sys.argv)>1:
    data['imgs']={k:'data:image/png;base64,'+base64.b64encode(b).decode() for k,b in raw.items()}
    write(Path(sys.argv[1]))

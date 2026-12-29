"""Build the web gallery against matching, already deployed style resources."""
from pathlib import Path
import hashlib, json, re, sys

root = Path(__file__).resolve().parents[1]
resources, out = map(Path, sys.argv[1:])
html = (root/'assets/gallery.html').read_text(encoding='utf-8')
match = re.search(r'^const db=(.*);$', html, re.M)
data = json.loads(match[1])
for entry in data['samples']:
    key = entry['img']
    style = 'style-' + entry['s']
    directory = resources/style/'references'
    examples = json.loads((directory/'manifest.json').read_text(encoding='utf-8'))['examples']
    ref, = [item for item in examples if item['id'] == entry['ref']]
    src = (root/'assets'/data['imgs'][key]).read_bytes()
    if hashlib.sha256(src).hexdigest() != ref['sha256'] or src != (directory/ref['file']).read_bytes():
        raise ValueError(entry['ref'])
    data['imgs'][key] = '../' + style + '/references/' + ref['file']
payload = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('<',r'\u003c')
html = html[:match.start(1)] + payload + html[match.end(1):]
out.mkdir(parents=True, exist_ok=True)
(out/'index.html').write_text(html,encoding='utf-8')
print(len(data['styles']), 'styles,',len(data['imgs']), 'images')

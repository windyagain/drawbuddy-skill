"""Build a single-entry skill and a separately deployable static resource tree."""
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

root = Path(__file__).resolve().parent.parent
out = Path(sys.argv[1]).resolve()
remote = out/'excalidraw'


def workbuddy_version(entry):
    """Validate the flat fields and block lists used by this repository's SKILL.md."""
    parts = entry.split('---\n', 2)
    if len(parts) != 3 or parts[0]:
        raise ValueError('Missing WorkBuddy frontmatter')
    fields = {}
    current = None
    for line in parts[1].splitlines():
        if not line.strip() or line.lstrip().startswith('#'):
            continue
        if line.lstrip().startswith('- ') and current in ('examples_zh', 'examples_en'):
            fields[current].append(line.strip()[2:])
            if len(fields[current]) > 3:
                raise ValueError(f'{current} supports at most 3 WorkBuddy examples')
            continue
        current, sep, value = line.partition(':')
        if not sep or not re.fullmatch(r'[a-z][a-z_]*',current) or current in fields:
            raise ValueError(f'Invalid or duplicate WorkBuddy field: {current}')
        if current in ('examples_zh', 'examples_en'):
            if value.strip():
                raise ValueError(f'Use a block list for {current}')
            fields[current] = []
        else:
            fields[current] = value.strip()
    # Keep the existing listing identity separate from the CLI/project name.
    for key, expected in (('name', 'drawbuddy'), ('display_name', '智能绘图'),
                          ('display_name_en', 'Smart Diagramming')):
        if fields.get(key) != expected:
            raise ValueError(f'WorkBuddy {key} must be {expected}')
    version = fields.get('version', '')
    if not re.fullmatch(r'\d+\.\d+\.\d+(?:-[\w.-]+)?', version):
        raise ValueError('Invalid WorkBuddy version')
    return version


version = workbuddy_version((root/'SKILL.md').read_text(encoding='utf-8'))
remote.mkdir(parents=True,exist_ok=False)
catalog = json.loads((root/'references/catalog.json').read_text())

def write_json(file, obj):
    file.write_text(json.dumps(obj, ensure_ascii=False, indent=2)+'\n',encoding='utf-8')

def searchable(names):
    terms = list(names)
    for name in names:
        if name.endswith('风'):
            terms.extend([name+'图卡', name[:-1].removesuffix('图')+'图卡'])
    return list(dict.fromkeys(terms))

groups = {item['name']: [] for item in catalog}
for item in catalog:
    if 'category' in item:
        groups[item['category']].append(item)
if len({i['name'] for i in catalog}) != len(catalog):
    raise ValueError('Duplicate resource identifier')

# Gallery images stay optional for small, text-only deployments.
examples = {}
works = root/'assets/examples/works.json'
if works.exists():
    from gallery_data import select_examples
    styles = {i['name'][6:] for i in catalog if i['name'].startswith('style-')}
    for entry in select_examples(json.loads(works.read_text()), styles):
        examples.setdefault('style-'+entry['s'], []).append(entry)


def package_examples(directory, name, hashes):
    result = []
    for sample in examples.get(name, []):
        src = (root/'assets'/sample['file']).resolve()
        if not src.is_relative_to(root/'assets') or src.suffix != '.png':
            raise ValueError(src)
        data = src.read_bytes()
        if not data.startswith(b'\x89PNG\r\n\x1a\n') or len(data)>16*1024*1024:
            raise ValueError(src)
        sha = hashlib.sha256(data).hexdigest()
        key = sample['ref']
        # Share byte-identical legacy previews, including their local cache.
        file = next((k for k in ('preview.png','cards.png') if hashes.get(k)==sha),None)
        if not file:
            file = key+'.png'
            (directory/file).write_bytes(data)
        ref = dict(id=key, title=sample['t']+(' · '+sample['variant'] if sample.get('variant') else ''), kind=sample['k'], form=sample['form'],
                   pages=sample['n'], file=file, sha256=sha)
        if sample.get('credit'):
            ref['credit'] = sample['credit']
        result.append(ref)
    return result


for item in catalog:
    name = item['name']
    if not re.fullmatch('[a-z][a-z0-9-]*',name):
        raise ValueError(name)
    directory = remote/name/'references'
    directory.mkdir(parents=True)
    meta = '---\nname: excalidraw-'+name+'\ndescription: '+json.dumps(item['description'],ensure_ascii=False)+'\n---\n'
    (directory.parent/'SKILL.md').write_text(meta+'按 references/layout.md 执行。\n',encoding='utf-8')
    guide = directory/'layout.md'
    members = groups.get(name, [])
    if members:
        lines = ['# '+item['description'], '',
                 '只参考与任务相关的规则。指定主体画法时保留其造型和笔触。各画风均可独立选用，点名时读取对应规范。', '']
        item['aliases'] = []
        for e in members:
            lines.append('- '+e['label']+'（'+e['aliases'][0]+'，'+e['name']+'）。'+e['usage'])
        guide.write_text('\n'.join(lines)+'\n',encoding='utf-8')
    else:
        text = (root/'references'/(name+'.md')).read_text()
        if 'signature' in item:
            covers = [e for e in examples.get(name, []) if e.get('cover')]
            if covers:
                cover, = covers
                if cover['n'] == 1 and item.get('image') != 'assets/'+cover['file']:
                    raise ValueError('Gallery cover and default preview differ for '+name)
                detail = '整组图卡' if cover['n'] > 1 else '同一单图'
                text = (f"画风一览《{cover['t']}》的封面用 DB skills preview {name} 查看。"
                        f"{detail}对应 DB skills preview {name} {cover['ref']}。单图无需重复获取。\n\n" + text)
            text = ('## 画风特征\n\n'+item['signature']+'。\n\n'
                    '辨识检查　'+item['visualCheck']+'\n\n'+text)
        guide.write_text(text,encoding='utf-8')
    if not name.startswith('style-'):
        continue
    item['aliases'] = searchable(item.get('aliases',[]))
    files = item.pop('files',{})
    if 'image' in item:
        files['preview.png'] = item.pop('image')
    params = root/'cloud'/name/'references/style.json'
    if params.exists():
        files['style.json'] = str(params.relative_to(root))
    if ('components.json' in files) != ('source.excalidraw' in files):
        raise ValueError('Incomplete component pair for '+name)
    hashes = {}
    for key,src in files.items():
        if Path(key).name!=key or not (root/src).resolve().is_relative_to(root):
            raise ValueError(src)
        data = (root/src).read_bytes()
        (directory/key).write_bytes(data)
        hashes[key] = hashlib.sha256(data).hexdigest()
    kinds = {'style.json':'parameters','preview.png':'preview','cards.png':'cards',
             'components.png':'components','components.json':'assets'}
    item['resources'] = [kind for key,kind in kinds.items() if key in files]
    refs = package_examples(directory,name,hashes)
    manifest = dict(name=name,schema=1,files=hashes)
    if refs:
        manifest['examples'] = refs
    payload = dict(files=hashes,examples=refs) if refs else hashes
    manifest['revision'] = hashlib.sha256(json.dumps(payload,sort_keys=True).encode()).hexdigest()[:16]
    write_json(directory/'manifest.json',manifest)
notice = root/'THIRD_PARTY_NOTICES.txt'
if notice.exists():
    shutil.copyfile(notice,remote/notice.name)
write_json(remote/'index.json',catalog)
with ZipFile(out/f'drawbuddy-workbuddy-{version}.zip','w',ZIP_DEFLATED) as z:
    for rel in ('SKILL.md','scripts/drawbuddy.mjs'):
        z.write(root/rel,'drawbuddy/'+rel)
    z.write(root/'assets/drawbuddy.png','drawbuddy/_icon.png')
with ZipFile(out/'drawbuddy-resources.zip','w',ZIP_DEFLATED) as z:
    for file in sorted(remote.rglob('*')):
        if file.is_file():
            z.write(file,file.relative_to(out))

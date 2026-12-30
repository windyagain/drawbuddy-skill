import {test} from 'node:test';
import assert from 'node:assert/strict';
import {createServer} from 'node:http';
import {promisify} from 'node:util';
import {execFile} from 'node:child_process';
import {tmpdir} from 'node:os';
import path from 'node:path';
import fs from 'node:fs/promises';
import {fileURLToPath} from 'node:url';

const root=fileURLToPath(new URL('../',import.meta.url));
const cli=process.env.DRAWBUDDY_TEST_CLI||path.resolve(root,'../draw-cli-compat/draw.mjs');
const run=promisify(execFile);
test('gallery and CLI share examples, cache one image at a time and validate replacements',async t=>{
  const dir=await fs.mkdtemp(path.join(tmpdir(),'drawbuddy-examples-'));
  const requests=[];
  const server=createServer(async(req,res)=>{
    requests.push(req.url);
    const file=path.resolve(dir,'.'+req.url);
    if(!file.startsWith(dir+path.sep))return res.writeHead(400).end();
    try{res.end(await fs.readFile(file))}catch{res.writeHead(404).end()}
  });
  t.after(async()=>{server.close();await fs.rm(dir,{recursive:true,force:true})});
  await run('python3',['-B',path.join(root,'tools/package.py'),dir]);
  await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
  const env={...process.env,DRAWBUDDY_CACHE:path.join(dir,'cache'),
    DRAWBUDDY_SKILLS_URL:'http://127.0.0.1:'+server.address().port+'/excalidraw/'};
  const db=async(...args)=>JSON.parse((await run(process.execPath,[cli,'skills',...args],{cwd:dir,env})).stdout);
  const read=async f=>JSON.parse(await fs.readFile(f,'utf8'));
  const gallery=await read(path.join(root,'assets/examples/works.json'));
  const name='style-clean',manifest=path.join(dir,'excalidraw',name,'references','manifest.json');
  const m=await read(manifest);
  const list=await db('examples',name);
  assert.deepEqual(requests,['/excalidraw/style-clean/references/manifest.json']);
  const images=()=>requests.filter(k=>k.endsWith('.png'));
  const ref=list.examples.find(i=>i.id==='ref-tcp');
  const selected=await db('preview',name,ref.id);
  assert.deepEqual(selected.example,ref);
  assert.equal(images().length,1);
  assert.deepEqual(await db('preview',name,ref.id),selected);
  assert.equal(images().length,1);
  await assert.rejects(db('preview',name,'ref-unknown'),/未提供/);
  await assert.rejects(db('preview',name,'ref-..\/foo'));
  await assert.rejects(db('preview',name,'ref-expense','--offline'),/离线/);
  assert.equal(images().length,1);
  const preview=await db('preview',name);
  const cover=m.examples.find(row=>row.file==='preview.png');
  assert.deepEqual((await db('preview',name,cover.id)).files,preview.files);
  assert.equal(images().length,2);
  // Check every work, including all variants of shared topics.
  const expected=gallery.samples;
  for(const topic of ['file-sync','log-alerts']){
    assert.deepEqual(expected.filter(c=>c.topic===topic).map(c=>c.s).sort(),['marker','spot']);
  }
  for(const key of ['spot','marker']){
    const rows=expected.filter(c=>c.s===key);
    assert.equal(rows.length,3);
    assert.equal(rows.find(c=>c.cover).file,'showcase/'+key+'.png');
    for(const row of rows){
      const src=await read(path.join(root,'assets',row.file.replace(/\.png$/,'.excalidraw')));
      const shapes=src.elements.filter(e=>!e.locked&&!e.isDeleted);
      const hatch=shapes.filter(e=>e.fillStyle==='hachure' && e.backgroundColor!=='transparent');
      const washes=shapes.filter(e=>e.type==='freedraw' && e.opacity<100 && e.strokeWidth>=1);
      if(key==='spot'){
        assert.ok(hatch.length && !washes.length,row.file);
        assert.equal(new Set(hatch.map(e=>e.backgroundColor)).size,1);
      }else{
        assert.ok(!hatch.length && washes.length>=2,row.file);
        assert.ok(washes.every(e=>e.groupIds.length && e.points.length>2),row.file);
      }
    }
  }
  for(const slug of ['agent-sidebars','async-sidebars']){
    assert.equal(expected.filter(c=>c.s==='clean' && c.slug===slug && c.variant==='左侧色条' && c.p.includes('竖线')).length,1);
  }
  for(const slug of ['agent-resources','agent-headers','async-boundary','async-columns','agent-boundary','agent-nameplates','async-zones','async-nameplates','agent-annotation','async-annotation']){
    assert.equal(expected.filter(c=>c.slug===slug && c.variant).length,1,slug);
  }
  assert.ok(expected.some(c=>c.s==='clean' && c.file==='examples/sse.png'));
  assert.ok(!expected.some(c=>['presentation','cloud','bytedance','technical','handdrawn','whiteboard','tech-blog','monochrome','infographic'].includes(c.s)));
  assert.ok(expected.some(c=>c.s==='clean' && c.slug==='async-focus'));
  for (const suffix of ['print','numbered']) {
    for (const topic of ['agent','async']) {
      assert.ok(expected.some(c=>c.s==='clean' && c.slug===topic+'-'+suffix));
    }
  }
  for(const key of new Set(expected.map(c=>c.s))){
    const entries=expected.filter(c=>c.s===key);
    const style='style-'+key;
    const {examples}=await db('examples',style);
    const covers=entries.filter(c=>c.cover);
    assert.equal(covers.length,1,style);
    const hero=covers[0];
    const layout=await fs.readFile(path.join(dir,'excalidraw',style,'references/layout.md'),'utf8');
    const heroRef=examples[entries.indexOf(hero)];
    assert.ok(layout.includes('DB skills preview '+style+' '+heroRef.id));
    const defaultPreview=await db('preview',style);
    const first=await fs.readFile(defaultPreview.files['preview.png']);
    const src=await fs.readFile(path.join(root,'assets',hero.file));
    if(hero.n===1){
      assert.deepEqual(first,src);
      assert.deepEqual((await db('preview',style,heroRef.id)).files,defaultPreview.files);
    }else{
      assert.equal(first.readUInt32BE(16),src.readUInt32BE(16));
      assert.equal(first.readUInt32BE(20),src.readUInt32BE(20)-(hero.n-1)*hero.stride-2*(hero.inset||0));
    }
    if(hero.file.startsWith('showcase/')){
      const source=await read(path.join(root,'assets',hero.file.replace(/\.png$/,'.excalidraw')));
      const nodes=new Map(source.elements.map(e=>[e.id,e]));
      assert.equal(nodes.size,source.elements.length);
      assert.ok(nodes.size>0);
      for(const e of nodes.values()){
        assert.notEqual(e.type,'image');
        if(e.type!=='arrow')continue;
        for(const b of [e.startBinding,e.endBinding]){
          assert.ok(nodes.get(b?.elementId)?.boundElements?.some(r=>r.id===e.id),key+' '+e.id);
        }
        for(const label of (e.boundElements||[]).filter(r=>r.type==='text')){
          assert.equal(nodes.get(label.id)?.containerId,e.id);
        }
      }
    }
    assert.equal(examples.length,entries.length);
    assert.ok(examples.length>=1);
    for(const [i,row] of examples.entries()){
      const origin=entries[i];
      assert.deepEqual([row.title,row.kind,row.form,row.pages],[origin.variant?origin.t+' · '+origin.variant:origin.t,origin.k,origin.form,origin.n]);
      const {files,example}=await db('preview',style,row.id);
      assert.deepEqual(example,row);
      assert.equal(Object.keys(files).length,1);
      assert.deepEqual(await fs.readFile(Object.values(files)[0]),await fs.readFile(path.join(root,'assets',origin.file)));
    }
  }
  // This section changes manifests between calls and tests live replacements.
  env.DRAWBUDDY_REFRESH='1';
  const corrupt=structuredClone(m);
  corrupt.examples[0].file='../bad.png';
  await fs.writeFile(manifest,JSON.stringify(corrupt));
  await assert.rejects(db('examples',name),/无效参考图/);
  await assert.rejects(db('preview',name,ref.id),/无效参考图/);
  const newer=structuredClone(m);
  newer.revision='fedcba9876543210';
  newer.examples.find(e=>e.id===ref.id).sha256='a'.repeat(64);
  await fs.writeFile(manifest,JSON.stringify(newer));
  const old=await db('preview',name,ref.id);
  assert.equal(old.fallback,true);assert.deepEqual(old.files,selected.files);
  const legacy={...m};delete legacy.examples;
  await fs.writeFile(manifest,JSON.stringify(legacy));
  assert.deepEqual((await db('examples',name)).examples,[]);
  assert.deepEqual((await db('preview',name)).files,preview.files);
  await fs.writeFile(manifest,JSON.stringify(m));
  assert.deepEqual(await db('examples',name),list);
  const count=requests.length;
  assert.deepEqual(await db('examples',name,'--offline'),list);
  assert.deepEqual(await db('preview',name,ref.id,'--offline'),selected);
  assert.equal(requests.length,count);
});

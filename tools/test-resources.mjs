import {test} from 'node:test';
import assert from 'node:assert/strict';
import {createServer} from 'node:http';
import {promisify} from 'node:util';
import {execFile} from 'node:child_process';
import {tmpdir} from 'node:os';
import path from 'node:path';
import fs from 'node:fs/promises';
import {fileURLToPath,pathToFileURL} from 'node:url';

const root=fileURLToPath(new URL('../',import.meta.url));
const cli=process.env.DRAWBUDDY_TEST_CLI||path.resolve(root,'../draw-cli-compat/draw.mjs');
// Each stroke style belongs to its edge, independently of the visual preset.
function boundScene(){
  const nodes=['left','right'].map((id,i)=>({
    id,type:'rectangle',x:i*360,y:0,width:120,height:120,boundElements:[],
    groupIds:[id+'-icon',id+'-node'],
  }));
  const details=nodes.map(n=>({
    id:n.id+'-dial',type:'ellipse',x:n.x+40,y:40,width:40,height:40,
    groupIds:[...n.groupIds],
  }));
  const names=nodes.map(n=>({
    id:n.id+'-name',type:'text',x:n.x+30,y:130,width:60,height:20,
    text:n.id,originalText:n.id,groupIds:[n.id+'-node'],containerId:null,
  }));
  const arrows=['solid','dashed','dotted'].map((strokeStyle,i)=>{
    const y=(i+1)*30,reverse=i===1,id='edge-'+i;
    const bind=side=>({elementId:nodes[side].id,fixedPoint:[1-side,y/120],mode:'orbit',
      focus:side===0?y/60-1:1-y/60,gap:6});
    for(const node of nodes)node.boundElements.push({id,type:'arrow'});
    return {id,type:'arrow',strokeStyle,startArrowhead:null,endArrowhead:'triangle',
      groupIds:[],boundElements:[{type:'text',id:id+'-label'}],
      x:reverse?354:126,y,points:[[0,0],[reverse?-228:228,0]],
      startBinding:bind(reverse?1:0),endBinding:bind(reverse?0:1)};
  });
  const labels=arrows.map((e,i)=>{
    const text=['请求','返回','事件'][i];
    return {id:e.id+'-label',type:'text',containerId:e.id,groupIds:[],
      text,originalText:text,x:220,y:e.y-10,width:40,height:20};
  });
  return {type:'excalidraw',version:2,appState:{},files:{},
    elements:[...nodes,...details,...names,...arrows,...labels]};
}

function connections(scene){
  const fields=['id','groupIds','containerId','text','originalText','points','strokeStyle',
    'startBinding','endBinding','boundElements'];
  return scene.elements.map(e=>Object.fromEntries(fields.map(k=>[k,e[k]])));
}

test('reject WorkBuddy listing name changes and excess examples before building', async t=>{
  const tmp=await fs.mkdtemp(path.join(tmpdir(),'DB listing '));
  t.after(()=>fs.rm(tmp,{recursive:true,force:true}));
  const run=promisify(execFile);
  await fs.mkdir(path.join(tmp,'tools'));
  await fs.copyFile(path.join(root,'tools/package.py'),path.join(tmp,'tools/package.py'));
  const entry=await fs.readFile(path.join(root,'SKILL.md'),'utf8');
  for(const [key,value] of [
    ['name','another-skill'],
    ['display_name','DrawBuddy · 智能绘图'],
    ['display_name_en','DrawBuddy · Smart Diagrams'],
    ['examples_zh','\n  - a\n  - b\n  - c\n  - d'],
    ['examples_en','\n  - a\n  - b\n  - c\n  - d'],
  ]){
    const bad=entry.replace(new RegExp('^'+key+':.*$', 'm'), key+': '+value);
    assert.notEqual(bad,entry);
    await fs.writeFile(path.join(tmp,'SKILL.md'),bad);
    await assert.rejects(run('python3',['-B',path.join(tmp,'tools/package.py'),path.join(tmp,'dist')]),
      err=>err.stderr.includes('ValueError:') && err.stderr.includes(key));
    await assert.rejects(fs.stat(path.join(tmp,'dist')),{code:'ENOENT'});
  }
});

test('one WorkBuddy entry follows drawing policy updates and keeps the last valid offline copy', async t=>{
  const tmp=await fs.mkdtemp(path.join(tmpdir(),'DB entry '));
  t.after(()=>fs.rm(tmp,{recursive:true,force:true}));
  const run=promisify(execFile);
  await run('python3',['-B',path.join(root,'tools/package.py'),tmp]);
  const entry=await fs.readFile(path.join(root,'SKILL.md'),'utf8');
  const version=entry.match(/^version: (.+)$/m)[1];
  const zip=path.join(tmp,'drawbuddy-workbuddy-'+version+'.zip');
  const packaged=await run('python3',['-c',`import sys,zipfile
with zipfile.ZipFile(sys.argv[1]) as z:
    assert z.namelist()==['drawbuddy/SKILL.md','drawbuddy/scripts/drawbuddy.mjs','drawbuddy/_icon.png']
    assert z.read('drawbuddy/_icon.png') == open(sys.argv[2],'rb').read()
    sys.stdout.buffer.write(z.read('drawbuddy/SKILL.md'))`,zip,path.join(root,'assets/drawbuddy.png')]);
  assert.equal(packaged.stdout,entry);
  const args=entry.match(/scripts\/drawbuddy\.mjs" (skills show drawing)`/)[1].split(' ');
  const file=path.join(tmp,'excalidraw/drawing/references/layout.md');
  const env={...process.env,DRAWBUDDY_SKILLS_URL:pathToFileURL(path.join(tmp,'excalidraw')+'/').href,
    DRAWBUDDY_CACHE:path.join(tmp,'cache')};
  const show=async(...flags)=>(await run(process.execPath,[cli,...args,...flags],{env,cwd:tmp})).stdout;
  await assert.rejects(show('--offline'),/离线缓存缺失/);
  const first=await show();
  assert.ok(first.includes(await fs.readFile(path.join(root,'references/drawing.md'),'utf8')));
  await fs.appendFile(file,'\n变更仅在服务端。\n');
  const next=await show();
  assert.notEqual(first.split('\n')[0],next.split('\n')[0]);
  assert.ok(next.includes('变更仅在服务端'));
  await fs.writeFile(file,'<html>gateway error</html>');
  await assert.rejects(show(),/无效规范/);
  await fs.rm(path.join(tmp,'excalidraw'),{recursive:true});
  assert.equal(await show('--offline'),next);
  assert.equal(await show(),next);
});

test('packaged CLI reads deployed tree and runs from a disconnected cache',async t=>{
  const tmp=await fs.mkdtemp(path.join(tmpdir(),'DB resources '));
  const execute=promisify(execFile);
  await execute('python3',[path.join(root,'tools/package.py'),tmp]);
  const server=createServer(async(req,res)=>{
    const file=path.resolve(tmp,'.'+req.url);
    if(!file.startsWith(tmp+path.sep))return res.writeHead(400).end();
    try{res.end(await fs.readFile(file))}catch{res.writeHead(404).end()}
  });
  await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
  t.after(async()=>{server.close();await fs.rm(tmp,{recursive:true,force:true})});
  const env={...process.env,DRAWBUDDY_SKILLS_URL:'http://127.0.0.1:'+server.address().port+'/excalidraw/',DRAWBUDDY_CACHE:path.join(tmp,'cache')};
  const db=async(...args)=>(await execute(process.execPath,[cli,...args],{env,cwd:tmp})).stdout;
  const json=async(...args)=>JSON.parse(await db(...args));
  const scene=async file=>JSON.parse(await fs.readFile(path.resolve(tmp,file),'utf8'));
  const catalog=await scene('excalidraw/index.json');
  const styles=catalog.filter(i=>i.name.startsWith('style-'));
  assert.equal(styles.length,13);
  assert.ok(!catalog.some(i=>['style-presentation','style-bytedance','style-cloud','style-technical','style-handdrawn','style-whiteboard','style-tech-blog','style-monochrome','style-infographic'].includes(i.name)));
  assert.ok(catalog.some(i=>i.name==='presentation' && !i.resources));
  const listing=await db('skills','list');
  assert.equal(listing.split('\n').filter(line=>line.startsWith('style-')).length,styles.length);
  assert.equal(new Set(styles.map(s=>s.signature)).size,styles.length);
  for(const style of styles){
    assert.ok(style.signature && style.visualCheck && style.description.includes(style.signature));
    assert.ok((await db('skills','search',style.aliases[0])).includes(style.name));
  }
  for(const [alias,id] of [['单色点睛','spot'],['淡彩马克笔','marker'],['苹果发布会','apple'],['手帐涂鸦','doodle'],['工程蓝图','blueprint'],['暗黑科技','dark'],['马卡龙','pastel'],['极简黑白','clean']]){
    assert.ok((await db('skills','search',alias)).includes('style-'+id),alias);
  }
  const raw=JSON.parse(await fs.readFile(path.join(root,'references/catalog.json'),'utf8'));
  for(const style of styles){
    const aliases=raw.find(v=>v.name===style.name).aliases;
    assert.ok(aliases.every(a=>!a.includes('图卡')));
    assert.ok(style.aliases.some(a=>a.endsWith('图卡')),style.name);
    assert.ok(!style.aliases.some(a=>a.includes('左文右图')));
    const guide=await fs.readFile(path.join(root,'references',style.name+'.md'),'utf8');
    assert.doesNotMatch(guide,/layout-split|skills show presentation/);
  }
  const reference=boundScene();
  await fs.writeFile(path.join(tmp,'bound.excalidraw'),JSON.stringify(reference));
  const checks=new Set();
  const matches=await db('skills','search','图卡');
  const kits=[];
  const fingerprints=new Set();
  for(const {name,resources} of styles){
    assert.deepEqual(resources.filter(r=>r!=='cards'),['parameters','preview','components','assets'],name);
    assert.ok(matches.split('\n').some(line=>line.includes(name)),name);
    const [sample,components,assets,preview]=await Promise.all([
      json('skills','preview',name,resources.includes('cards')?'cards':'preview'),
      json('skills','preview',name,'components'),
      json('skills','assets',name),
      json('skills','preview',name),
    ]);
    assert.equal(sample.revision,assets.revision);
    assert.equal(preview.revision,assets.revision);
    assert.equal(components.revision,assets.revision);
    for(const file of [Object.values(sample.files)[0],components.files['components.png']]){
      const bytes=await fs.readFile(file);
      assert.ok(bytes.readUInt32BE(16)>=480&&bytes.readUInt32BE(20)>=320,name);
    }
    const source=assets.files['source.excalidraw'];
    const index=await scene(assets.files['components.json']);
    const groups=Object.values(index);
    assert.equal(groups.length,new Set(groups).size,name);
    assert.ok(groups.length>=6,name);
    const shapes=(await scene(source)).elements.filter(e=>!e.isDeleted);
    assert.ok(!shapes.some(e=>e.type==='image'),name);
    for(const id of groups)assert.ok(shapes.some(e=>e.groupIds.includes(id)),name);
    const plan=[...groups,groups[0]].map((group,i)=>({group,x:100+i*190,y:100,size:128}));
    await fs.writeFile(path.join(tmp,name+'.plan'),JSON.stringify(plan));
    await db('parts','place',source,name+'.plan',name+'.excalidraw');
    const {elements}=await scene(name+'.excalidraw');
    assert.equal(new Set(elements.map(e=>e.id)).size,elements.length,name);
    assert.equal(new Set(elements.map(e=>e.groupIds.at(-1))).size,plan.length,name);
    assert.ok(elements.every(e=>e.customData?.drawbuddyPart&&!['image','arrow','text','frame'].includes(e.type)),name);
    fingerprints.add(assets.revision);
    kits.push({name,sample,components,assets});
  }
  assert.equal(fingerprints.size,styles.length);
  assert.match(await db('skills','search','彩铅图卡'),/style-pencil/);
  assert.match(await db('skills','search','极简手绘图卡'),/style-minimal-sketch/);
  for(const [alias,key] of [['教学手绘图卡','clean'],['技术评审风','clean'],['白板教学风','outline'],['色条框图风','clean'],['黑白打印','clean'],['技术博客风','clean']]){
    assert.ok((await db('skills','search',alias)).includes('style-'+key),alias);
  }
  assert.doesNotMatch(await db('skills','search','左文右图'),/style-pencil/);
  for(const item of catalog){
    const guide=await db('skills','show',item.name);
    assert.ok(guide.includes('excalidraw/'+item.name+' @ '));
    if(item.resources?.includes('parameters')){
      const expected=await fs.readFile(path.join(root,'references',item.name+'.md'),'utf8');
      assert.ok(guide.includes(expected.trim()) && guide.includes(item.signature) && guide.includes(item.visualCheck),item.name);
      const [shape,review]=expected.split('## 造型指导')[1]?.split('## 视觉验收')??[];
      assert.ok(shape?.trim()&&review?.trim(),item.name);
      checks.add(review.trim());
      const spec=await json('style','show',item.name);
      assert.deepEqual(spec.parameters,await scene('excalidraw/'+item.name+'/references/style.json'));
      const out=item.name+'-bound.excalidraw';
      await db('style','apply',item.name,'bound.excalidraw','--out',out,'--offline');
      assert.deepEqual(connections(await scene(out)),connections(reference),item.name);
    }
  }
  assert.equal(checks.size,styles.length,'each style needs its own visual checks');
  const count=(await json('skills','gallery','all.html')).count;
  assert.equal(count,styles.length);
  const rendered=await fs.readFile(path.join(tmp,'all.html'),'utf8');
  for(const {name} of styles)assert.ok(rendered.includes('alt="'+name+'"'));
  const {files}=kits.find(k=>k.name==='style-pencil').assets;
  await new Promise(resolve=>server.close(resolve));
  for(const {name,sample,components,assets} of kits){
    assert.ok((await db('skills','show',name,'--offline')).includes('excalidraw/'+name));
    assert.equal((await json('skills','preview',name,'--offline')).revision,assets.revision);
    const offline=await Promise.all([
      json('skills','preview',name,sample.files['cards.png']?'cards':'preview','--offline'),
      json('skills','preview',name,'components','--offline'),
      json('skills','assets',name,'--offline'),
    ]);
    assert.deepEqual(offline.map(r=>r.files),[sample.files,components.files,assets.files]);
  }
  assert.match(await db('skills','show','presentation','--offline'),/分页/);
  assert.equal((await json('skills','gallery','offline.html','--offline')).count,count);
  const groups=await scene(files['components.json']);
  const source=files['source.excalidraw'];
  const list=await db('parts','list',source);
  for(const id of Object.values(groups))assert.ok(list.includes(id));
  const base={type:'excalidraw',version:2,files:{},appState:{},elements:[{id:'one',type:'rectangle',backgroundColor:'#ffeecc',roughness:3}]};
  await fs.writeFile(path.join(tmp,'base.json'),JSON.stringify(base));
  await fs.writeFile(path.join(tmp,'plan.json'),JSON.stringify([{group:groups['手机'],x:200,y:100,size:100}]));
  await db('parts','place',source,'plan.json','new.excalidraw','base.json');
  await db('style','apply','style-pencil','new.excalidraw','--out','result.excalidraw','--offline');
  const result=await scene('result.excalidraw');
  assert.equal(result.elements[0].fillStyle,'hachure');
  assert.equal(result.elements[0].backgroundColor,'#ffeecc');
  assert.ok(result.elements.length>1);
  assert.deepEqual(result.elements.slice(1),(await scene('new.excalidraw')).elements.slice(1));
  await assert.rejects(db('style','apply','style-pencil','new.excalidraw','--out','result.excalidraw','--offline'),/EEXIST/);
});

test('card names work for a style with no dedicated card example', async t=>{
  const tmp=await fs.mkdtemp(path.join(tmpdir(),'DB optional '));
  t.after(()=>fs.rm(tmp,{recursive:true,force:true}));
  const run=promisify(execFile);
  await fs.mkdir(path.join(tmp,'tools'));
  await fs.mkdir(path.join(tmp,'assets'),{recursive:true});
  await fs.copyFile(path.join(root,'assets/drawbuddy.png'),path.join(tmp,'assets/drawbuddy.png'));
  await fs.mkdir(path.join(tmp,'references'));
  await fs.copyFile(path.join(root,'tools/package.py'),path.join(tmp,'tools/package.py'));
  await fs.copyFile(path.join(root,'SKILL.md'),path.join(tmp,'SKILL.md'));
  await fs.mkdir(path.join(tmp,'scripts'));
  await fs.copyFile(path.join(root,'scripts/drawbuddy.mjs'),path.join(tmp,'scripts/drawbuddy.mjs'));
  const specs=[{name:'presentation',description:'分页'},
    {name:'style-sample',aliases:['示例风'],description:'示例风',image:'sample.png'}];
  await fs.writeFile(path.join(tmp,'references/catalog.json'),JSON.stringify(specs));
  for(const {name} of specs)await fs.writeFile(path.join(tmp,'references',name+'.md'),name);
  await fs.copyFile(path.join(root,'assets/styles/minimal-sketch.png'),path.join(tmp,'sample.png'));
  await run('python3',[path.join(tmp,'tools/package.py'),path.join(tmp,'dist')]);
  const dir=path.join(tmp,'dist/excalidraw');
  const [pages,sample]=JSON.parse(await fs.readFile(path.join(dir,'index.json'),'utf8'));
  assert.equal(pages.name,'presentation');
  assert.deepEqual(sample.resources,['preview']);
  assert.ok(sample.aliases.includes('示例图卡'));
  const options={cwd:tmp,env:{...process.env,DRAWBUDDY_SKILLS_URL:pathToFileURL(dir+'/').href,DRAWBUDDY_CACHE:path.join(tmp,'cache')}};
  const db=async(...args)=>(await run(process.execPath,[cli,'skills',...args],options)).stdout;
  assert.match(await db('search','示例图卡'),/style-sample/);
  assert.match(await db('show','presentation'),/presentation/);
  assert.match(await db('preview','style-sample'),/preview.png/);
});

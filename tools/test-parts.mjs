import {test} from 'node:test';
import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
import {readFileSync,writeFileSync,mkdtempSync,rmSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {fileURLToPath} from 'node:url';
const root=fileURLToPath(new URL('../',import.meta.url));
const read=p=>JSON.parse(readFileSync(p,'utf8'));
const call=(...args)=>execFileSync(process.execPath,[process.env.DRAWBUDDY_TEST_CLI||join(root,'../draw-cli-compat/draw.mjs'),'parts',...args],{encoding:'utf8',stdio:'pipe'});
function workspace(t){
  const dir=mkdtempSync(join(tmpdir(),'db-parts-'));
  t.after(()=>rmSync(dir,{recursive:true,force:true}));
  return (name,obj)=>{const path=join(dir,name);if(obj)writeFileSync(path,JSON.stringify(obj));return path};
}
test('sample groups are editable, isolated from parent arrows, and independently reusable',t=>{
  const file=workspace(t);
  const source=join(root,'assets/pencil/source.excalidraw');
  const groups=Object.values(read(join(root,'assets/pencil/components.json')));
  const list=call('list',source).trim().split('\n').map(s=>JSON.parse(s));
  assert.ok(groups.every(g=>list.some(row=>row.group===g)));
  const plan=[...groups,groups[0]].map((group,i)=>({group,x:i*200,y:100,size:120,frameId:'page'}));
  const base={type:'excalidraw',version:2,elements:[{type:'frame',id:'page'}]};
  const args=['place',source,file('plan',plan),file('new'),file('base',base)];
  call(...args);
  const [frame,...parts]=read(file('new')).elements;
  assert.deepEqual(frame,base.elements[0]);
  assert.equal(new Set(parts.map(e=>e.id)).size,parts.length);
  assert.equal(new Set(parts.map(e=>e.groupIds.at(-1))).size,plan.length);
  assert.ok(parts.every(e=>e.frameId==='page'&&e.customData?.library&&!['arrow','text'].includes(e.type)));
  assert.throws(()=>call(...args),/EEXIST/);
  assert.throws(()=>call('place',source,file('bad',[{...plan[0],group:'missing'}]),file('bad-out')),/Invalid group/);
});
test('foreign groups remap internal links and drop external IDs',t=>{
  const file=workspace(t);
  const source=file('source',{elements:[
    {id:'a',type:'rectangle',groupIds:['piece','scene'],x:0,y:0,width:30,height:20,boundElements:[{id:'b',type:'text'},{id:'c',type:'arrow'}]},
    {id:'b',type:'text',text:'ok',fontSize:10,groupIds:['piece','scene'],x:5,y:5,width:20,height:10,containerId:'a'},
    {id:'c',type:'arrow',groupIds:['scene'],x:30,y:10,width:70,height:1}
  ]});
  call('place',source,file('plan',[{group:'piece',size:60,x:100,y:100}]),file('out'));
  const {elements}=read(file('out'));
  assert.equal(elements.length,2);
  const [a,b]=elements;
  assert.equal(a.width,60);assert.equal(b.fontSize,20);
  assert.equal(a.x,70);assert.equal(b.containerId,a.id);
  assert.deepEqual(a.boundElements,[{id:b.id,type:'text'}]);
  assert.equal(a.groupIds.length,1);assert.notEqual(a.groupIds[0],'piece');
});

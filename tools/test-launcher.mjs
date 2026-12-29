import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import path from 'node:path';
import os from 'node:os';
import {execFile} from 'node:child_process';
import {promisify} from 'node:util';
import {fileURLToPath} from 'node:url';
import {createHash} from 'node:crypto';
import {createServer} from 'node:http';
import {once} from 'node:events';

const exec = promisify(execFile);
const launcher = fileURLToPath(new URL('../scripts/drawbuddy.mjs', import.meta.url));

test('CLI cache, daily latest check, concurrency and rollback', async t => {
  const cwd = await fs.mkdtemp(path.join(os.tmpdir(), 'DrawBuddy test '));
  t.after(() => fs.rm(cwd, {recursive:true, force:true}));
  const versions = {}, tarballs = new Map(), requests = [];
  let latest = '1.0.0';
  const server = createServer((req, res) => {
    requests.push(req.url);
    if (!latest) return res.writeHead(503).end();
    if (req.url === '/drawbuddy') {
      res.writeHead(200, {'content-type':'application/json', 'cache-control':'no-cache'});
      return res.end(JSON.stringify({name:'drawbuddy', 'dist-tags':{latest}, versions}));
    }
    if (tarballs.has(req.url)) return res.end(tarballs.get(req.url));
    res.writeHead(404).end();
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  t.after(() => server.close());
  const registry = 'http://127.0.0.1:' + server.address().port + '/';
  const env = {...process.env, DRAWBUDDY_CACHE:path.join(cwd,'cache'), DRAWBUDDY_OFFLINE:'0',
    npm_config_cache:path.join(cwd,'npm'), npm_config_registry:registry,
    npm_config_userconfig:path.join(cwd,'empty.npmrc'), npm_config_update_notifier:'false'};
  const fixture = path.join(cwd, 'fixture');
  await fs.mkdir(fixture);
  for (const version of ['1.0.0','1.0.1','1.0.2']) {
    const pkg = {name:'drawbuddy', version, bin:{drawbuddy:'draw.mjs'}};
    await fs.writeFile(path.join(fixture,'package.json'), JSON.stringify(pkg));
    await fs.writeFile(path.join(fixture,'draw.mjs'), version === '1.0.2' ? 'process.exit(1)' :
      'console.log(JSON.stringify({version:"'+version+'",offline:process.env.DRAWBUDDY_OFFLINE,args:process.argv.slice(2)}))');
    const {stdout} = await exec('npm',['pack','--offline','--ignore-scripts','--silent'],
      {env,cwd:fixture,shell:process.platform==='win32'});
    const file = path.join(fixture,stdout.trim());
    const data = await fs.readFile(file);
    await fs.unlink(file);
    tarballs.set('/'+version+'.tgz',data);
    versions[version] = {...pkg,dist:{tarball:registry+version+'.tgz',shasum:createHash('sha1').update(data).digest('hex')}};
  }
  const run = async (args = [], extra = {}) => {
    const {stdout} = await exec(process.execPath,[launcher,...args],{cwd,env:{...env,...extra}});
    return JSON.parse(stdout);
  };
  const state = path.join(env.DRAWBUDDY_CACHE,'cli','current.json');
  const read = async () => JSON.parse(await fs.readFile(state,'utf8'));
  async function expire() {
    const s = {...await read(), checkedAt:Date.now() - 86400001};
    await fs.writeFile(state,JSON.stringify(s));
    requests.length = 0;
    return s;
  }

  const first = await Promise.all([run(),run(),run()]);
  assert.deepEqual(first.map(x=>x.version), ['1.0.0','1.0.0','1.0.0']);
  // npm may fetch both abbreviated and full metadata during the first install.
  assert.deepEqual(requests.filter(x=>x.endsWith('.tgz')), ['/1.0.0.tgz']);
  assert.equal((await fs.readdir(path.dirname(state))).filter(x=>x.startsWith('install-')).length,1);
  requests.length = 0;
  const args = ['skills','show','drawing','路径 with spaces'];
  assert.deepEqual((await run(args,{PATH:''})).args,args);
  await run();
  assert.deepEqual(requests,[]);

  const old = await expire();
  assert.equal((await run(['--offline','skills','show','drawing'])).offline,'1');
  assert.deepEqual(await read(),old);
  assert.deepEqual(requests,[]);
  await Promise.all([run(),run(),run()]);
  await run();
  assert.deepEqual(requests,['/drawbuddy']);

  await expire();
  latest = '1.0.1';
  assert.equal((await run()).version,latest);
  assert.equal(requests.filter(x=>x.endsWith('.tgz')).length,1);
  assert.equal((await read()).version,latest);
  assert.equal((await read()).previous,old.dir);

  const good = await expire();
  latest = '1.0.2'; // Broken CLI fails its startup probe.
  assert.equal((await run()).version,'1.0.1');
  assert.ok(requests.includes('/1.0.2.tgz'));
  assert.equal((await read()).dir,good.dir);
  assert.deepEqual((await fs.readdir(path.dirname(state))).filter(x=>x.startsWith('install-')),[good.dir]);
  requests.length = 0;
  await run();
  assert.deepEqual(requests,[]);

  await expire();
  latest = null;
  assert.equal((await run()).version,'1.0.1');
  await run();
  assert.deepEqual(requests,['/drawbuddy']);
});

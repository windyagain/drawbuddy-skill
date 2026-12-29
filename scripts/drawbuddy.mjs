// One private CLI cache per user, independent of the working directory and drawing guides.
import fs from 'node:fs';
import path from 'node:path';
import {homedir} from 'node:os';
import {spawnSync} from 'node:child_process';
import {setTimeout as sleep} from 'node:timers/promises';

const day = 24 * 60 * 60 * 1000;
const root = path.resolve(process.env.DRAWBUDDY_CACHE || path.join(homedir(), '.cache', 'drawbuddy'), 'cli');
const stateFile = path.join(root, 'current.json');
const lock = path.join(root, 'updating');
const args = process.argv.slice(2);
const explicit = args[0] === '--offline';
if (explicit) args.shift();
const offline = explicit || process.env.DRAWBUDDY_OFFLINE === '1' ||
  (['skills','style'].includes(args[0]) && args.includes('--offline'));
const isInstall = dir => typeof dir === 'string' && /^install-[A-Za-z0-9]{6}$/.test(dir);
const entry = dir => path.join(root, dir, 'node_modules', 'drawbuddy', 'draw.mjs');
const validVersion = v => typeof v === 'string' && /^\d+\.\d+\.\d+(?:-[\w.-]+)?$/.test(v);

function current() {
  try {
    const s = JSON.parse(fs.readFileSync(stateFile, 'utf8'));
    if (isInstall(s.dir) && validVersion(s.version) &&
        fs.statSync(entry(s.dir)).isFile()) return s;
  } catch { /* First use or an incomplete cache. */ }
}

function fresh(s) {
  const age = Date.now() - s?.checkedAt;
  return s && (offline || (s.checkedAt > 0 && age >= 0 && age < day));
}

function npm(cwd, command, localOnly) {
  const checking = command[0] === 'view';
  // No user input or working-directory paths enter the Windows command line.
  const result = spawnSync('npm', [...command, '--ignore-scripts', '--no-audit', '--no-fund',
    '--no-update-notifier', checking ? '--fetch-retries=0' : '--fetch-retries=2',
    '--fetch-retry-mintimeout=800', '--fetch-retry-maxtimeout=2000', '--fetch-timeout=20000',
    localOnly ? '--offline' : checking ? '--prefer-online' : '--prefer-offline'], {
    cwd, encoding:'utf8', timeout:checking ? 10000 : 120000,
    shell:process.platform === 'win32', windowsHide:true
  });
  if (result.error) throw result.error;
  if (result.status !== 0) {
    const code = result.stderr?.match(/npm (?:error|ERR!) code ([A-Z0-9_]+)/)?.[1];
    throw Error('npm ' + command[0] + ' failed (' + (code || result.status) + ')');
  }
  return result.stdout.trim();
}

function install(version, localOnly) {
  const stage = fs.mkdtempSync(path.join(root, 'install-'));
  try {
    fs.writeFileSync(path.join(stage, 'package.json'), '{"private":true}');
    npm(stage, ['install', '--no-save', '--package-lock=false', 'drawbuddy@' + version], localOnly);
    const dir = path.basename(stage);
    const file = entry(dir);
    const pkg = JSON.parse(fs.readFileSync(path.join(path.dirname(file), 'package.json'), 'utf8'));
    if (pkg.name !== 'drawbuddy' || !validVersion(pkg.version) ||
        (version !== 'latest' && pkg.version !== version)) throw Error('CLI 版本校验失败');
    const probe = spawnSync(process.execPath, [file, '--help'], {cwd:stage, timeout:10000});
    if (probe.status !== 0) throw Error('CLI 启动检查失败');
    return {dir, version:pkg.version};
  } catch (e) {
    fs.rmSync(stage, {recursive:true, force:true});
    throw e;
  }
}

function refresh(old) {
  if (!offline) {
    try {
      // Refresh the latest tag only. Reuse npm's cached dependencies even on first launch.
      const version = JSON.parse(npm(root, ['view', 'drawbuddy@latest', 'version', '--json'], false));
      if (!validVersion(version)) throw Error('latest 版本无效');
      if (old?.version === version) return old;
      return install(version, false);
    } catch (e) {
      console.error('DrawBuddy 更新检查或安装失败，使用本地缓存。', e.message);
      if (old) return old;
    }
  }
  // First offline run can reuse tarballs left by an earlier npx installation.
  try { return install('latest', true); }
  catch { throw Error('本地没有完整的 DrawBuddy CLI 缓存，请联网后重试。'); }
}

async function resolveCLI() {
  let old = current();
  if (fresh(old)) return old;
  fs.mkdirSync(root, {recursive:true, mode:0o700});
  const start = Date.now();
  while (true) {
    try { fs.mkdirSync(lock); break; }
    catch (err) {
      if (err.code !== 'EEXIST') throw err;
      // Recover a lock left behind by a killed installer. Normal operations are time-bounded.
      const stamp = fs.statSync(lock, {throwIfNoEntry:false})?.mtimeMs;
      if (!stamp) continue;
      if (Date.now() - stamp > 300000) {
        const abandoned = lock + '.stale-' + process.pid;
        try { fs.renameSync(lock, abandoned); }
        catch (e) { if (e.code === 'ENOENT') continue; throw e; }
        fs.rmSync(abandoned, {recursive:true, force:true});
        continue;
      }
      old = current();
      if (old) return old; // A concurrent update never blocks a usable installation.
      if (Date.now() - start > 150000) throw Error('DrawBuddy 首次安装超时');
      await sleep(150);
    }
  }
  try {
    old = current();
    if (fresh(old)) return old;
    const next = refresh(old);
    // Record failed daily checks too. Explicit offline runs never consume the next check.
    const state = {dir:next.dir, version:next.version, checkedAt:offline ? 0 : Date.now()};
    // Keep the outgoing installation for concurrent CLI calls until the next daily check.
    if (old && old.dir !== next.dir) state.previous = old.dir;
    const tmp = path.join(lock, 'current.json');
    fs.writeFileSync(tmp, JSON.stringify(state));
    fs.renameSync(tmp, stateFile);
    if (isInstall(old?.previous) && old.previous !== old.dir && old.previous !== next.dir) {
      try { fs.rmSync(path.join(root, old.previous), {recursive:true, force:true}); }
      catch { /* A previous process may still have a file open. */ }
    }
    return state;
  } finally {
    fs.rmSync(lock, {recursive:true, force:true});
  }
}

try {
  if (offline) {
    process.env.DRAWBUDDY_OFFLINE = '1';
    if (args[0] === '--cloud' || args[0] === 'library') throw Error('离线模式不访问云端画布或公共素材库');
  }
  const cli = await resolveCLI();
  const result = spawnSync(process.execPath, [entry(cli.dir), ...args], {stdio:'inherit'});
  if (result.error) throw result.error;
  process.exitCode = result.status ?? 1;
} catch (err) {
  console.error(err.message);
  process.exitCode = 1;
}

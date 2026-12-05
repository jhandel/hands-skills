// Set up a reel working folder on any OS: copies the scripts, creates package.json, installs Playwright.
//   node <skill>/scripts/new-reel.mjs <folder>
// Then fill in the WALKTHROUGH section of <folder>/record.mjs (or add chapters/<name>.mjs files).
import {cpSync, existsSync, mkdirSync, readdirSync, statSync, writeFileSync} from 'node:fs';
import {dirname, join, resolve} from 'node:path';
import {fileURLToPath} from 'node:url';
import {execSync} from 'node:child_process';

const dir = resolve(process.argv[2] || '.');
const here = dirname(fileURLToPath(import.meta.url));
mkdirSync(dir, {recursive: true});
for (const f of readdirSync(here)) {
  if (f === 'new-reel.mjs' || !statSync(join(here, f)).isFile()) continue;
  const to = join(dir, f === 'record-template.mjs' ? 'record.mjs' : f);
  if (existsSync(to)) { console.log('kept existing', to); continue; }
  cpSync(join(here, f), to);
}
if (!existsSync(join(dir, 'package.json')))
  writeFileSync(join(dir, 'package.json'), JSON.stringify({name: 'reel', private: true, type: 'module'}, null, 2) + '\n');
// Keep big binaries out of git if the folder is inside a repository.
if (!existsSync(join(dir, '.gitignore')))
  writeFileSync(join(dir, '.gitignore'), '*\n');
console.log('Installing Playwright (uses your installed Chrome/Edge; no browser download)…');
execSync('npm install --no-audit --no-fund playwright', {cwd: dir, stdio: 'inherit', shell: true,
  env: {...process.env, PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD: '1'}});
console.log('Ready:', dir);

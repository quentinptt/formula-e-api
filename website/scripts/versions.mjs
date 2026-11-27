#!/usr/bin/env node
// Manage the versions of the documentation.
//
//   npm run versions -- list
//   npm run versions -- release 0.1.0    freeze docs/ as version 0.1.0
//   npm run versions -- archive 0.1.0    take an old version off the website
//   npm run versions -- restore 0.1.0    put an archived version back
import {execFileSync} from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';

const site = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const at = (...parts) => path.join(site, ...parts);

const VERSIONS = at('versions.json');
const docsOf = (v) => at('versioned_docs', `version-${v}`);
const sidebarOf = (v) => at('versioned_sidebars', `version-${v}-sidebars.json`);
const archiveOf = (v) => at('archive', `version-${v}`);

class UserError extends Error {}

const released = () =>
  fs.existsSync(VERSIONS) ? JSON.parse(fs.readFileSync(VERSIONS, 'utf8')) : [];

const save = (versions) =>
  fs.writeFileSync(VERSIONS, `${JSON.stringify(versions, null, 2)}\n`);

const archived = () =>
  fs.existsSync(at('archive'))
    ? fs.readdirSync(at('archive'))
        .filter((name) => name.startsWith('version-'))
        .map((name) => name.slice('version-'.length))
        .sort(newestFirst)
    : [];

// 0.10.0 comes before 0.9.0, and 1.0.0 before 1.0.0-beta.
function newestFirst(a, b) {
  const [mainA, preA] = a.split(/-(.*)/);
  const [mainB, preB] = b.split(/-(.*)/);
  const order = mainB.localeCompare(mainA, undefined, {numeric: true});
  if (order !== 0) return order;
  if (!preA || !preB) return preA ? 1 : preB ? -1 : 0;
  return preB.localeCompare(preA, undefined, {numeric: true});
}

function release(version) {
  if (released().includes(version)) throw new UserError(`${version} is already released.`);
  if (archived().includes(version)) {
    throw new UserError(`${version} is archived. Use "restore" to bring it back.`);
  }
  execFileSync('npx', ['docusaurus', 'docs:version', version], {
    cwd: site, stdio: 'inherit', shell: process.platform === 'win32',
  });
  console.log(`\n${version} is now the default version. Keep writing in docs/ for the next one.`);
}

function archive(version) {
  const versions = released();
  if (!versions.includes(version)) throw new UserError(`${version} is not a released version.`);
  if (versions[0] === version) {
    throw new UserError(`${version} is the latest version. Release a newer one first.`);
  }
  if (fs.existsSync(archiveOf(version))) throw new UserError(`${archiveOf(version)} already exists.`);
  for (const needed of [docsOf(version), sidebarOf(version)]) {
    if (!fs.existsSync(needed)) throw new UserError(`Missing: ${needed}`);
  }
  fs.mkdirSync(archiveOf(version), {recursive: true});
  fs.renameSync(docsOf(version), path.join(archiveOf(version), 'docs'));
  fs.renameSync(sidebarOf(version), path.join(archiveOf(version), 'sidebars.json'));
  save(versions.filter((v) => v !== version));
  console.log(`Archived ${version} in archive/version-${version}/. It is no longer on the website.`);
}

function restore(version) {
  const docs = path.join(archiveOf(version), 'docs');
  const sidebar = path.join(archiveOf(version), 'sidebars.json');
  if (!fs.existsSync(docs) || !fs.existsSync(sidebar)) {
    throw new UserError(`No archive of ${version}.`);
  }
  for (const target of [docsOf(version), sidebarOf(version)]) {
    if (fs.existsSync(target)) throw new UserError(`Already exists: ${target}`);
  }
  fs.mkdirSync(at('versioned_docs'), {recursive: true});
  fs.mkdirSync(at('versioned_sidebars'), {recursive: true});
  fs.renameSync(docs, docsOf(version));
  fs.renameSync(sidebar, sidebarOf(version));
  fs.rmdirSync(archiveOf(version));
  save([...new Set([...released(), version])].sort(newestFirst));
  console.log(`Restored ${version}.`);
}

function list() {
  const [latest, ...older] = released();
  console.log(`In progress: docs/`);
  console.log(`Latest:      ${latest ?? 'none released yet'}`);
  console.log(`Older:       ${older.join(', ') || 'none'}`);
  console.log(`Archived:    ${archived().join(', ') || 'none'}`);
}

const [command = 'list', version] = process.argv.slice(2);
const commands = {release, archive, restore};
try {
  if (command === 'list') {
    list();
  } else if (!commands[command]) {
    throw new UserError(`Unknown command "${command}". Use list, release, archive or restore.`);
  } else if (!/^\d+\.\d+(\.\d+)?(-[0-9A-Za-z.]+)?$/.test(version ?? '')) {
    throw new UserError(`Give a version such as 0.1.0 or 1.0.0-beta.`);
  } else {
    commands[command](version);
  }
} catch (error) {
  if (!(error instanceof UserError)) throw error;
  console.error(`Error: ${error.message}`);
  process.exit(1);
}

// Builds the two copies of the app from app/Gammonwise.html:
//   www/index.html  -> bundled inside the iPhone app. Fonts are copied into the app, so it works offline
//                      and never contacts Google Fonts (which keeps the App Store privacy label simple).
//   site/           -> the public website on GitHub Pages: the app itself, privacy.html and support.html.
// The app links to privacy.html and support.html on the website, so that address is filled in here.
//
// Settings (environment variables; the GitHub workflows fill in the first two):
//   GITHUB_REPOSITORY  owner/repo, used to work out the website address
//   SUPPORT_EMAIL      overrides the support email set in the app (const SUPPORT_EMAIL)
//   SITE_URL           overrides the website address
//   REQUIRE_FONTS      set to 1 to stop the build if the fonts cannot be bundled (the iPhone workflow does)
import { readFileSync, writeFileSync, mkdirSync, copyFileSync, readdirSync, rmSync } from 'node:fs';

const DEFAULT_SITE = 'https://jakecanon32-netizen.github.io/gammonwise/';
const FONT_CSS = 'https://fonts.googleapis.com/css2?family=Figtree:wght@400;500;600;700;800&family=Gloock&family=IBM+Plex+Mono:wght@400;600;700&display=swap';

let site = process.env.SITE_URL || '';
let repoUrl = '';
if (process.env.GITHUB_REPOSITORY) {
  const [owner, repo] = process.env.GITHUB_REPOSITORY.split('/');
  if (!site) site = `https://${owner.toLowerCase()}.github.io/${repo}/`;
  repoUrl = `https://github.com/${owner}/${repo}`;
}
if (site && !site.endsWith('/')) site += '/';
let html = readFileSync('app/Gammonwise.html', 'utf8');
// the support email lives in the app (const SUPPORT_EMAIL); an environment variable can override it
const email = (process.env.SUPPORT_EMAIL || (html.match(/const SUPPORT_EMAIL = '([^']*)'/) || [])[1] || '').trim();

if (site) {
  if (!html.includes(DEFAULT_SITE)) console.warn('Default website address not found in the app; privacy and support links unchanged.');
  html = html.split(DEFAULT_SITE).join(site);
}

// ---- website ----
rmSync('site', { recursive: true, force: true });
mkdirSync('site', { recursive: true });
writeFileSync('site/index.html', html);
const fill = t => t
  .replaceAll('%%SITE_URL%%', site || './')
  .replaceAll('%%REPO_URL%%', repoUrl)
  .replace(/<!--EMAIL-->([\s\S]*?)<!--\/EMAIL-->/g, (_, inner) => email ? inner.replaceAll('%%SUPPORT_EMAIL%%', email) : '')
  .replace(/<!--REPO-->([\s\S]*?)<!--\/REPO-->/g, (_, inner) => repoUrl ? inner : '');
for (const f of readdirSync('pages')) {
  if (f.endsWith('.html')) writeFileSync('site/' + f, fill(readFileSync('pages/' + f, 'utf8')));
  else copyFileSync('pages/' + f, 'site/' + f);
}
copyFileSync('assets/icon-only.png', 'site/icon.png');

// ---- iPhone app ----
rmSync('www', { recursive: true, force: true });
mkdirSync('www', { recursive: true });
let app = html;
try {
  app = await bundleFonts(app);
  console.log('Fonts bundled into the app.');
} catch (e) {
  if (process.env.REQUIRE_FONTS) throw new Error('Could not bundle the fonts: ' + e.message);
  // Without the network the app falls back to system fonts. It still works and still contacts no server.
  console.warn('Fonts not bundled (' + e.message + '); the app will use system fonts.');
  app = app.replace(/<link rel="preconnect"[^>]*>\s*/g, '').replace(/<link rel="stylesheet" href="https:\/\/fonts\.googleapis\.com[^>]*>\s*/, '');
}
writeFileSync('www/index.html', app);
console.log('Built www/ and site/' + (site ? ' for ' + site : ''));

async function bundleFonts(page) {
  if (typeof fetch !== 'function') throw new Error('no fetch');
  const ua = 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1';
  const r = await fetch(FONT_CSS, { headers: { 'User-Agent': ua } });
  if (!r.ok) throw new Error('font CSS ' + r.status);
  let css = await r.text();
  // keep only the latin subsets: the app is in English
  css = css.replace(/\/\*\s*([a-z-]+)\s*\*\/\s*(@font-face\s*{[^}]*})/g, (m, subset) => (subset === 'latin' || subset === 'latin-ext') ? m : '');
  const urls = [...new Set([...css.matchAll(/url\((https:\/\/fonts\.gstatic\.com\/[^)]+)\)/g)].map(m => m[1]))];
  if (!urls.length) throw new Error('no font files');
  mkdirSync('www/fonts', { recursive: true });
  let i = 0;
  for (const u of urls) {
    const fr = await fetch(u);
    if (!fr.ok) throw new Error('font file ' + fr.status);
    const name = `f${i++}.woff2`;
    writeFileSync('www/fonts/' + name, Buffer.from(await fr.arrayBuffer()));
    css = css.split(u).join('fonts/' + name);
  }
  writeFileSync('www/fonts/fonts.css', css.replaceAll('fonts/f', 'f'));
  const link = page.match(/<link rel="stylesheet" href="https:\/\/fonts\.googleapis\.com[^>]*>/);
  if (!link) throw new Error('font link not found in the app');
  return page.replace(/<link rel="preconnect"[^>]*>\s*/g, '').replace(link[0], '<link rel="stylesheet" href="fonts/fonts.css">');
}

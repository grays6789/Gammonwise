"""App Store creative assets: product page header (3840 x 1646, 21:9), search results (3840 x 2560, 3:2)
and the universal image (5244 x 2950, 16:9). Draws the real board from the app, no text.
Run after `node scripts/build-web.mjs`: python scripts/creative.py -> store/creative/*.png"""
import asyncio, os
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP = 'file://' + os.path.join(ROOT, 'www', 'index.html')
OUT = os.path.join(ROOT, 'store', 'creative')
SIZES = [('header-3840x1646', 3840, 1646), ('search-results-3840x2560', 3840, 2560), ('universal-5244x2950', 5244, 2950)]

JS = r"""
([W, H]) => {
  document.querySelectorAll('#tour, #guide, #boot').forEach(n => n.remove());
  [...document.body.children].forEach(n => { if (!/^(STYLE|LINK)$/.test(n.tagName)) n.remove(); });
  document.documentElement.setAttribute('data-theme', 'light');
  const st = document.createElement('style');
  st.textContent = `
    html, body { margin: 0; width: ${W}px; height: ${H}px; overflow: hidden; background: #0C2219; }
    .scene { position: absolute; inset: 0; background:
      radial-gradient(60% 75% at 50% 42%, #2C7656 0%, #1B5039 45%, #10301F 78%, #0A1E15 100%); }
    .scene::after { content: ''; position: absolute; inset: 0; background: radial-gradient(120% 90% at 50% 40%, transparent 55%, rgba(0,0,0,.45) 100%); }
    .wrap { position: absolute; left: 50%; top: 46%; transform: translate(-50%, -50%) rotate(-7deg); filter: drop-shadow(0 ${H*0.03}px ${H*0.04}px rgba(0,0,0,.55)); }
    .wrap .board-svg { display: block; width: 100%; height: auto; }
    .b-num, .pipl { display: none; }`;
  document.head.appendChild(st);
  const scene = document.createElement('div'); scene.className = 'scene'; document.body.appendChild(scene);
  const wrap = document.createElement('div'); wrap.className = 'wrap';
  // the board, large and tilted, to the left of centre; dice, the cube and loose checkers on the felt to the right
  const bw = Math.min(W * 0.56, H * 1.0 * (440 / 404));
  wrap.style.width = bw + 'px';
  wrap.style.left = (W * 0.40) + 'px'; wrap.style.top = (H * 0.48) + 'px';
  wrap.style.transform = 'translate(-50%, -50%) rotate(-8deg)';
  document.body.appendChild(wrap);
  const bv = new BoardView(wrap, {});
  const p = new Array(26).fill(0);
  p[6] = 4; p[8] = 3; p[13] = 4; p[4] = 2; p[24] = 2;
  p[19] = -3; p[17] = -3; p[12] = -4; p[1] = -2; p[20] = -2; p[22] = -1;
  bv.setPosition({ p, xo: 0, oo: 0 }, false);
  bv.cube(0);
  bv.arrows([{ from: 13, to: 7, kind: 'best' }, { from: 8, to: 4, kind: 'best' }]);
  // props
  const u = Math.min(W / 16, H / 9) * 1.0; // a unit that scales with the image
  const NS = 'http://www.w3.org/2000/svg';
  const svg = document.createElementNS(NS, 'svg');
  svg.setAttribute('viewBox', `0 0 ${W} ${H}`); svg.setAttribute('width', W); svg.setAttribute('height', H);
  svg.style.cssText = 'position:absolute;inset:0';
  const pips = { 6: [[.27,.25],[.73,.25],[.27,.5],[.73,.5],[.27,.75],[.73,.75]], 4: [[.27,.27],[.73,.27],[.27,.73],[.73,.73]], 5: [[.25,.25],[.75,.25],[.5,.5],[.25,.75],[.75,.75]] };
  const die = (x, y, s, rot, n) => `<g transform="translate(${x} ${y}) rotate(${rot})" filter="url(#sh)"><rect x="${-s/2}" y="${-s/2}" width="${s}" height="${s}" rx="${s*.18}" fill="url(#dieg)" stroke="#CFC3AE" stroke-width="${s*.012}"/>${pips[n].map(([a,b]) => `<circle cx="${(a-.5)*s}" cy="${(b-.5)*s}" r="${s*.085}" fill="#1D1A18"/>`).join('')}</g>`;
  const chk = (x, y, r, dark) => `<g filter="url(#sh)"><circle cx="${x}" cy="${y}" r="${r}" fill="url(#${dark ? 'ckd' : 'ckl'})" stroke="${dark ? '#6C5A51' : '#BFAE86'}" stroke-width="${r*.1}"/><circle cx="${x}" cy="${y}" r="${r*.62}" fill="none" stroke="${dark ? '#57484380' : '#CDBD93'}" stroke-width="${r*.07}"/></g>`;
  const cube = (x, y, s, rot) => `<g transform="translate(${x} ${y}) rotate(${rot})" filter="url(#sh)"><rect x="${-s/2}" y="${-s/2}" width="${s}" height="${s}" rx="${s*.14}" fill="#FBF8F1" stroke="#B8862F" stroke-width="${s*.05}"/><text y="${s*.2}" text-anchor="middle" font-family="DejaVu Sans, Arial, sans-serif" font-weight="700" font-size="${s*.52}" fill="#1D1A18">64</text></g>`;
  const rx = W * 0.80;
  svg.innerHTML = `<defs><filter id="sh" x="-40%" y="-40%" width="180%" height="190%"><feDropShadow dx="0" dy="${u*.12}" stdDeviation="${u*.12}" flood-color="#000" flood-opacity=".5"/></filter>
    <linearGradient id="dieg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFFDF7"/><stop offset="1" stop-color="#E4DACA"/></linearGradient>
    <radialGradient id="ckl" cx="40%" cy="35%" r="70%"><stop offset="0" stop-color="#FFFCF3"/><stop offset="1" stop-color="#E3D7BC"/></radialGradient>
    <radialGradient id="ckd" cx="40%" cy="35%" r="70%"><stop offset="0" stop-color="#4A403C"/><stop offset="1" stop-color="#1A1615"/></radialGradient></defs>
    ${cube(rx + u*1.1, H*0.24, u*1.25, 12)}
    ${die(rx - u*0.9, H*0.50, u*1.35, -16, 6)}${die(rx + u*0.9, H*0.56, u*1.35, 10, 4)}
    ${chk(rx - u*0.3, H*0.80, u*0.62, false)}${chk(rx + u*1.15, H*0.84, u*0.62, true)}${chk(rx + u*0.45, H*0.88, u*0.62, false)}`;
  document.body.appendChild(svg);
  return bw;
}"""

async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as pw:
        b = await pw.chromium.launch()
        for name, W, H in SIZES:
            pg = await b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=1)
            await pg.add_init_script("try{localStorage.setItem('x','1')}catch(e){}")
            await pg.goto(APP); await pg.wait_for_timeout(2500)
            await pg.evaluate(JS, [W, H]); await pg.wait_for_timeout(600)
            await pg.screenshot(path=os.path.join(OUT, name + '.png'), omit_background=False)
            await pg.close()
        await b.close()
    print('Creative assets written to store/creative/')

asyncio.run(main())

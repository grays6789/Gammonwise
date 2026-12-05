"""App Store creative assets:
  product page header   3840 x 1646 (21:9)
  search results        3840 x 2560 (3:2)
  universal             5244 x 2950 (16:9, used for both if you prefer one image)

Draws the real board from the app (in perspective, mid-game) and frames the real iPhone screenshots
from store/screenshots/raw (made by scripts/screenshots.py) in phone bodies.
Run after `node scripts/build-web.mjs` and the screenshots script:
  python scripts/creative.py -> store/creative/*.png
"""
import asyncio, base64, os
from playwright.async_api import async_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP = 'file://' + os.path.join(ROOT, 'www', 'index.html')
OUT = os.path.join(ROOT, 'store', 'creative')
RAW = os.path.join(ROOT, 'store', 'screenshots', 'raw')

# name, CSS width, CSS height, layout (rendered at 2x)
SIZES = [('header-3840x1646', 1920, 823, 'header'),
         ('search-results-3840x2560', 1920, 1280, 'search'),
         ('universal-5244x2950', 2622, 1475, 'universal')]


def data_url(name):
    with open(os.path.join(RAW, name), 'rb') as f:
        return 'data:image/png;base64,' + base64.b64encode(f.read()).decode()


JS = r"""
([W, H, layout, shots]) => {
  document.querySelectorAll('#tour, #guide, #boot').forEach(n => n.remove());
  [...document.body.children].forEach(n => { if (!/^(STYLE|LINK)$/.test(n.tagName)) n.remove(); });
  document.documentElement.setAttribute('data-theme', 'light');
  const FONT = `'Figtree', 'Inter Display', 'Inter', -apple-system, sans-serif`;
  const st = document.createElement('style');
  st.textContent = `
    html, body { margin: 0; width: ${W}px; height: ${H}px; overflow: hidden; background: #0B1F16; }
    .felt { position: absolute; inset: 0; background:
      radial-gradient(70% 90% at 50% 18%, #2F7A59 0%, #1D553D 38%, #123825 68%, #0A2017 100%); }
    .grain { position: absolute; inset: 0; opacity: .22; mix-blend-mode: overlay; }
    .vig { position: absolute; inset: 0; background: radial-gradient(110% 95% at 50% 35%, transparent 50%, rgba(0,0,0,.55) 100%); }
    .lamp { position: absolute; inset: 0; background: radial-gradient(38% 55% at 50% 30%, rgba(255,226,160,.16), transparent 70%); mix-blend-mode: screen; }
    .b-num, .pipl { display: none; }
    .board3d { position: absolute; transform-style: preserve-3d; }
    .board3d .board-svg { display: block; width: 100%; height: auto; }
    .bshadow { position: absolute; border-radius: 3%; background: rgba(0,0,0,.6); filter: blur(28px); }
    .t { position: absolute; color: #FBF6EA; font-family: ${FONT}; letter-spacing: -.03em; }
    .t h1 { margin: 0; font-weight: 800; line-height: .98; text-wrap: balance; text-shadow: 0 4px 30px rgba(0,0,0,.35); }
    .t p { margin: 0; font-weight: 500; letter-spacing: -.01em; color: rgba(251,246,234,.82); line-height: 1.3; }
    .t .eb { font-weight: 800; letter-spacing: .14em; text-transform: uppercase; color: #E2B45C; }
    .t h1 em { font-style: normal; color: #F2C56B; }
    .phone { position: absolute; background: #0E0E10; box-shadow: 0 0 0 2px #3A3A3E, 0 40px 80px rgba(0,0,0,.55), 0 12px 24px rgba(0,0,0,.4); }
    .phone img { position: absolute; display: block; object-fit: cover; }
    .phone .island { position: absolute; left: 50%; transform: translateX(-50%); background: #000; border-radius: 999px; }
    .chip { position: absolute; font-family: ${FONT}; font-weight: 700; border-radius: 999px; display: flex; align-items: center; gap: .45em; box-shadow: 0 14px 34px rgba(0,0,0,.4); letter-spacing: -.01em; white-space: nowrap; }
    .chip i { width: .62em; height: .62em; border-radius: 50%; display: inline-block; }
    .chip.best { background: #FBF6EA; color: #2A2118; }
    .chip.best i { background: #E2B45C; }
    .chip.mis { background: #FBF6EA; color: #2A2118; }
    .chip .mono { margin-left: .2em; font-family: 'IBM Plex Mono', ui-monospace, monospace; font-weight: 500; opacity: .7; }
    .chip .tag { background: #F6DCCB; color: #A2391F; padding: .12em .5em; border-radius: .4em; }`;
  document.head.appendChild(st);
  const add = (cls, html = '', css = '') => { const d = document.createElement('div'); d.className = cls; d.innerHTML = html; d.style.cssText = css; document.body.appendChild(d); return d; };
  add('felt');
  add('grain', `<svg width="100%" height="100%"><filter id="n"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="3" stitchTiles="stitch"/><feColorMatrix values="0 0 0 0 .5  0 0 0 0 .5  0 0 0 0 .5  0 0 0 1 0"/></filter><rect width="100%" height="100%" filter="url(#n)"/></svg>`);
  add('lamp');

  // a real mid-game position: both sides have built points, one blot each, a hit on the bar is near
  const P = new Array(26).fill(0);
  P[6] = 4; P[8] = 2; P[13] = 3; P[5] = 2; P[4] = 2; P[11] = 1; P[24] = 1;
  P[19] = -4; P[17] = -3; P[12] = -3; P[20] = -2; P[21] = -2; P[1] = -1;
  const board = (x, y, w, tilt, rz, arrows) => {
    add('bshadow', '', `left:${x - w * .46}px; top:${y - w * .2}px; width:${w * .92}px; height:${w * .62}px; transform: perspective(${w * 1.8}px) rotateX(${tilt}deg) rotateZ(${rz}deg) translateY(${w * .06}px);`);
    const wrap = add('board3d', '', `left:${x - w / 2}px; top:${y - w * .46}px; width:${w}px; transform: perspective(${w * 1.8}px) rotateX(${tilt}deg) rotateZ(${rz}deg);`);
    const bv = new BoardView(wrap, {});
    bv.setPosition({ p: P.slice(), xo: 0, oo: 0 }, false);
    bv.cube(0);
    if (arrows) bv.arrows(arrows);
    return wrap;
  };
  // props: dice, the doubling cube and loose checkers, drawn in SVG
  const pips = { 1: [[.5,.5]], 2: [[.27,.27],[.73,.73]], 3: [[.25,.25],[.5,.5],[.75,.75]], 4: [[.27,.27],[.73,.27],[.27,.73],[.73,.73]], 5: [[.25,.25],[.75,.25],[.5,.5],[.25,.75],[.75,.75]], 6: [[.27,.24],[.73,.24],[.27,.5],[.73,.5],[.27,.76],[.73,.76]] };
  const die = (x, y, s, rot, n) => `<g transform="translate(${x} ${y}) rotate(${rot})" filter="url(#sh)"><rect x="${-s/2}" y="${-s/2}" width="${s}" height="${s}" rx="${s*.2}" fill="url(#dieg)"/><rect x="${-s/2}" y="${-s/2}" width="${s}" height="${s}" rx="${s*.2}" fill="none" stroke="#fff" stroke-opacity=".7" stroke-width="${s*.02}"/>${pips[n].map(([a,b]) => `<circle cx="${(a-.5)*s}" cy="${(b-.5)*s}" r="${s*.09}" fill="#1D1A18"/>`).join('')}</g>`;
  const chk = (x, y, r, dark, sq = 1) => `<g filter="url(#sh)" transform="translate(${x} ${y}) scale(1 ${sq})"><circle r="${r}" fill="url(#${dark ? 'ckd' : 'ckl'})" stroke="${dark ? '#6C5A51' : '#BFAE86'}" stroke-width="${r*.08}"/><circle r="${r*.64}" fill="none" stroke="${dark ? '#5a4a44' : '#CDBD93'}" stroke-width="${r*.07}"/></g>`;
  const cube = (x, y, s, rot) => `<g transform="translate(${x} ${y}) rotate(${rot})" filter="url(#sh)"><rect x="${-s/2}" y="${-s/2}" width="${s}" height="${s}" rx="${s*.14}" fill="url(#dieg)" stroke="#B8862F" stroke-width="${s*.045}"/><text y="${s*.19}" text-anchor="middle" font-family="${FONT}" font-weight="800" font-size="${s*.5}" fill="#1D1A18" letter-spacing="-1">64</text></g>`;
  const props = (inner, u) => add('', `<svg viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" style="position:absolute;inset:0"><defs>
    <filter id="sh" x="-50%" y="-50%" width="200%" height="220%"><feDropShadow dx="0" dy="${u*.14}" stdDeviation="${u*.13}" flood-color="#000" flood-opacity=".55"/></filter>
    <linearGradient id="dieg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFFEF9"/><stop offset=".6" stop-color="#F3ECDD"/><stop offset="1" stop-color="#D9CDB7"/></linearGradient>
    <radialGradient id="ckl" cx="38%" cy="32%" r="75%"><stop offset="0" stop-color="#FFFCF3"/><stop offset="1" stop-color="#DCCEB0"/></radialGradient>
    <radialGradient id="ckd" cx="38%" cy="32%" r="75%"><stop offset="0" stop-color="#55493F"/><stop offset="1" stop-color="#171312"/></radialGradient></defs>${inner}</svg>`, 'position:absolute;inset:0;pointer-events:none');
  const phone = (src, x, y, h, rot, z = 1) => {
    const w = h * 1320 / 2868 + h * .03, r = h * .085, b = h * .015;
    const sb = h * .058, sw = w - 2*b, fs = h * .0175;
    const p = add('phone', `<div style="position:absolute;left:${b}px;top:${b}px;width:${sw}px;height:${h - 2*b}px;border-radius:${r - b}px;overflow:hidden;background:#EDF0EB">
        <div style="position:absolute;left:${sw*.11}px;top:${sb*.36}px;font:700 ${fs}px/1 ${FONT};color:#111;letter-spacing:-.01em">9:41</div>
        <svg viewBox="0 0 64 14" style="position:absolute;right:${sw*.08}px;top:${sb*.38}px;height:${fs*.85}px"><g fill="#111"><rect x="0" y="9" width="3" height="5" rx="1"/><rect x="5" y="6" width="3" height="8" rx="1"/><rect x="10" y="3" width="3" height="11" rx="1"/><rect x="15" y="0" width="3" height="14" rx="1"/><rect x="34" y="1" width="24" height="12" rx="3.5" fill="none" stroke="#111" stroke-width="1.4"/><rect x="36" y="3" width="18" height="8" rx="2"/><rect x="59.5" y="5" width="2" height="4" rx="1"/></g></svg>
        <img src="${src}" style="left:0;top:${sb}px;width:${sw}px;height:${sw * 2868 / 1320}px;border-radius:0"></div><div class="island" style="top:${h*.018}px;width:${w*.27}px;height:${h*.032}px"></div>`,
      `left:${x - w/2}px; top:${y - h/2}px; width:${w}px; height:${h}px; border-radius:${r}px; transform: rotate(${rot}deg); z-index:${z}`);
    return p;
  };
  const text = (html, css) => add('t', html, css);
  const chip = (cls, html, css) => add('chip ' + cls, html, css);

  if (layout === 'header' || layout === 'universal') {
    const u = H / 9;
    // the board, seen from a player's seat, its near edge running out of frame
    const bw = layout === 'header' ? W * .42 : W * .5;
    board(W * .5, H * (layout === 'header' ? .655 : .63), bw, 46, -3, [{ from: 13, to: 8, kind: 'best' }, { from: 13, to: 10, kind: 'best' }]);
    add('vig');
    props(
      die(W * (layout === 'header' ? .165 : .13), H * (layout === 'header' ? .64 : .70), u * 1.05, -18, 5) + die(W * (layout === 'header' ? .225 : .19), H * (layout === 'header' ? .79 : .80), u * 1.05, 12, 3) +
      cube(W * (layout === 'header' ? .815 : .88), H * .60, u * .95, 14) +
      chk(W * (layout === 'header' ? .79 : .85), H * .86, u * .5, false, .9) + chk(W * (layout === 'header' ? .845 : .915), H * .82, u * .5, true, .9), u);
    const fs = layout === 'header' ? H * .105 : H * .095;
    text(`<p class="eb" style="font-size:${fs*.22}px;margin-bottom:${fs*.28}px">The backgammon coach</p><h1 style="font-size:${fs}px">Every move, <em>coached.</em></h1>`,
      `left:0; right:0; top:${H * (layout === 'header' ? .065 : .085)}px; text-align:center;`);
    // the coach's verdict, as it appears in the app, floating over the board
    const cf = H * (layout === 'header' ? .036 : .03);
    chip('best', `<i></i>Best move<span class="mono">13/8 13/10</span>`, `font-size:${cf}px; padding:${cf*.55}px ${cf*.9}px; left:${W * (layout === 'header' ? .175 : .17)}px; top:${H * (layout === 'header' ? .335 : .40)}px; transform: rotate(-4deg)`);

  }

  if (layout === 'search') {
    const u = H / 9;
    add('vig');
    // the real app, in two phones on the right
    phone(shots.review, W * .855, H * .54, H * .78, 7, 1);
    phone(shots.coach, W * .655, H * .53, H * .84, -4, 2);
    props(die(W * .14, H * .84, u * 1.0, -16, 6) + die(W * .225, H * .87, u * 1.0, 9, 4) + chk(W * .36, H * .93, u * .48, true, .92), u);
    const fs = H * .098;
    text(`<p class="eb" style="font-size:${fs*.24}px;margin-bottom:${fs*.3}px">Backgammon coach</p>
      <h1 style="font-size:${fs}px">Get better<br>every <em>game.</em></h1>
      <p style="font-size:${fs*.34}px;margin-top:${fs*.42}px;max-width:${W*.33}px">Every move graded, the best play shown on the board, and 16 opponents from first-timer to world class.</p>`,
      `left:${W * .065}px; top:${H * .15}px; max-width:${W * .44}px`);
  }
  return true;
}"""


async def main():
    os.makedirs(OUT, exist_ok=True)
    shots = {'coach': data_url('1-coach.png'), 'review': data_url('3-review.png')}
    async with async_playwright() as pw:
        b = await pw.chromium.launch()
        for name, W, H, layout in SIZES:
            pg = await b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=2)
            await pg.add_init_script("try{localStorage.setItem('x','1')}catch(e){}")
            await pg.goto(APP); await pg.wait_for_timeout(2500)
            await pg.evaluate(JS, [W, H, layout, shots]); await pg.wait_for_timeout(900)
            path = os.path.join(OUT, name + '.png')
            await pg.screenshot(path=path, omit_background=False)
            await pg.close()
            # App Store Connect rejects alpha channels
            try:
                from PIL import Image
                Image.open(path).convert('RGB').save(path)
            except ImportError:
                pass
        await b.close()
    print('Creative assets written to store/creative/')

asyncio.run(main())

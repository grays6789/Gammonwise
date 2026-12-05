"""App Store screenshots for Gammonwise.

Plays through the app in a headless browser (the iPhone build in www/, with its bundled fonts),
captures six screens at 1320 x 2868 (6.9-inch iPhone), and frames each one with a headline.

  python scripts/screenshots.py            -> store/screenshots/raw/*.png and store/screenshots/*.png

Run `node scripts/build-web.mjs` first. The GitHub workflow "App Store screenshots" does both.
"""
import asyncio, base64, os, sys
from playwright.async_api import async_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP = 'file://' + os.path.join(ROOT, 'www', 'index.html')
OUT = os.path.join(ROOT, 'store', 'screenshots')
RAW = os.path.join(OUT, 'raw')
W, H = 440, 956  # CSS pixels; x3 = 1320 x 2868

# A fixed seed, so every run plays the same game
SEED = "(()=>{let a=%d;Math.random=function(){a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};})();"

SHOTS = [
    ('1-coach', 'A coach on every move', 'Every move graded, with the better play shown on the board'),
    ('2-opponents', 'Sixteen opponents, or build your own', 'Set their strength, playing style and doubling habits'),
    ('3-review', 'Skill or luck? Now you know', 'Review every game: your errors, the win chances and the dice'),
    ('4-learn', 'Nineteen lessons, rules to match play', 'Short lessons with real positions and practice'),
    ('5-train', 'Practise what you get wrong', 'Daily mix, 990 puzzles, cube quizzes and your own mistakes'),
    ('6-home', 'A clear plan to get better', 'Your rating, your streak and the next step, every day'),
]


async def page(browser, seed=6, fresh=True):
    pg = await browser.new_page(viewport={'width': W, 'height': H}, device_scale_factor=3)
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.add_init_script(SEED % seed)
    if fresh:
        await pg.add_init_script("try{localStorage.clear()}catch(e){}")
    await pg.goto(APP)
    await pg.wait_for_timeout(2500)
    if await pg.locator('#tr-skip').count():
        await pg.evaluate("Tour.close()")
        await pg.wait_for_timeout(400)
    pg.errs = errs
    return pg


async def wait_phase(pg, want, tries=80):
    for _ in range(tries):
        ph = await pg.evaluate("Play.G ? Play.G.phase + ':' + Play.G.turn : ''")
        if any(ph.startswith(w) for w in want):
            return ph
        # answer any cube offer by taking
        if await pg.locator('#sheet:not([hidden]) [data-x=take], #sheet:not([hidden]) [data-c=take]').count():
            await pg.locator('#sheet:not([hidden]) [data-x=take], #sheet:not([hidden]) [data-c=take]').first.click()
        await pg.wait_for_timeout(250)
    return await pg.evaluate("Play.G ? Play.G.phase + ':' + Play.G.turn : ''")


async def autoplay(pg, max_turns=400):
    """Play a whole game: the 'human' side mostly plays the engine's best move, sometimes a worse one."""
    await pg.evaluate("Object.assign(Store.s.settings, { speed: 8, pauseOn: 'never', coach: 'silent', cube: false }); Store.save();")
    for t in range(max_turns):
        st = await pg.evaluate("""async (t) => {
          const G = Play.G;
          if (!G || G.phase === 'over' || G.result) return 'over';
          if (Play.busy) return 'busy';
          if (G.turn !== 'h') return 'wait';
          if (G.phase === 'review') { await Play.act('continue'); return 'cont'; }
          if (G.phase === 'preroll') { await Play.act('roll'); return 'roll'; }
          if (G.phase === 'move' && Play.seqs) {
            if (!Play.staged.length) {
              const r = await Eng.q('hint', { pos: G.pos, d1: G.dice[0], d2: G.dice[1], depth: 0 });
              if (r && r.length && r[0].seq.length) { const k = (t % 4 === 3 && r.length > 2) ? 2 : (t % 5 === 1 && r.length > 1) ? 1 : 0; Play.applySteps(r[k].seq); }
            }
            await Play.act('done'); return 'done';
          }
          return 'idle:' + G.phase; }""", t)
        if st == 'over':
            return True
        # answer a cube offer, if any, by taking
        take = pg.locator('#sheet:not([hidden]) button', has_text='Take')
        if await take.count():
            await take.first.click()
        await pg.wait_for_timeout(350 if st in ('wait', 'busy') else 150)
    return False


async def raw_shots(browser):
    os.makedirs(RAW, exist_ok=True)
    # 1. coach: a played move with feedback and the best move
    pg = await page(browser)
    await pg.click('.nav button[data-tab="play"]'); await pg.wait_for_timeout(400)
    await pg.click('button.row.bot.sug'); await pg.wait_for_timeout(700)
    await pg.locator('#sheet button', has_text='Play').first.click(); await pg.wait_for_timeout(3000)
    # wait for our turn, then play a clearly weaker move so the coach has something to show
    for _ in range(3):
        ph = await wait_phase(pg, ['preroll:h', 'move:h'])
        if ph.startswith('preroll'):
            await pg.click('[data-act=roll]'); await pg.wait_for_timeout(1500); continue
        break
    await pg.wait_for_timeout(800)
    await pg.evaluate("""async () => {
      const G = Play.G;
      const r = await Eng.q('hint', { pos: G.pos, d1: G.dice[0], d2: G.dice[1], depth: 1 });
      const pick = r.find(c => r[0].eq - c.eq >= 0.05 && r[0].eq - c.eq < 0.2) || r[r.length - 1];
      Play.applySteps(pick.seq); }""")
    await pg.wait_for_timeout(600)
    await pg.locator('[data-act=done]').click(); await pg.wait_for_timeout(7000)
    await pg.screenshot(path=os.path.join(RAW, '1-coach.png'))
    print('coach', pg.errs)
    await pg.close()

    # 2. opponents
    pg = await page(browser)
    # the opponent maker, filled in: shows that you can build your own
    await pg.click('.nav button[data-tab="play"]'); await pg.wait_for_timeout(500)
    await pg.evaluate("Maker.open()"); await pg.wait_for_timeout(500)
    await pg.evaluate("(() => { Object.assign(Maker.d, { name: 'Uncle Ray', elo: 1700, style: 'hit', dbl: 'early', take: 'all' }); Maker.render(document.querySelector('#main')); })()")
    await pg.wait_for_timeout(500)
    await pg.screenshot(path=os.path.join(RAW, '2-opponents.png'))
    await pg.close()

    # 3. review: play a whole game, then open its review at the Luck vs skill section
    pg = await page(browser, seed=11)
    # no cube in this game, so the review shows checker play and luck rather than a list of cube decisions
    await pg.evaluate("Object.assign(Store.s.settings, { cube: false }); Store.save();")
    await pg.click('.nav button[data-tab="play"]'); await pg.wait_for_timeout(400)
    await pg.click('button.row.bot.sug'); await pg.wait_for_timeout(700)
    await pg.locator('#sheet button', has_text='Play').first.click(); await pg.wait_for_timeout(2500)
    finished = await autoplay(pg)
    print('game finished', finished)
    await pg.evaluate("Object.assign(Store.s.settings, { speed: 1, pauseOn: 'inacc', coach: 'live', cube: true }); Store.save();")
    await pg.evaluate("closeSheet()"); await pg.wait_for_timeout(400)
    await pg.evaluate("Review.open(Play.G.id)")
    for _ in range(120):
        if not await pg.evaluate("Review.analyzing"): break
        await pg.wait_for_timeout(500)
    await pg.wait_for_timeout(800)
    await pg.evaluate("(() => { const l = document.querySelector('.luck'); const m = document.querySelector('#main'); if (l) m.scrollTo(0, l.getBoundingClientRect().top + m.scrollTop - 330); })()")
    await pg.wait_for_timeout(500)
    await pg.evaluate("document.querySelectorAll('.toast').forEach(t => t.remove())")
    await pg.screenshot(path=os.path.join(RAW, '3-review.png'))
    print('review', pg.errs)
    await pg.close()

    # 4. a lesson
    pg = await page(browser)
    await pg.click('.nav button[data-tab="learn"]'); await pg.wait_for_timeout(400)
    await pg.evaluate("Learn.open('rules')"); await pg.wait_for_timeout(800)
    await pg.screenshot(path=os.path.join(RAW, '4-learn.png'))
    await pg.close()

    # 5. train
    pg = await page(browser)
    await pg.click('.nav button[data-tab="train"]'); await pg.wait_for_timeout(600)
    await pg.screenshot(path=os.path.join(RAW, '5-train.png'))
    await pg.close()

    # 6. home
    pg = await page(browser)
    await pg.screenshot(path=os.path.join(RAW, '6-home.png'))
    await pg.close()


FRAME = """<!DOCTYPE html><html><head><meta charset="utf-8">
<link rel="stylesheet" href="file://{fonts}">
<style>
*{{box-sizing:border-box;margin:0}}
body{{width:1320px;height:2868px;overflow:hidden;background:radial-gradient(120% 70% at 50% 18%,#2A7254 0%,#1A4C37 50%,#0F3022 100%);font-family:'Figtree',-apple-system,'Segoe UI',Roboto,sans-serif;color:#F7F2E6;display:flex;flex-direction:column;align-items:center}}
h1{{margin-top:150px;font-weight:900;font-size:100px;line-height:1.04;letter-spacing:-.03em;text-align:center;max-width:1150px;text-wrap:balance}}
p{{margin-top:34px;font-weight:600;font-size:46px;line-height:1.25;color:#C9D9CE;text-align:center;max-width:1050px;text-wrap:balance}}
.shot{{margin-top:110px;width:1040px;border-radius:84px;overflow:hidden;border:10px solid #0B1F17;box-shadow:0 40px 90px rgba(0,0,0,.45),0 0 0 2px rgba(247,242,230,.12)}}
.shot img{{display:block;width:100%}}
</style></head><body><h1>{title}</h1><p>{sub}</p><div class="shot"><img src="data:image/png;base64,{img}"></div></body></html>"""


async def framed(browser):
    fonts = os.path.join(ROOT, 'www', 'fonts', 'fonts.css')
    pg = await browser.new_page(viewport={'width': 1320, 'height': 2868}, device_scale_factor=1)
    for key, title, sub in SHOTS:
        img = base64.b64encode(open(os.path.join(RAW, key + '.png'), 'rb').read()).decode()
        html = FRAME.format(fonts=fonts, title=title, sub=sub, img=img)
        path = os.path.join(RAW, '_frame.html')
        open(path, 'w').write(html)
        await pg.goto('file://' + path)
        await pg.wait_for_timeout(700)
        await pg.screenshot(path=os.path.join(OUT, key + '.png'))
    os.remove(os.path.join(RAW, '_frame.html'))
    await pg.close()


async def main():
    os.makedirs(OUT, exist_ok=True)
    for f in os.listdir(OUT):
        if f.endswith('.png'): os.remove(os.path.join(OUT, f))
    async with async_playwright() as p:
        b = await p.chromium.launch()
        await raw_shots(b)
        await framed(b)
        await b.close()
    print('Screenshots written to store/screenshots/')

asyncio.run(main())

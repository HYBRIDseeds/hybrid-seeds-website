import sys,os
from playwright.sync_api import sync_playwright
U='/workspace/spanish/ultimate'
args=[a for a in sys.argv[1:] if not a.startswith('--')]
url='file://'+(args[0] if args else U+'/app/index.html')
dark='--dark' in sys.argv
errs=[]
with sync_playwright() as p:
    b=p.chromium.launch()
    ctx=b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,color_scheme='dark' if dark else 'light')
    pg=ctx.new_page(); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
    pg.goto(url); pg.wait_for_timeout(1500)
    sfx='_dark' if dark else ''
    pg.screenshot(path=f'{U}/screens/01_home{sfx}.png')
    pg.click('#start'); pg.wait_for_timeout(800); pg.screenshot(path=f'{U}/screens/02_study_front{sfx}.png')
    pg.click('#show'); pg.wait_for_timeout(900); pg.screenshot(path=f'{U}/screens/03_study_back{sfx}.png',full_page=True)
    pg.click('.grades .g3'); pg.wait_for_timeout(500)
    for i in range(6):
        if pg.query_selector('#show'): pg.click('#show'); pg.wait_for_timeout(250); pg.click('.grades .g3'); pg.wait_for_timeout(250)
    pg.screenshot(path=f'{U}/screens/04_study_later{sfx}.png')
    pg.click('.seg button[data-m=type]'); pg.wait_for_timeout(500); pg.fill('#typ','perro'); pg.click('#chk'); pg.wait_for_timeout(1200); pg.screenshot(path=f'{U}/screens/05_type{sfx}.png',full_page=True)
    pg.click('.seg button[data-m=listen]'); pg.wait_for_timeout(700); pg.click('.opt'); pg.wait_for_timeout(500); pg.screenshot(path=f'{U}/screens/06_listen{sfx}.png',full_page=True)
    pg.evaluate("APP.go('sounds')"); pg.wait_for_timeout(500); pg.screenshot(path=f'{U}/screens/07_sounds{sfx}.png')
    pg.click('[data-p="18"]'); pg.wait_for_timeout(700); pg.screenshot(path=f'{U}/screens/08_sound_rr{sfx}.png')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    pg.click('#pairs'); pg.wait_for_timeout(700); pg.click('.pairbtns button'); pg.wait_for_timeout(400); pg.screenshot(path=f'{U}/screens/09_pairs{sfx}.png')
    pg.keyboard.press('Escape')
    pg.evaluate("APP.go('verbs')"); pg.wait_for_timeout(400); pg.screenshot(path=f'{U}/screens/10_verbs{sfx}.png')
    pg.click('[data-t="1"]'); pg.wait_for_timeout(600); pg.screenshot(path=f'{U}/screens/11_tense{sfx}.png')
    pg.keyboard.press('Escape'); pg.click('#vd'); pg.wait_for_timeout(500); pg.click('#dchk'); pg.wait_for_timeout(500); pg.screenshot(path=f'{U}/screens/12_drill{sfx}.png'); pg.keyboard.press('Escape')
    pg.evaluate("APP.go('words')"); pg.wait_for_timeout(1200); pg.screenshot(path=f'{U}/screens/13_words{sfx}.png')
    pg.click('.mini'); pg.wait_for_timeout(800); pg.screenshot(path=f'{U}/screens/14_word_detail{sfx}.png'); pg.keyboard.press('Escape')
    pg.evaluate("APP.go('me')"); pg.wait_for_timeout(500); pg.screenshot(path=f'{U}/screens/15_progress{sfx}.png',full_page=True)
    pg.evaluate("APP.go('home')"); pg.wait_for_timeout(1500); pg.screenshot(path=f'{U}/screens/16_home_after{sfx}.png')
    b.close()
print('errors',errs[:10])

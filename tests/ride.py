"""Race strategy, actual tap controls, keyboard, pause and persistence."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json

STRATEGIES = """i=>{
 guest=i;startStage(-1);startStage(1);route=complete
 return ['idle','timed','paced','spam','rough'].map(mode=>{
  scores=Array(10).fill(mode==='rough'?1:3);gait=assess();startStage(12)
  const r=ride
  while(!r.done&&r.time<60){
   const rest=mode==='paced'&&r.me.x>=125&&r.me.x<165
   if(mode==='spam'||(mode!=='idle'&&!rest&&r.time>=0&&r.time-r.lastTap>.36&&Math.abs(beatOffset(r))<.06))raceTap()
   updateRide(r,1/90)
  }
  if(!r.done||r.photo.length!==5||Math.abs(r.photo[r.winner.i].x-250)>.001)throw Error("finish camera")
  r.paused=true
  return {mode,rank:place(r),time:r.me.finish,hits:r.hits,misses:r.misses,reserve:r.reserve}
 })
}"""

def check(page):
    ev=page.evaluate
    page.goto('https://race.test/')
    version = json.loads(Path('version.json').read_text())['version']
    assert page.locator('.release').inner_text()=='v'+version
    assert all('v'+version in Path(f).read_text() for f in ['README.md','CHANGELOG.md'])
    for horse in range(3):
        stats=ev(STRATEGIES,horse)
        print(horse,[(s['mode'],s['rank'],round(s['time'],2)) for s in stats],flush=True)
        idle,timed,paced,spam,rough=stats
        assert all(13 < s["time"] < 17 for s in stats)
        assert paced['rank']==1 and idle['rank']>1
        assert paced['time']<timed['time']<idle['time']<spam['time']
        assert timed['time']<rough['time'] and spam['misses']>0
        assert paced['reserve']>timed['reserve']
    ev("guest=0;startStage(-1);startStage(1);scores=Array(10).fill(3);marks=Array(10).fill(true);startStage(12)")
    page.wait_for_selector('#paceTap')
    assert ev('ride.field.length===5&&ride.me.i===2')
    page.locator('#holdRun').tap()
    page.wait_for_function('ride.paused')
    now=ev('ride.time')
    page.wait_for_timeout(160)
    assert now==ev('ride.time')
    page.locator('#resume').tap()
    page.wait_for_function('!ride.paused')
    ev('ride.time=.01;ride.now=clock()')
    page.locator('#paceTap').tap()
    assert ev('ride.started')
    page.wait_for_function('ride.time>.65')
    page.keyboard.press('Space')
    assert ev('ride.hits+ride.misses>0')
    ev("while(!ride.done)updateRide(ride,1/90)")
    page.wait_for_selector('#same')
    assert page.locator('.placing span').count()==5
    assert ev('document.documentElement.scrollWidth<=innerWidth')
    rec=ev('book[guest]')
    assert rec['trail']['distance']==250 and rec['best250']==rec['trail']['seconds']
    page.reload()
    page.locator('.primary').tap()
    page.wait_for_function('stage===-1')
    assert ev('job.trail')==rec['trail']
    print('PASS input, pause, order, return')

if __name__=='__main__':
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
        for w in (400,1400):
            t=b.new_page(viewport={'width':w,'height':850},has_touch=True,is_mobile=w<600)
            t.route('https://race.test/**',lambda route:route.fulfill(path='index.html',content_type='text/html'))
            errors=[]
            t.on('pageerror',lambda e:errors.append(str(e)))
            t.set_default_timeout(8500)
            check(t)
            assert not errors,errors
            t.close()

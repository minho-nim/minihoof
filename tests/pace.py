"""Replay taps on a phone, including a slow reaction and a close double-tap."""
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':390,'height':844},has_touch=True,is_mobile=True)
    page.route('https://race.test/**',lambda r:r.fulfill(path='index.html',content_type='text/html'))
    page.add_init_script('window.requestAnimationFrame=()=>0')
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto('https://race.test/')
    ev=page.evaluate
    tap=page.locator('#paceTap')
    for i in range(3):
        ev("""i=>{
          guest=i;startStage(-1);startStage(1);route=complete
          scores=Array(10).fill(3);marks=Array(10).fill(true)
          startStage(12)
          window.sim=seconds=>{
            for(let n=0;n<Math.round(seconds*90);n++)updateRide(ride,1/90)
            rideScene(ride.now)
          }
          sim(2.94)
        }""",i)
        tap.tap()
        ev('sim(.12)')
        assert ev('ride.started')
        for n in range(4):
            ev('while(!ride.done&&!tapReady(ride))updateRide(ride,1/90);sim(0)')
            assert tap.inner_text()=='지금 톡!'
            ev('sim(.29)')
            tap.tap()
            ev('sim(.16)')
            tap.tap()
            assert ev('ride.hits')==n+1 and ev('ride.misses')==0
        for style in ['idle','pace','delayed']:
            result=ev("""style=>{
              startStage(12)
              const r=ride
              let min=200,max=0,back=0,prev=0,scheduled=null
              while(!r.done&&r.time<55){
                if(style!=='idle'&&r.time>=0&&!r.started)raceTap()
                if(style!=='idle'&&scheduled===null&&tapReady(r))
                  scheduled=r.time+(style==='pace'?.19:.29)
                if(scheduled!==null&&r.time>=scheduled){raceTap();scheduled=null}
                updateRide(r,1/90)
                const cam=raceCamera(r),nose=r.me.x*cam.scale-cam.scroll
                if(!r.me.finish){
                  min=Math.min(min,nose);max=Math.max(max,nose)
                  back=Math.max(back,prev-nose);prev=nose
                }
              }
              return [r.done,r.hits,r.misses,min,max,back]
            }""",style)
            print(i,style,result)
            done,hits,misses,left,right,retreat=result
            assert done and left>=46 and right<=133 and retreat<.2
            if style!='idle':
                assert hits>35 and misses==0
    assert not errors,errors
    print('PASS three horses, delayed taps, camera')

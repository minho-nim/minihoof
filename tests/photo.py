"""Check the broadcast views and sub-frame placing with deterministic clocks."""
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for motion in ('no-preference','reduce'):
        page=b.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,reduced_motion=motion)
        page.add_init_script("window.requestAnimationFrame=()=>0")
        page.route('https://race.test/**',lambda route:route.fulfill(path='index.html',content_type='text/html'))
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto('https://race.test/')
        ev=page.evaluate
        outcomes=set()
        for i in range(3):
            ev("""i=>{
              guest=i;startStage(-1);startStage(1)
              scores=Array(10).fill(3);marks=Array(10).fill(true)
              startStage(12)
              window.advanceRace=target=>{
                const r=ride
                while(r.time<target&&!r.done&&r.time<55){
                  if(guest!==1&&r.time>=0&&r.time-r.lastTap>.36&&Math.abs(beatOffset(r))<.06)raceTap()
                  updateRide(r,1/90)
                }
                rideScene(r.now)
              }
            }""",i)
            for sec in [-.5,4,8,12,18]:
                ev('advanceRace('+str(sec)+')')
                if motion=='no-preference':
                    page.screenshot(path=f'/tmp/broadcast-{i}-{sec}.png')
            assert ev('ride.done&&ride.winner===positions(ride)[0]')
            close=ev('positions(ride)[1].finish-positions(ride)[0].finish<=.25')
            outcomes.add(close)
            assert ev('ride.close')==close
            if close:
                if motion=='no-preference':
                    assert page.locator('#pathName').inner_text()=='결승 재생'
                    ev('rideScene(ride.photoSince+860)')
                    page.screenshot(path=f'/tmp/line-{i}.png')
                assert page.locator('#pathName').inner_text()=='사진 판정'
                ev('rideScene(ride.photoSince+2000)')
            else:
                assert ev('ride.ended')
            assert page.locator('.placing .mine').count()==1
            page.locator('#same').tap()
            assert ev('stage===-1&&job.trail.rank&&job.trail.distance===250')
        assert outcomes=={True,False}
        # Two runners cross during the same step. The later lane reaches the line first.
        assert ev("""()=>{
          startStage(1);scores=Array(10).fill(3);startStage(12)
          ride.time=15
          ride.field[0].x=249.88;ride.field[0].v=16
          ride.field[4].x=249.95;ride.field[4].v=16
          updateRide(ride,1/90)
          return ride.winner.i===4&&ride.photo[0].x<250&&Math.abs(ride.photo[4].x-250)<.0001
        }""")
        assert not errors,errors
        print('PASS close finish, replay, rematch',motion)
        page.close()

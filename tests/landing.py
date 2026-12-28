"""Exercise hoof contact, landing taps and the clear finishing straight."""
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
    page = browser.new_page(viewport={"width":390,"height":844}, has_touch=True, is_mobile=True)
    page.route("https://ride.test/**", lambda r:r.fulfill(path="index.html",content_type="text/html"))
    errors = []
    page.on("pageerror", lambda error:errors.append(str(error)))
    # Drive the game's simulation clock explicitly while using real touch events.
    page.add_init_script("window.requestAnimationFrame=()=>0")
    page.goto("https://ride.test/")
    ev = page.evaluate
    for i in range(3):
        data = ev("""i=>{
          guest=i;startStage(-1);startStage(1);route=complete
          scores=Array(10).fill(3);careTime=45;gait=assess()
          iron={profile:[0,0,0]};rim=[0,0,0]
          sole={deep:0,uneven:0}
          const normal=stride()
          iron.profile[0]=3;const loose=stride();iron.profile[0]=0
          sole.uneven=2;const crooked=stride()
          sole={deep:.1,uneven:0};startStage(12)
          const cautious=ride.tender&&gait===0
          sole=null;gait=assess()
          const runs=['skip','beat'].map(mode=>{
            startStage(12)
            const r=ride
            while(r.time<r.duration){
              const o=r.course.find(o=>!o.used)
              if(!r.air&&o&&o.kind!=='flowers'&&(o.at-r.x)/r.v<(o.tall?.48:.4)){
                press(7);if(r.hold!=null){r.hold=clock()-(o.tall?460:0);lift(7)}
              }
              if(mode==='beat'&&r.good&&r.air>0&&r.air<.09&&!r.tried){press(2);lift(2)}
              updateRide(r,1/90)
              if(r.duration-r.time<=5&&(!r.final||r.course.length))throw Error('blocked finish')
            }
            return [r.first30,r.trail.taps,r.trail.bestChain,r.v/r.speed]
          })
          return [normal.fit,loose.fit,normal.grace>crooked.grace,cautious,runs]
        }""",i)
        print(i,data,flush=True)
        assert data[:4]==[3,2,True,True]
        skip,beat=data[4]
        assert skip[1]==0 and beat[1]>=3 and beat[2]>=2 and beat[0]>skip[0]
        assert beat[3]>1.3
        ev("""()=>{
          startStage(12)
          window.frame=()=>{ride.now=clock();rideScene(ride.now)}
          window.jumpTo=sec=>{
            const r=ride
            r.course=[{kind:'log',at:r.x+24,w:12}]
            press(1);lift(1)
            while(r.air>sec)updateRide(r,1/90)
            frame()
          }
          jumpTo(.1)
        }""")
        tap=page.locator("#jump")
        assert tap.inner_text()=="지금 톡!"
        tap.tap()
        ev("while(ride.air)updateRide(ride,1/90);frame()")
        tap.tap()
        assert ev("ride.trail.taps===1&&ride.trail.jumps===1")
        ev("for(let j=0;j<70;j++)updateRide(ride,1/90);jumpTo(0)")
        tap.tap()
        assert ev("ride.trail.bestChain===2&&ride.trail.jumps===2")
        ev("for(let j=0;j<70;j++)updateRide(ride,1/90);jumpTo(.25)")
        tap.tap()
        ev("for(let j=0;j<50;j++)updateRide(ride,1/90);frame()")
        assert ev("ride.chain===0&&ride.trail.taps===2")
        ev("while(ride.time<27)updateRide(ride,1/90);frame()")
        assert tap.is_hidden()
        page.screenshot(path=f"/tmp/sprint-{i}.png")
        ev("while(ride.time<30)updateRide(ride,1/90);frame()")
        assert "최고 2연속" in page.locator(".homeSlip").inner_text()
    assert not errors,errors
    print("PASS landing, combo, recovery, straight")

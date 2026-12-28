"""Compare unattended and timed jumps, then verify actual key/touch input and reload."""
from playwright.sync_api import sync_playwright

def check(page):
    evaluate = page.evaluate
    page.goto("https://ride.test/")
    for horse in range(3):
        stats = evaluate("""i=>{
          guest=i;startStage(-1);startStage(1)
          scores=Array(10).fill(3);marks=Array(10).fill(true);gait=2
          const out=[]
          for(const control of ['none','timed','spam']){
           careTime=45;startStage(12)
           const r=ride
           while(r.time<r.duration){
            const o=r.course.find(o=>!o.used)
            if(!r.air&&o&&((control==='timed'&&o.kind!=='flowers'&&(o.at-r.x)/r.v<(o.long?.45:.4))||control==='spam')){
              r.pressed=7;r.hold=clock()-(o.long?460:20);lift(7)
            }
            updateRide(r,1/90)
           }
           returnHome(r)
           out.push({...r.trail,steps:requestFor(i).steps.length})
           book[i].visits-- // Hold the course seed constant for this comparison.
          }
          return out
        }""", horse)
        idle, clean, spam = stats
        print(horse, stats, flush=True)
        assert clean["picked"] == 7 and clean["bestChain"] >= 3
        assert idle["picked"] == 0
        assert len(idle["mudSites"]) == min(idle["mud"], 3)
        assert len(set(idle["rockSites"])) == min(idle["rock"], 3)
        assert clean["distance"] > idle["distance"]
        assert clean["clean"] > 0 and clean["wear"] < spam["wear"]
        assert clean["mud"] == clean["rock"] == clean["brook"] == 0
        assert idle["washed"] and idle["rock"] and idle["brook"]
        assert clean["steps"] < idle["steps"]
    evaluate("""()=>{guest=0;startStage(-1);startStage(1);scores=Array(10).fill(3);marks=Array(10).fill(true);careTime=75;startStage(12)}""")
    assert evaluate('ride.duration') == 50
    page.locator("#jump").tap()
    assert evaluate('ride.air>0')
    page.wait_for_function('ride.air===0')
    page.keyboard.down("Space")
    page.wait_for_timeout(490)
    page.keyboard.up("Space")
    assert evaluate("ride.span>1")
    page.locator("#holdRun").tap()
    page.wait_for_function("ride.paused")
    t = evaluate("ride.time")
    page.wait_for_timeout(200)
    assert t == evaluate("ride.time")
    page.locator("#resume").tap()
    page.wait_for_function("!ride.paused")
    evaluate("while(ride.time<ride.duration)updateRide(ride,1/90)")
    page.wait_for_selector("#same")
    snapshot = evaluate("book[guest]")
    print("50s",snapshot)
    assert snapshot["trail"]["wear"]>=60
    page.reload()
    page.locator(".primary").tap()
    page.wait_for_function("stage===-1")
    assert evaluate("job.trail")==snapshot["trail"]
    assert evaluate("route.includes(8)")
    assert evaluate("document.documentElement.scrollWidth<=innerWidth")
    assert evaluate("book[1].trail.distance!==undefined")
    page.locator("#garden").tap()
    page.locator('[data-flower="2"]').tap()
    page.wait_for_function("stage===-1&&book[guest].pin===2")
    assert evaluate('book[1].pin!==2')
    page.reload()
    page.locator(".primary").tap()
    page.wait_for_function("stage===-1")
    assert evaluate("book[0].pin===2")
    page.locator('[data-guest="1"]').tap()
    page.wait_for_function("guest===1")
    # Force a short visit to exercise both buttons on the same row.
    evaluate("book[guest].trail={wear:0,rock:0,mud:0,brook:0,bumps:0,distance:200};pickGuest(guest)")
    assert evaluate("document.querySelector('.extend').getBoundingClientRect().right<=document.querySelector('#garden').getBoundingClientRect().left")
    print("PASS reload, wear, input, pause, flowers, controls")

with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for width in [400,1400]:
        page=browser.new_page(viewport={"width":width,"height":850},has_touch=True,is_mobile=width<600)
        errors=[]
        page.on("pageerror",lambda error:errors.append(str(error)))
        page.route("https://ride.test/**",lambda route:route.fulfill(path="index.html",content_type="text/html"))
        page.set_default_timeout(10000)
        check(page)
        assert not errors,errors
        page.close()

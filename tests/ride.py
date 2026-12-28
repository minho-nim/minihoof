"""Compare unattended and timed jumps, then verify actual key/touch input and reload."""
from playwright.sync_api import sync_playwright
import json
from pathlib import Path

def compare_care(page):
    page.goto("https://ride.test/")
    for horse in range(3):
        results = page.evaluate("""i=>{
          guest=i;startStage(-1);startStage(1);route=complete;careTime=45
          return [4,9,0].map(n=>{
            scores=Array(10).fill(3);if(n)scores[n-1]=2
            gait=assess();startStage(12)
            const r=ride
            let peak=0,boost=0
            while(r.time<r.duration){
              const o=r.course.find(o=>!o.used)
              if(!r.air&&o&&o.kind!=='flowers'&&(o.at-r.x)/r.v<(o.tall?.45:.4)){
                r.pressed=7;r.hold=clock()-(o.tall?460:0);lift(7)
                if(!peak)peak=r.height
              }
              updateRide(r,1/90)
              if(r.trail.clean===1&&!boost)boost=r.boost
            }
            r.paused=true // Keep synthetic trials out of the next visit.
            return {stage:n,grace:r.grace,meters:r.first30,peak,boost,clean:r.trail.clean,hits:r.trail.bumps}
          })
        }""",horse)
        print(horse,results,flush=True)
        trimmed, fitted, best = results
        assert best["peak"] > trimmed["peak"]
        assert best["grace"] > trimmed["grace"]
        assert best["boost"] > fitted["boost"]
        assert best["meters"] > max(trimmed["meters"], fitted["meters"])
        assert best["hits"] == 0 and best["clean"] >= 8
    # At equal running speed, Bori can just clear the far edge with a level sole.
    assert page.evaluate("""()=>{
      guest=0;startStage(-1);startStage(1);route=complete;scores=Array(10).fill(3)
      return [2,3].map(stars=>{
        scores[3]=stars;gait=assess();startStage(12)
        const r=ride
        r.v=r.speed=60
        r.course=[{kind:'mud',w:23,at:60*.68}]
        r.pressed=7;r.hold=clock();lift(7)
        while(r.time<1)updateRide(r,1/90)
        r.paused=true
        return [r.trail.mud,r.trail.clean]
      })
    }""") == [[1,0],[0,1]]
    # Nightstar starts without shoe replacement. Trimming alone powers the kick.
    assert page.evaluate("""()=>{
      guest=2;route=[1,2,4,5];job.trail={fit:2}
      scores[3]=2;const normal=stride()
      scores[3]=3;const fresh=stride()
      return fresh.push>normal.push&&fresh.fit===2&&fresh.drive
    }""")


def check(page):
    evaluate = page.evaluate
    page.goto("https://ride.test/")
    version = json.loads(Path("version.json").read_text())["version"]
    assert page.locator(".release").inner_text() == "v" + version
    assert all("v" + version in Path(f).read_text() for f in ("README.md", "CHANGELOG.md"))
    assert evaluate("document.documentElement.scrollWidth<=innerWidth")
    page.screenshot(path=f"/tmp/minihoof-title-{page.viewport_size['width']}.png")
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
            if(!r.air&&o&&((control==='timed'&&o.kind!=='flowers'&&(o.at-r.x)/r.v<(o.tall?.45:.4))||control==='spam')){
              r.pressed=7;r.hold=clock()-(o.tall?460:20);lift(7)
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
    assert not page.locator("#garden, #picked, [data-flower]").count()
    print("PASS reload, wear, input, pause")

with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for width in [400,1400]:
        page=browser.new_page(viewport={"width":width,"height":850},has_touch=True,is_mobile=width<600)
        errors=[]
        page.on("pageerror",lambda error:errors.append(str(error)))
        page.route("https://ride.test/**",lambda route:route.fulfill(path="index.html",content_type="text/html"))
        page.set_default_timeout(10000)
        compare_care(page)
        check(page)
        assert not errors,errors
        page.close()

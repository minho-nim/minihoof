from playwright.sync_api import sync_playwright
import sys
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 t=b.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True)
 t.set_default_timeout(8500)
 errors=[]
 t.on('pageerror',lambda e:errors.append(str(e)))
 t.route('https://game.test/**',lambda r:r.fulfill(path='index.html',content_type='text/html'))
 t.goto('https://game.test/')
 ev=t.evaluate
 session=t.context.new_cdp_session(t)
 def touch(k,x=0,y=0):
  session.send('Input.dispatchTouchEvent',{'type':'touch'+k,'touchPoints':[] if k=='End' else [{'x':x*2.5,'y':32+y*2.5}]})
 def swipe(x,y,a,b):
  touch('Start',x,y);touch('Move',a,b);touch('End')
 def tap(x,y): t.touchscreen.tap(x*2.5,32+y*2.5)
 def shot(n):
  if n in ['sole','forge','forged','error',9,'result']: t.wait_for_timeout(100);t.screenshot(path='/tmp/iron'+str(guest)+str(run)+'-'+str(n)+'.png')
 def button(sel='#panel .primary'):
  t.locator(sel).tap();t.wait_for_timeout(120)
 def nxt():
  print(ev('[stage,done,score,moves,errors,lock>performance.now(),ac.state]'),flush=True)
  if not ev('done'):print(ev("[rail,polishing]"));shot('error')
  if ev("stage===2") and run==0:shot("end")
  assert ev("!document.getElementById('task')")
  assert ev('done');button('#again');t.wait_for_timeout(130);print(ev('[stage,done]'));shot(ev('stage'))

 if sys.argv[1]=='repair':
  guest=0;run=0
  button();button('.extend');button()
  ev('startStage(4)')
  for y in range(136,237,12):swipe(22,y,79,y)
  button('#keep')
  print('partial',ev('[score,rim,clean/total]'))
  assert ev('score===1&&rim[0]<rim[2]')
  button('#again')
  assert ev('stage===5&&sole.mask.some((v,i)=>v===1&&base.data[i*4]===sole.pixels[i*4])')
  ev('startStage(8)')
  button('.bench button:nth-child(1)')
  touch('Start',78,210);t.wait_for_timeout(1480);touch('End')
  print('small',ev('[iron.profile,rim,mismatch()]'))
  assert ev('iron.size===-1&&phase===1')
  while ev('mismatch()>9'):tap(*ev('anvilPoint(needWork())'))
  before=ev('iron.profile')
  button('#tryFit');assert ev('stage===9')
  swipe(78+ev('sx'),230+ev('sy'),78,230)
  assert ev('!done')
  button('.bench button')
  assert ev('stage===8&&phase===1') and before==ev('iron.profile')
  print('return',before)
  for i in range(3):
   for k in range(10):
    diff=ev('errorAt(%d)'%i)
    if abs(diff)<=1:break
    button('.bench button:nth-child(%d)'%(1 if diff>0 else 2))
    tap(*ev('anvilPoint(%d)'%i))
  assert ev('mismatch()<=1')
  button('#tryFit')
  swipe(78+ev('sx'),230+ev('sy'),78,230)
  assert ev('done&&score===3')
  ev('scores=Array(10).fill(3);scores[3]=1;startStage(10);finish()')
  assert ev('gait===0')
  button('.bench button');print('review',ev('[stage,gait,done,scores]'));assert ev('stage===4')
  for grade in [1,2,3]:
   ev('scores=Array(10).fill(3);scores[3]='+str(grade)+';startStage(10);finish()')
   assert ev('gait')==grade-1
   ev('startStage(12)')
   t.wait_for_timeout(380)
   assert ev('stage===12')
  print('PASS gait and repair')
  assert not errors,errors
  sys.exit(0)
 guest=int(sys.argv[1]);button()
 for run in range(4):
  button('[data-guest="'+str(guest)+'"]')
  t.wait_for_timeout(1400);shot('queue')
  print(ev('[job,route]'))
  assert ev('route.length>=3&&route.length<=5')
  button()
  care_begin=ev('performance.now()')
  shot(1)
  if run==0:button("#hint");shot("hint");button("#hint")
  if ev("rivulets.length"):
   for o in ev('rivulets'):swipe(o['x'],o['y'],o['x'],o['end']+10)
   if ev('done'):nxt()
  if ev("stage===1"):
   if ev("job.kind==='hard'"):
    for o in ev('crust'):
     touch('Start',o['x'],o['y']+5);t.wait_for_timeout(450);touch('End')
   for y in range(129,241,20):
    if guest==1:
     if y<=209:swipe(38+y-129,115,38+y-129,240)
    elif guest:
     if y>=149:swipe(15,y,142,y)
    else:
     touch('Start',25,y);touch('Move',132,y);touch('Move',25,y);touch('End')
   nxt()
  if ev("stage===2"):
   for i,(x,y,_) in enumerate(ev('issues')):
    if ev('hit[%d]'%i):continue
    direct=run==1 and i<2
    if not direct:
     tap(x,y)
     assert ev('active')==i
     assert ev('!document.querySelector("#tools")&&tip.hidden')
     shot('auto'+str(i))
    if i==0:
     for k in range(3):
      if ev('hit[0]'):break
      a,b,_=ev('issues[0]');swipe(a,b,a+31*ev("rockDir()"),b)
    if i==1:swipe(x,y-11,x,y+11)
    if i==2:
     if ev('wash.length'):
      for j,(a,b) in enumerate(ev('wash')):touch('Move' if j else 'Start',a,b)
      touch('End')
     else:tap(x,y)
    assert ev(f'hit[{i}]&&active===-1')
   nxt()
  if ev("stage===3"):
   for j,(x,y) in enumerate(ev('nails')):
    if ev('stub')==j:swipe(x,y,x,y-19)
    else:tap(x,y)
   shot('pull');swipe(78,224,78+[0,-20,20][guest],256);nxt()
  if ev("stage===4"):
   for o in ev('patches'):
    x,y=o['x'],o['y'];swipe(x,y-10,x,y+10)
   shot('firstlayer')
   if guest==1:
    for x in (48,60,96,108):swipe(x,120,x,239)
   else:
    for y in range(172 if guest else 136,245,12):swipe(25,y,135,y)
   shot('sole');print(ev('[clean/total,pink/total]'));button('#keep');nxt()
  if ev("stage===5"):
   for i,(x,y) in enumerate(ev('path')):touch('Move' if i else 'Start',x,y)
   touch('End');nxt()
  if ev("stage===6"):
   for i,(x,y) in enumerate(ev('clips')):
    thick=ev('thickWall.has(%d)'%i)
    if guest==1:touch('Move' if i else 'Start',x,y)
    else:tap(x,y)
    if thick:
     if guest==1:touch('End');touch('Start',x,y)
     else:tap(x,y)
   if guest==1:touch('End')
   nxt()
  if ev("stage===7"):
   if guest==1:
    for i,(x,y) in enumerate(ev('special.rim')):touch('Move' if i else 'Start',x,y+5)
    if ev("job.kind==='rim'"):
     t.wait_for_timeout(130);print('turn',ev('[polishing,rail]'))
     shot('polish')
     for x,y in reversed(ev('special.rim')):touch('Move',x,y+5)
    touch('End')
   else:
    for x,y in ev('zones'):
     if guest:swipe(x,y-13,x,y+13)
     else:swipe(x-13,y+7,x+13,y+7)
   nxt()
  if ev("stage===8"):
   touch('Start',78,210);t.wait_for_timeout(1390);touch('End');shot('forge')
   if ev('brief()'):
    i=ev('needWork()')
    x,y=ev('anvilPoint(needWork())')
    delta=ev('-2*errorAt(needWork())')
    swipe(x,y,x+(i-1)*delta,y+(delta if i==1 else 0))
    assert ev('Math.abs(errorAt(%d))<=1'%i)
   for i in range(3):
    for k in range(10):
     diff=ev('errorAt(%d)'%i)
     if abs(diff)<=1:break
     if not ev('brief()'):button('.bench button:nth-child(%d)'%(1 if diff>0 else 2))
     tap(*ev('anvilPoint(%d)'%i))
   print('iron',ev('[iron,rim,mismatch()]'))
   assert ev('mismatch()<=1')
   shot('forged');button('#tryFit')
  if ev("stage===9"):
   swipe(78+ev('sx'),230+ev('sy'),78,230)
   nxt()
  if ev("stage===10"):
   for j,(x,y) in enumerate(ev('nails.slice(0,nails.length/2).flatMap((a,i)=>[a,nails.at(-1-i)])')):
    tap(x,y)

    if ev('stub>=0&&nails[stub][0]==='+str(x)+'&&!hit[stub]'):tap(x,y)
    if j==0:shot('mate')
   for j,(x,y) in enumerate(ev('nails')):
    assert not ev('done')
    swipe(x,y,x,y-23)
   nxt()

  print('care seconds', (ev('performance.now()')-care_begin)/1000,flush=True)
  assert ev('stage===12')
  assert ev('ride.field.length===5&&ride.me.i===2')
  # Speed through the course using the same fixed simulation steps.
  ev('while(!ride.done)updateRide(ride,1/90)')
  t.wait_for_selector('#same')
  assert ev('book[guest].trail.distance===250&&book[guest].trail.seconds<17')
  button();t.wait_for_function('stage===11');shot('result')
  print(ev('[book[guest],document.querySelector("footer").innerText,route]'))
  assert ev('route.every(n=>scores[n-1]>0)&&document.querySelectorAll("[data-lesson]").length===route.length')
  button('[data-lesson="'+str(ev('route.at(-1)'))+'"]')
  assert ev('training&&stage===route.at(-1)')
  button('.leave');assert ev('stage===11')
  button('.upnext');assert ev('stage===-1') and ev('guest')!=guest
  t.reload();button()
 print('PASS',ev('book'))

 assert not errors,errors

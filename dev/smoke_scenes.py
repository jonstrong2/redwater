import asyncio,sys,shutil
from playwright.async_api import async_playwright
SRC=sys.argv[1];T='/tmp/smk';shutil.rmtree(T,ignore_errors=True);shutil.copytree(SRC,T)
p=T+'/index.html';s=open(p).read();a="/* the frame loop starts when bootRun finishes */";open(p,'w').write(s.replace(a,a+"\nwindow.__ev=(c)=>eval(c);"))
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
        pg=await b.new_page(viewport={'width':240,'height':420})
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto('file://'+p)
        for i in range(60):
            await pg.wait_for_timeout(1000)
            if await pg.evaluate("()=>!!(window.__ev&&__ev('BOOT&&BOOT.done'))"):break
        ev=lambda c:pg.evaluate("c=>__ev(c)",c)
        await ev("startGame('continue');1");await pg.wait_for_timeout(2000)
        runs=[("diner","devMission('erindiner');setTimeout(()=>{timeLock(23);misStart('erindiner');},600);1","[MIS.id,MIS.step,CINE.on,DIN.on,!!DIN.me,focus().map(Math.round)]"),
              ("park","devMission('erinpark');setTimeout(()=>misStart('erinpark'),600);1","[MIS.id,MIS.step,CINE.on,!!PK.me]"),
              ("bar","devMission('barscene');1","[MIS.id,MIS.step,CINE.on,BAR.inside,focus().map(Math.round)]"),
              ("protest+winter","devReset();protest(true);winter(true);1","[peds.filter(q=>q.pro).length,WIN.I.toFixed(2),winterSheltered()]")]
        for name,start,probe in runs:
            try:await ev(start)
            except Exception as e: errs.append(name+': '+str(e)[:150])
            await pg.wait_for_timeout(9000)
            try:print(name,await ev(probe))
            except Exception as e:print(name,'probe err',str(e)[:150])
        print('errors',len(errs));[print(' ',e[:220]) for e in errs[:10]]
        await b.close()
asyncio.run(main())

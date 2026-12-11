"""Redwater story harness. Usage: python3 run.py <build_dir> <out.json>
Copies the build, injects an eval hook, boots headless, and snapshots the story glue:
  1. for every prefix of the story chain: contact markers + which phone calls ring
  2. every dev-menu story jump: flags it sets + which mission is running
  3. every story mission passed via skip: flags it leaves behind
"""
import asyncio, json, shutil, sys, os
from playwright.async_api import async_playwright

SRC, OUT = sys.argv[1], sys.argv[2]
TMP = '/tmp/hbuild'
shutil.rmtree(TMP, ignore_errors=True); shutil.copytree(SRC, TMP)
p = TMP + '/index.html'; s = open(p).read()
a = "/* the frame loop starts when bootRun finishes */"
assert s.count(a) == 1
open(p, 'w').write(s.replace(a, a + "\nwindow.__ev=(c)=>eval(c);"))

FLAGS = ['intro','car','meet','drop','doubt','james','bar','spookQuiet','loyalty','yard','erinCalled','erinMeet','solv','arms','erinCalled2','erinMeet2','scenic']
DEVIDS = ['meet','drop','doubt','barmeet','loyalty','yardwork','erindiner','solvent','arms','erinpark','scenic','james','tow1']
PASS = ['drop','doubt','barmeet','loyalty','yardwork','erindiner','solvent','arms','erinpark','scenic','tow1']

GLUE = r"""(()=>{
 const FL=%s,res=[];const keep=phoneRing;let rang=[];
 phoneRing=function(c){rang.push(c.name+'|'+(c.desc||''));return true;};
 try{
 for(let k=0;k<=FL.length;k++){
   SAVE.story={};FL.slice(0,k).forEach(f=>SAVE.story[f]=1);
   MIS.id=null;MIS.step=null;CINE.on=false;stars=0;heat=0;phoneC=null;TALK.q=[];job=null;offer=null;
   CKM.key=null;CKM.dev=1;ckmTick(0.001);CKM.t=0;CKM.told=true;
   TLOCK.off=(19.2/24-0.3)*DAY_LEN-gameTime;tod=19.2/24;
   if(typeof JAMES!=='undefined')JAMES.ringT=0;for(const T of [typeof YWC!=='undefined'&&YWC,typeof ERC!=='undefined'&&ERC,typeof ERP!=='undefined'&&ERP])if(T)T.t=0;
   STORY.ringT=0.01;rang=[];
   for(let i=0;i<4;i++){phoneC=null;updateStory(0.05);}
   const c=contactsList().map(o=>o.ch+'@'+Math.round(o.x)+','+Math.round(o.z)+(o.glow===false?'-':o.glow?'*':''));
   res.push({k,after:FL[k-1]||'(none)',contacts:c,calls:[...new Set(rang)].sort(),ckm:ckmStage()});
 }}finally{phoneRing=keep;phoneC=null;}
 return res;})()"""

SYSCHK = r"""(()=>{const r={};const R=a=>a.map(v=>Math.round(v));
 BAR.inside=false;DIN.on=false;r.focus0=R(focus());r.shelter0=winterSheltered();
 BAR.inside=true;r.focusBar=R(focus());r.shelterBar=winterSheltered();BAR.inside=false;
 DIN.on=true;r.focusDin=R(focus());r.shelterDin=winterSheltered();DIN.on=false;
 let got=null;const ls=localStorage.setItem;const dv=STORY.dev;STORY.dev=false;
 localStorage.setItem=function(k,v){if(String(k).startsWith('redwater_save'))got=v;else ls.call(localStorage,k,v);};
 try{saveGame(true);}finally{localStorage.setItem=ls;STORY.dev=dv;}
 const d=JSON.parse(got);r.saveKeys=Object.keys(d).filter(k=>k!=='at'&&k!=='gameTime'&&k!=='play').sort();r.wi=JSON.stringify(d.wi);r.pr=JSON.stringify(d.pr);
 try{applySave(d);r.applyOk=true;}catch(e){r.applyOk=String(e);}
 return r;})()"""

async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
        pg = await b.new_page(viewport={'width':240,'height':420})
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('file://' + p)
        for i in range(60):
            await pg.wait_for_timeout(1000)
            if await pg.evaluate("()=>!!(window.__ev&&__ev('BOOT&&BOOT.done'))"): break
        ev = lambda c: pg.evaluate("c=>__ev(c)", c)
        await ev("startGame('continue');1"); await pg.wait_for_timeout(2500)
        out = {'glue': await ev(GLUE % json.dumps(FLAGS))}
        out['sys'] = await ev(SYSCHK)
        dev = {}
        for mid in DEVIDS:
            await ev("devMission(%s);1" % json.dumps(mid)); await pg.wait_for_timeout(1800)
            dev[mid] = await ev("({flags:Object.keys(SAVE.story||{}).filter(k=>SAVE.story[k]).sort(),off:Object.keys(SAVE.story||{}).filter(k=>!SAVE.story[k]).sort(),mis:MIS.id||null})")
        out['dev'] = dev
        ps = {}
        for mid in PASS:
            await ev("devMission(%s);1" % json.dumps(mid)); await pg.wait_for_timeout(1500)
            await ev("(()=>{if(!misOn()){if(MISSIONS[%s])misStart(%s);}return 1})()" % (json.dumps(mid), json.dumps(mid))); await pg.wait_for_timeout(900)
            before = await ev("Object.keys(SAVE.story||{}).filter(k=>SAVE.story[k]).sort()")
            await ev("devSkipMission();1"); await pg.wait_for_timeout(1500)
            after = await ev("Object.keys(SAVE.story||{}).filter(k=>SAVE.story[k]).sort()")
            ps[mid] = {'added': sorted(set(after) - set(before)), 'mis_after': await ev("MIS.id||null")}
        out['pass'] = ps
        out['errors'] = errs
        json.dump(out, open(OUT, 'w'), indent=1)
        print('done; errors:', len(errs)); [print(' ', e[:200]) for e in errs[:8]]
        await b.close()
asyncio.run(main())

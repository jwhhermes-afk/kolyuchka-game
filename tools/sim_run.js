const {chromium}=require('playwright');
const N=+process.argv[2]||30, SPREAD=+process.argv[3]||0.5, MUL=+process.argv[4]||1;
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:390,height:650}});
const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto(process.env.GAME||'file:///home/user/kolyuchka-game/index.html');await p.waitForTimeout(800);
const res=await p.evaluate(([N,SP,MUL])=>{
 const g=__game,c=document.getElementById('g');
 const tap=(x,y)=>{const r=c.getBoundingClientRect();c.dispatchEvent(new PointerEvent('pointerdown',{clientX:r.left+x/600*r.width,clientY:r.top+y/1000*r.height,bubbles:true}))};
 const out=[];
 for(let n=0;n<N;n++){g.mul=MUL;g.restart();let guard=0,won=false,shots=0,maxAct=0;
  while(guard++<20000){const sc=g.scene;maxAct=Math.max(maxAct,g.run.cur?g.run.cur.l:0);
   if(sc==='map'){const r=g.reachable();let q=r[Math.floor(Math.random()*r.length)];const hp=g.info.heroHp/g.info.heroMax;
     const pr=r.find(x=>x.type==='rest');if(pr&&hp<0.6)q=pr;const ps=r.find(x=>x.type==='shop');if(ps&&g.run.coins>=40&&Math.random()<0.6)q=ps;
     g.enter(q.l,q.i)}
   else if(sc==='reward'){const o=g.rw.opts;let i=o.findIndex(x=>x.t==='relic'&&x.k!=='glass'&&x.k!=='compass');if(i<0)i=o.findIndex(x=>x.t==='up');if(i<0)i=o.findIndex(x=>x.t==='ball');if(i<0)i=0;g.pick(i)}
   else if(sc==='shop'){for(let k=0;k<4;k++){const co=g.run.coins;if(co>=45)tap(25+2*190+85,350);else if(co>=40)tap(25+190+85,350);else if(co>=30)tap(25+85,350)}
     if(g.info.heroHp<g.info.heroMax-15&&g.run.coins>=25)tap(300,602);tap(300,912)}
   else if(sc==='rest'){const hp=g.info.heroHp/g.info.heroMax;tap(300,hp<0.7?615:755)}
   else if(sc==='room'){const rm=g.room;if(rm.opts.length){let i=0;const t=rm.type;
      if(t==='forge'){i=rm.opts.findIndex(o=>o.ok);}
      else if(t==='chest'){i=g.info.heroHp>25?0:(rm.opts[1].ok?1:-1)}
      else if(t==='trader'){i=rm.opts.findIndex(o=>o.ok);}
      else if(t==='altar'){i=g.info.heroHp/g.info.heroMax>0.7?(rm.opts[1].ok?1:0):-1}
      else if(t==='well'){i=-1}
      else{i=Math.floor(Math.random()*rm.opts.length);if(!rm.opts[i].ok)i=-1}
      if(i>=0)g.roomTap(i)}tap(300,925)}
   else if(sc==='victory'){won=true;break}
   else{ if(g.state==='aim'){const h=g.hand;const idx=Math.floor(Math.random()*h.length);const a=(Math.random()*2-1)*SP;shots++;g.fire(Math.sin(a),Math.cos(a),idx);let s=0;while(g.state!=='aim'&&g.state!=='win'&&g.state!=='lose'&&s++<6000)g.step(1)}
     else if(g.state==='lose'){break}
     else if(g.state==='win'){g.step(110);tap(300,598)}
     else g.step(5)}
  }
  out.push({won,fights:g.run.fights,shots,act:maxAct})}
 return out},[N,SPREAD,MUL]);
const w=res.filter(r=>r.won).length;const d={};res.forEach(r=>{const k=r.act+':'+Math.floor(r.fights/3)*3;d[k]=(d[k]||0)+1});
console.log('wins',w+'/'+N,'avg fights',(res.reduce((a,r)=>a+r.fights,0)/N).toFixed(1),'avg shots',(res.reduce((a,r)=>a+r.shots,0)/N).toFixed(0),'row reached',JSON.stringify([4,8,12,15].map(a=>res.filter(r=>r.act>=a).length)));
console.log(errs);await b.close()})()

// Run simulator: plays whole runs with a simple bot. Usage: node bot.js RUNS K [gamefile] [seed-ish label]
const { load } = require('./harness');
const RUNS = +process.argv[2] || 20, K = +process.argv[3] || 4, FILE = process.argv[4];
const g = load(FILE && FILE!=='-' ? FILE : undefined); const D = g.D;
if (process.argv[5]) D(require('fs').readFileSync(process.argv[5],'utf8'));
// LOCK=1 вместе с GIVE: бот получает только выданные реликвии, остальные (из наград, лавки, сундуков) не берутся. Так видна сила одной сборки.
if (process.env.LOCK) D(`window.__lock=${JSON.stringify((process.env.GIVE||'').split(',').filter(Boolean))};{const _a=addRelic;addRelic=function(k){if(window.__lock.indexOf(k)<0)return;return _a(k)}}`);
// лимит реликвий (RELMAX): когда новая не влезает, бот отдаёт ту свою, у которой меньше всего общих семейств с остальными, если у новой их больше; иначе отказывается
D(`window.__botSwap=function(){if(typeof swapDo!=='function')return;let g=0;while(run.swapQ&&run.swapQ.length&&g++<20){const q=run.swapQ[0],R=run.relics,cnt={};R.forEach(r=>(RTAG[r]||[]).forEach(t=>cnt[t]=(cnt[t]||0)+1));
 const val=(k,own)=>(RTAG[k]||[]).reduce((a,t)=>a+(cnt[t]||0)-(own?1:0),0);let wi=-1,wv=1e9;R.forEach((r,i)=>{const v=val(r,true)+Math.random()*0.5;if(v<wv){wv=v;wi=i}});
 if(wi>=0&&val(q.k,false)+Math.random()*0.5>wv)swapDo(wi);else swapNo()}}`);
D(`window.__snap=function(){return{pegs:(()=>{const c=pegs.map(p=>Object.assign({},p));c.forEach((p,i)=>{if(pegs[i].pair)p.pair=c[pegs.indexOf(pegs[i].pair)]});return c})(),obs:obs.map(o=>Object.assign({},o)),
 v:[ball,shot,crits,popped,booms,fuses,bolts,extraBalls,usedBreakfast,state,t,fly,stuck,banner,springKick,ghostLeft,cur,curK,heroHp,lastShot,sel,hand.slice(),fired,quillLeft,proj,hero,falls.slice(),pearlN],coins:run.coins,sh:typeof heroSh!=='undefined'?heroSh:0,stock:Object.assign({},run.stock)}}`);
D(`window.__rest=function(s){pegs=s.pegs;obs=s.obs;[ball,shot,crits,popped,booms,fuses,bolts,extraBalls,usedBreakfast,state,t,fly,stuck,banner,springKick,ghostLeft,cur,curK,heroHp,lastShot,sel,hand,fired,quillLeft,proj,hero,falls,pearlN]=s.v;run.coins=s.coins;run.stock=s.stock;if(typeof heroSh!=='undefined')heroSh=s.sh}`);
D(`window.__fly=function(ax,ay,idx){window.__game.fire(ax,ay,idx);let n=0;while(state==='fly'&&n<3000){if(window.__bj)window.__bj();update(1/60);n++}return shot}`);
// скачок молнии грозового ежа: когда шар уходит вниз, бот прыгает к самой густой кучке целых штырей выше шара (BOTJUMP=0 выключает)
if(process.env.BOTJUMP!=='0')D(`window.__bj=function(){if(!isStorm()||jumpLeft<=0||!ball||ball.parked||ball.wh||ball.y<H-170||ball.vy<=0)return;const L=pegs.filter(q=>!q.hit&&q.k!=='portal'&&!q.fall&&q.y<ball.y-30);if(!L.length)return;let best=null,bs=-1;for(const q of L){let c=0;for(const r of L)if((r.x-q.x)**2+(r.y-q.y)**2<80*80)c++;if(c>bs){bs=c;best=q}}stormJump(best.x,best.y)}`);
D(`window.__fwd=function(){let n=0;while(scene==='battle'&&state!=='aim'&&state!=='win'&&state!=='lose'&&n<20000){update(1/60);n++}if(state==='win'||state==='lose'){let m=0;while(m<10){update(1/60);m++}}return state}`);
const dt = 1 / 60;
// ECO: учёт монет по актам. E.a[акт].in/out[источник] += монеты. SPEND=thrifty: в лавке не скупает шары на остаток (как игрок, которому нечего брать).
let E = null; const C = () => D('run.coins'), A = () => D('run.act');
function eAdd(dir, cat, n) { if (!E || !n) return; const a = A(); const o = E.a[a] || (E.a[a] = { in: {}, out: {} }); o[dir][cat] = (o[dir][cat] || 0) + n; }
function eDelta(cat, c0) { const d = C() - c0; if (d > 0) eAdd('in', cat, d); else if (d < 0) eAdd('out', cat, -d); }
function pickAngle(idx) {
  if (K <= 1) { const a = (Math.random() * 2 - 1) * 1.45; return [Math.sin(a), Math.cos(a)]; }
  let best = null, bv = -1;
  for (let i = 0; i < K; i++) {
    const a = (Math.random() * 2 - 1) * 1.45, ax = Math.sin(a), ay = Math.cos(a);
    const s = D('__snap()'); const v = D(`__fly(${ax},${ay},${idx})`); D('__rest')(s);
    if (v > bv) { bv = v; best = [ax, ay]; }
  }
  return best;
}
// AIM=2: умный бот. Углы равномерно по сектору (K штук), пробует каждый шар в руке,
// особый шар берёт на элите, боссе, при малом здоровье или если он бьёт на 30% сильнее обычного.
function smartShot(hand, big) {
  const kinds = []; hand.forEach((k, j) => { if (!kinds.some(x => x[0] === k)) kinds.push([k, j]); });
  const res = {};
  for (const [k, j] of kinds) {
    let best = null, bv = -1;
    for (let i = 0; i < Math.max(2, K); i++) {
      const a = -1.45 + (i + Math.random()) / Math.max(2, K) * 2.9, ax = Math.sin(a), ay = Math.cos(a);
      const s = D('__snap()'); const v = D(`__fly(${ax},${ay},${j})`); D('__rest')(s);
      if (v > bv) { bv = v; best = [j, ax, ay]; }
    }
    res[k] = [bv, best];
  }
  const pl = res.plain ? res.plain[0] : 0;
  let pick = res.plain ? res.plain[1] : null, pv = res.plain ? pl : -1;
  for (const k in res) { if (k === 'plain') continue; const [v, b] = res[k];
    if ((big || v > pl * 1.3 || !res.plain) && v > pv) { pv = v; pick = b; } }
  return pick;
}
function battle(stats, kind) {
  let turns = 0, shots = [], fl = 0;
  while (true) {
    const st = D('state');
    if (st === 'win' || st === 'lose') break;
    if (st !== 'aim') { D('__fwd()'); continue; }
    turns++; if (turns > 60) { D('heroHp=0;state="lose"'); break; }
    // target: lowest hp alive
    D('{let b=-1,bh=1e9;foes.forEach((f,i)=>{if(!f.dead&&f.hp<bh){bh=f.hp;b=i}});if(b>=0)tgt=b}');
    const hand = D('hand.slice()'); let idx = 0;
    const big = kind === 'boss' || kind === 'elite', low = D('heroHp/HERO_MAX') < 0.35;
    if ((big || low) && hand.length > 1) { const pr = ['ghost', 'pearl', 'fire', 'zap', 'drill', 'heavy']; for (const k of pr) { const j = hand.indexOf(k); if (j >= 0) { idx = j; break } } }
    let ax, ay;
    if (process.env.AIM === '2') { [idx, ax, ay] = smartShot(hand, big || low); }
    else [ax, ay] = pickAngle(idx);
    const v = D(`__fly(${ax},${ay},${idx})`); shots.push(v); if (D('fly') > 15) fl++;
    D('__fwd()');
  }
  return { win: D('state') === 'win', turns, shots, fl };
}
function chooseNode(opts) {
  const hp = D('heroHp/HERO_MAX'), coins = D('run.coins');
  const w = opts.map(n => {
    const t = n.type;
    if (t === 'boss') return 1;
    if (t === 'rest') return hp < 0.55 ? 6 : 1;
    if (t === 'shop') return coins >= 60 ? 4 : coins >= 25 && hp < 0.6 ? 3 : 0.5;
    if (t === 'elite') return hp > 0.75 ? 3 : hp > 0.5 ? 1 : 0.2;
    if (t === 'fight') return hp > 0.4 ? 2 : 1;
    return 2.5; // rooms
  });
  let r = Math.random() * w.reduce((a, b) => a + b, 0); for (let i = 0; i < opts.length; i++) { r -= w[i]; if (r <= 0) return i } return 0;
}
function room() {
  const R = D('room'), opts = R.opts, hp = D('heroHp/HERO_MAX'), type = R.type;
  let pick = -1; const c0 = C();
  const en = opts.map(o => o.ok && (!o.mg || o.sim)); // перековку и отмычку бот не трогает; мини-игры событий играет через sim() (средний исход)
  if (type === 'forge') pick = en.indexOf(true);
  else if (type === 'chest') pick = en[1] ? 1 : 0;
  else if (type === 'trader') pick = en[0] ? 0 : en[2] ? 2 : -1;
  else if (type === 'altar') pick = hp > 0.7 && en[0] ? 0 : -1;
  else if (type === 'well') pick = -1;
  else { const c = []; for (let i = 0; i < opts.length; i++) if (en[i]) c.push(i); pick = hp > 0.45 ? c[Math.floor(Math.random() * Math.min(2, c.length))] : c[c.length - 1]; }
  if (pick >= 0 && pick !== undefined) D(opts[pick].sim ? `room.opts[${pick}].sim()` : `room.opts[${pick}].f()`);
  eDelta('room_' + type, c0);
  D("room=null;scene='map'");
}
function shop() {
  let guard = 0;
  if (E) E.shops[A()] = (E.shops[A()] || 0) + 1;
  let c0 = C();
  while (guard++ < 10 && D('heroHp<HERO_MAX-12&&run.coins>=HEAL_PRICE')) D('run.coins-=HEAL_PRICE;heroHp=Math.min(HERO_MAX,heroHp+HEAL_AMT)');
  eDelta('shop_heal', c0); c0 = C();
  if (D('shop.relic&&!shop.sold&&!RELICS[shop.relic].curse&&run.coins>=relPrice(shop.relic)')) D('run.coins-=relPrice(shop.relic);shop.sold=true;addRelic(shop.relic)');
  eDelta('shop_relic', c0); c0 = C();
  if (process.env.ARM) { while (guard++ < 20 && D('(run.sh||0)<ARCARRY&&run.coins>=armPrice()+20')) D('run.coins-=armPrice();run.sh=Math.min(ARCARRY,(run.sh||0)+5)'); c0 = C(); } // ARM=1: покупает броню
  if (process.env.SHOPX) { c0 = C(); D(process.env.SHOPX); eDelta('shop_new', c0); c0 = C(); }
  if (process.env.SPEND === 'thrifty') { if (D('run.coins>=110')) D("{const k=rnd(shopKs());run.coins-=PRICE[k];run.stock[k]++}"); }
  else while (guard++ < 20 && D('run.coins>=70')) D("{const k=rnd(shopKs());run.coins-=PRICE[k];run.stock[k]++}");
  eDelta('shop_ball', c0);
  D("scene='map';shop=null");
}
function reward() {
  const r0 = C();
  if (process.env.SMART && D('typeof rerollReward==="function"') && D('rw.el') && !D('rw.rr') && D('run.coins>=rrPrice()+50')) { // сильный игрок перебрасывает реликвии сильного врага, если ни одна не в его семьи
    const held = D('run.relics.slice()'), RT = D('RTAG'), tg = {}; held.forEach(r => (RT[r] || []).forEach(x => tg[x] = 1));
    const ks = D('rw.opts.map(o=>o.k||"")'); if (held.length >= 2 && !ks.some(k => (RT[k] || []).some(x => tg[x]))) D('rerollReward()'); }
  const o = D('rw.opts.map(o=>o.t+":"+(o.k||"")+":"+(o.t==="relic"?(RELICS[o.k].curse?1:0):0))');
  let i = o.findIndex(s => s.startsWith('relic') && s.endsWith(':0'));
  if (process.env.SMART) { // игрок, который собирает связки: берёт реликвию с максимумом общих семейств, проклятые тоже если связка
    const held = D('run.relics.slice()'), tg = {}; held.forEach(r => (D('RTAG')[r] || []).forEach(x => tg[x] = (tg[x] || 0) + 1));
    let best = -1, bs = -1; o.forEach((s, j) => { if (!s.startsWith('relic')) return; const k = s.split(':')[1], cur = s.endsWith(':1');
      const sc = (D('RTAG')[k] || []).reduce((a, x) => a + (tg[x] || 0) * 2, 0) + (cur ? -1 : 1) + Math.random(); if (sc > bs) { bs = sc; best = j } });
    if (best >= 0) i = best; }
  if (process.env.ARM && !(i >= 0 && o[i].startsWith('relic'))) { const j = o.findIndex(s => s.startsWith('armor')); if (j >= 0) i = j; } // ARM=1: игрок берёт броню в наградах
  if (i < 0) i = o.findIndex(s => s.startsWith('up'));
  if (i < 0) i = o.findIndex(s => s.startsWith('ball'));
  if (process.env.COINPICK && !o[i < 0 ? 0 : i]?.startsWith('relic')) { const j = o.findIndex(s => s.startsWith('coin')); if (j >= 0 && Math.random() < +process.env.COINPICK) i = j; }
  if (i < 0) i = 0;
  if (E) { const j = o.findIndex(s => s.startsWith('coin')); if (j >= 0) E.coinOff[A()] = (E.coinOff[A()] || 0) + 1; }
  eDelta('reroll', r0); if (E && D('run.pendAct')) E.endC[A()] = C(); const r1 = C(), isCoin = (o[i] || '').startsWith('coin');
  D(`pickReward(${i})`);
  eDelta(isCoin ? 'pick15' : 'relic_mole', r1);
}
// сумка, ступень и семечки в копилке берутся из окружения: BAG=b_fire STEP=2 SEEDS=999 node bot.js ...
// HERO=storm: грозовой ёж (85 здоровья, заряд, шар «Молния», свои семечки META.sseeds и свои открытия)
const BAG = process.env.BAG || 'base', STEP = +(process.env.STEP || 0), HERO = process.env.HERO || 'fire';
// CAREER=1: забеги подряд одного игрока, семечки копятся (как в игре: bankRun)
let SEEDS = +(process.env.SEEDS || 0);
const INF = +(process.env.INF || 0);
const SNAPS = process.env.SNAPIN ? require('fs').readFileSync(process.env.SNAPIN, 'utf8').split('\n').filter(Boolean).map(JSON.parse).filter(o => o.act === +(process.env.SNAPACT || 1)).map(o => o.s) : [];
const out = [];
for (let r = 0; r < RUNS; r++) {
  D(`META.hero='${HERO}';META.seeds=${SEEDS};META.sseeds=${SEEDS};newRun({bag:'${BAG}',step:${STEP}})`);
  // SNAPIN=файл SNAPACT=1: забег начинается не с леса, а с сохранения на входе в акт (снимки пишет SNAPOUT=файл)
  if (SNAPS.length) { const sv = SNAPS[Math.floor(Math.random() * SNAPS.length)]; D(`localStorage.setItem('kol_save',${JSON.stringify(sv)});loadRun()`); }
  const saved = {};
  let given = 0;
  if (process.env.GIVE && !process.env.GIVEGAP) for (const k of process.env.GIVE.split(',')) D(`addRelic('${k}')`);
  const log = { fights: [], end: null };
  if (process.env.ECO) { E = { a: {}, endC: {}, shops: {}, coinOff: {}, start: C() }; log.eco = E; }

  let steps = 0;
  // INF=N: после победы над боссом акта 3 бот выбирает «бесконечный режим» и идёт ещё до N кругов (log.lap, log.infFights)
  while (steps++ < 400 * (1 + INF)) {
    D('__botSwap()');
    const sc = D('scene');
    if (sc === 'victory') { if (INF && D('run.lap||0') < INF) { D('goInf()'); continue; } log.end = 'victory'; break; }
    if (sc === 'map') {
      if (process.env.SNAPOUT && D('run.cur===null&&run.act>=1') && !saved[D('run.act')]) { const a = D('run.act'); saved[a] = 1; D('saveRun()'); require('fs').appendFileSync(process.env.SNAPOUT, JSON.stringify({ act: a, s: D("localStorage.getItem('kol_save')") }) + '\n'); }
      if (process.env.GIVEGAP && process.env.GIVE) { const L = process.env.GIVE.split(','); const g = +process.env.GIVEGAP, f = D('run.fights'); while (given < L.length && f >= g * (given + 1)) { D(`addRelic('${L[given]}')`); given++; } }
      const ns = D('reachable().map(n=>({type:n.type,l:n.l}))');
      if (!ns.length) { log.end = 'stuck'; break; }
      const i = chooseNode(ns); const act = D('run.act'), hp0 = D('heroHp'), type = ns[i].type, l = ns[i].l;
      D(`enterNode(reachable()[${i}])`);
      const sc2 = D('scene');
      if (sc2 === 'battle') {
        const names = D('foes.map(f=>f.def.name)'), fhp = D('foes.reduce((a,f)=>a+f.max,0)');
        const bc0 = C();
        const res = battle(log, type);
        if (E) { const w = res.win ? D('rewardCoins') : 0; eAdd('in', 'win_' + type, w); eDelta('pegs', bc0 + w); }
        log.fights.push({ act, l, type, names, fhp, hp0, hp1: D('heroHp'), max: D('HERO_MAX'), up: D('run.up.plain||0'), med: res.shots.slice().sort((a,b)=>a-b)[Math.floor(res.shots.length/2)], mx: Math.max(0,...res.shots), fl: res.fl, turns: res.turns, avg: res.shots.reduce((a, b) => a + b, 0) / res.shots.length, win: res.win });
        if (!res.win) { log.end = 'dead'; log.at = { act, l, type, names }; break; }
        D('battleEnd()');
      } else if (sc2 === 'shop') shop();
      else if (sc2 === 'rest') { if (D('heroHp<HERO_MAX*0.7')) D('heroHp=Math.min(HERO_MAX,heroHp+restAmt())'); else D('HERO_MAX+=8;heroHp+=8'); D("scene='map'"); }
      else if (sc2 === 'room') room();
      else if (sc2 === 'bonus') { const c0 = C(); D('bonusSim()'); eDelta('bonus', c0); } // доска удачи: 3 случайные лунки
    } else if (sc === 'reward') reward();
    else if (sc === 'act') { D("actI=null;scene='map'"); }
    else if (sc === 'battle') { D('battleEnd()'); }
    else { log.end = 'scene:' + sc; break; }
  }
  log.lap = D('run.lap||0'); log.infFights = D('run.inf?run.fights-run.infF:0');
  if (E) { E.endC[A()] = C(); E.lastAct = A(); }
  log.hero = D('run.hero'); log.relics = D('run.relics.slice()'); log.sb = D('(run.fights||0)+2*(run.el||0)+4*(run.bs||0)'); log.seeds0 = SEEDS; if (process.env.CAREER) { D('run.banked=0;run.tut=0'); D(`bankRun(${log.end === 'victory'})`); SEEDS = D('SD()'); } log.hpEnd = D('heroHp'); log.maxHp = D('HERO_MAX'); log.up = D('Object.assign({},run.up)'); log.coins = D('run.coins');
  out.push(log);
  process.stderr.write('.');
}
console.log(JSON.stringify(out));

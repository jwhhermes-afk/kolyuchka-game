// Проверка сборок без целого забега: сколько урона за бросок даёт набор реликвий с выбранным шаром в каждом акте.
// Запуск: node builds.js builds.txt 30 4 > out.json
//   builds.txt: по строке на сборку «имя | реликвии через запятую | шар | сумка | монеты», пустые поля можно пропускать.
//   30 — сколько досок на сборку и акт (по 3 броска на доску), 4 — прицел (лучший из 4 случайных бросков).
//   HERO=storm — грозовой ёж (по умолчанию огненный).
//   ACTS=0,1,2 — какие акты (по умолчанию все), TYPE=fight|elite|boss — какой бой (доска босса другая).
// Печатает JSON: для каждой сборки и акта средний, медианный, 90-й и наибольший урон за бросок, лечение и потерю здоровья за бросок,
// самый долгий полёт (если шар летит дольше 15 с, это похоже на бесконечную петлю) и ошибки игры.
const { load } = require('./harness');
const fs = require('fs');
const [, , FILE, NB, KA] = process.argv;
const N = +NB || 30, K = +KA || 4, SHOTS = 3;
const ACTL = (process.env.ACTS || '0,1,2').split(',').map(Number), TYPE = process.env.TYPE || 'fight';
const g = load(process.env.GF); const D = g.D;
D(`window.__snap=function(){return{pegs:(()=>{const c=pegs.map(p=>Object.assign({},p));c.forEach((p,i)=>{if(pegs[i].pair)p.pair=c[pegs.indexOf(pegs[i].pair)]});return c})(),obs:obs.map(o=>Object.assign({},o)),
 v:[ball,shot,crits,popped,booms,fuses,bolts,extraBalls,usedBreakfast,state,t,fly,stuck,banner,springKick,ghostLeft,cur,curK,heroHp,lastShot,sel,hand.slice(),fired,quillLeft,proj,hero,falls.slice(),pearlN],coins:run.coins,stock:Object.assign({},run.stock)}}`);
D(`window.__rest=function(s){pegs=s.pegs;obs=s.obs;[ball,shot,crits,popped,booms,fuses,bolts,extraBalls,usedBreakfast,state,t,fly,stuck,banner,springKick,ghostLeft,cur,curK,heroHp,lastShot,sel,hand,fired,quillLeft,proj,hero,falls,pearlN]=s.v;run.coins=s.coins;run.stock=s.stock}`);
D(`window.__fly=function(ax,ay,idx){window.__game.fire(ax,ay,idx);let n=0;const dt=${+(process.env.DT||30)};while(state==='fly'&&n<20*dt+60){update(1/dt);n++}return shot}`);
const builds = fs.readFileSync(FILE, 'utf8').split('\n').map(s => s.trim()).filter(s => s && !s.startsWith('#')).map(s => {
  const [name, rel, ball, bag, coins] = s.split('|').map(x => (x || '').trim());
  return { name, rel: rel ? rel.split(',').map(x => x.trim()).filter(Boolean) : [], ball: ball || 'plain', bag: bag || 'base', coins: +(coins || 60) };
});
const q = (a, p) => { const s = a.slice().sort((x, y) => x - y); return s[Math.min(s.length - 1, Math.floor(p * s.length))] };
const mean = a => a.reduce((x, y) => x + y, 0) / (a.length || 1);
const out = [];
for (const b of builds) for (const act of ACTL) {
  const dm = [], heal = [], flyT = [], pop = [], err = [];
  for (let r = 0; r < N; r++) {
    try {
      D(`META.hero='${process.env.HERO||'fire'}';META.seeds=999;META.sseeds=999;newRun({bag:'${b.bag}'});run.act=${act};run.map=makeMap(${act});run.coins=${b.coins};`);
      for (const k of b.rel) D(`addRelic('${k}')`);
      D(`run.stock.${b.ball === 'plain' ? 'fire' : b.ball}+=20;startBattle(makeEnc(${act},8,'${TYPE}',15));heroHp=HERO_MAX`);
      for (let s = 0; s < SHOTS; s++) {
        const idx = Math.max(0, D(`hand.indexOf('${b.ball}')`));
        let best = null, bv = -1;
        for (let i = 0; i < K; i++) {
          const a = (Math.random() * 2 - 1) * 1.45, ax = Math.sin(a), ay = Math.cos(a);
          const sn = D('__snap()'); const v = D(`__fly(${ax},${ay},${idx})`); D('__rest')(sn);
          if (v > bv) { bv = v; best = [ax, ay]; }
        }
        const h0 = D('heroHp'), c0 = D('run.coins');
        const v = D(`__fly(${best[0]},${best[1]},${idx})`);
        dm.push(v); heal.push(D('heroHp') - h0); flyT.push(D('fly')); pop.push(D('popped'));
        D(`heroHp=HERO_MAX;run.coins=${b.coins};state='aim';shot=0;crits=0;popped=0;ball=null;fuses=[];falls=[];dealHand()`);
      }
    } catch (e) { err.push(String(e.message || e).slice(0, 120)); }
  }
  out.push({ name: b.name, rel: b.rel, ball: b.ball, bag: b.bag, act, n: dm.length, mean: +mean(dm).toFixed(1), med: q(dm, 0.5), p90: q(dm, 0.9), max: Math.max(...dm), heal: +mean(heal).toFixed(2), pegs: +mean(pop).toFixed(1), flyMax: +Math.max(...flyT).toFixed(1), long: flyT.filter(x => x > 15).length, err: err.slice(0, 3), errN: err.length });
  process.stderr.write('.');
}
console.log(JSON.stringify(out));

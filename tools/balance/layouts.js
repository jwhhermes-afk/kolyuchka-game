const { load } = require('./harness');const g=load(process.env.GF);const D=g.D;
D(`window.__fly=function(ax,ay,idx){window.__game.fire(ax,ay,idx);let n=0;while(state==='fly'&&n<3000){update(1/60);n++}const s=shot;state='aim';return [s,popped]}`);
const kinds=process.argv[3]?process.argv[3].split(','):D("['grid','scatter','rings','waves','tree','columns'].concat(SHAPES2)");
const N=+process.argv[2]||60;const out=[];
for(const k of kinds){const s1=[],s3=[],pc=[];
 for(let r=0;r<N;r++){D('newRun()');D(`forceKind='${k}'`);D('enterNode(reachable()[0])');
  pc.push(D('pegs.length'));let tot=0;for(let i=0;i<3;i++){const a=(Math.random()*2-1)*1.45;const [s]=D(`__fly(${Math.sin(a)},${Math.cos(a)},0)`);if(i==0)s1.push(s);tot+=s;D('pegs=pegs.filter(p=>!p.hit);if(pegs.length<30){const B=makeBoard();pegs=B.pegs;obs=B.obs}moveCrits();shot=0;crits=0')}s3.push(tot/3)}
 const m=a=>a.reduce((x,y)=>x+y,0)/a.length;
 out.push([k,m(pc).toFixed(0),m(s1).toFixed(1),m(s3).toFixed(1)]);}
out.sort((a,b)=>b[3]-a[3]);console.log('kind pegs first avg3');for(const o of out)console.log(o.join('\t'));

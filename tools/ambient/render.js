// Запись фонового эмбиента актов в wav без браузера: берёт loopAmb из index.html (метки /*AMBLOOP*/).
// Нужен пакет node-web-audio-api (npm install node-web-audio-api; на Ubuntu ещё libpipewire-0.3-0).
// Запуск: node tools/ambient/render.js index.html АКТ(0|1|2) СЕКУНДЫ out.wav
const w=require('node-web-audio-api');const fs=require('fs');
const [src,kind,sec,out]=process.argv.slice(2);let code=fs.readFileSync(src,'utf8');
const m=code.match(/\/\*AMBLOOP\*\/([\s\S]*?)\/\*AMBLOOP_END\*\//);if(m)code=m[1];
const loopAmb=new Function(code+';return loopAmb')();
(async()=>{const S=+sec,sr=44100,a=new w.OfflineAudioContext(2,S*sr,sr);const g=a.createGain();g.gain.setValueAtTime(0.0001,0);g.gain.linearRampToValueAtTime(1,3);g.gain.setValueAtTime(1,S-3);g.gain.linearRampToValueAtTime(0.0001,S);g.connect(a.destination);
const L=loopAmb(a,g,+kind);L.sched(S+1);const b=await a.startRendering();
const n=b.length,L0=b.getChannelData(0),R0=b.getChannelData(1),buf=Buffer.alloc(44+n*4);
buf.write('RIFF',0);buf.writeUInt32LE(36+n*4,4);buf.write('WAVEfmt ',8);buf.writeUInt32LE(16,16);buf.writeUInt16LE(1,20);buf.writeUInt16LE(2,22);buf.writeUInt32LE(sr,24);buf.writeUInt32LE(sr*4,28);buf.writeUInt16LE(4,32);buf.writeUInt16LE(16,34);buf.write('data',36);buf.writeUInt32LE(n*4,40);
let pk=0;for(let i=0;i<n;i++){pk=Math.max(pk,Math.abs(L0[i]),Math.abs(R0[i]));buf.writeInt16LE(Math.max(-32767,Math.min(32767,L0[i]*32767|0)),44+i*4);buf.writeInt16LE(Math.max(-32767,Math.min(32767,R0[i]*32767|0)),46+i*4)}
fs.writeFileSync(out,buf);console.log('peak',pk.toFixed(3));process.exit(0)})();

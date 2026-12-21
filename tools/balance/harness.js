// Headless harness: loads the game's main script with DOM/canvas stubs; exposes D(expr) = eval inside game scope.
const vm = require('vm');
const fs = require('fs');
function mk() {
  const f = function () { return P; };
  const P = new Proxy(f, {
    get(t, p) {
      if (p === Symbol.toPrimitive) return () => 0;
      if (p === 'width' || p === 'height' || p === 'naturalWidth') return 100;
      if (p === 'then') return undefined;
      return P;
    },
    set() { return true; },
    apply() { return P; },
    construct() { return P; }
  });
  return P;
}
const S = mk();
function load(file) {
  const src = fs.readFileSync(file || __dirname + '/../../index.html', 'utf8');
  const code = /<\/script>/.test(src) ? src.split('<script>')[2].split('</script>')[0] : src;
  const ctxStub = new Proxy({}, { get(t, p) { if (p in t) return t[p]; if (p === 'measureText') return () => ({ width: 50 }); if (p === 'getImageData') return (x, y, w, h) => ({ data: new Uint8ClampedArray(Math.max(4, (w | 0) * (h | 0) * 4)), width: w, height: h }); return typeof p === 'string' ? (S) : undefined; }, set(t, p, v) { t[p] = v; return true; } });
  const canvas = () => ({ getContext: () => ctxStub, style: {}, width: 600, height: 1000, addEventListener() { }, setPointerCapture() { }, getBoundingClientRect: () => ({ left: 0, top: 0, width: 600, height: 1000 }), toDataURL: () => '', remove() { }, appendChild() { }, removeChild() { } });
  class Img { constructor() { this.complete = false; this.naturalWidth = 0; this.width = 0; this.height = 0; } set src(v) { } addEventListener() { } }
  class Aud { constructor() { this.paused = true; this.volume = 1; } play() { return Promise.resolve(); } pause() { } addEventListener() { } }
  const store = {};
  const sandbox = {
    console, Math, JSON, Date, performance, setTimeout, clearTimeout, setInterval, clearInterval, Promise,
    Image: Img, Audio: Aud, innerWidth: 600, innerHeight: 1000, devicePixelRatio: 1,
    navigator: { vibrate: null }, location: { hostname: 'x', href: '' },
    localStorage: { getItem: k => store[k] ?? null, setItem: (k, v) => { store[k] = String(v) }, removeItem: k => { delete store[k] } },
    document: { getElementById: () => canvas(), createElement: () => canvas(), addEventListener() { }, fonts: { load: () => Promise.resolve() }, hidden: false, body: { appendChild() { } } },
    requestAnimationFrame: () => 0, addEventListener() { }, fetch: () => Promise.reject(new Error('no')),
    Path2D: function () { return S }, Uint8ClampedArray, Float32Array, Array, Object, Number, String, Symbol, Map, Set, Error
  };
  sandbox.CanvasRenderingContext2D=function(){};sandbox.CanvasRenderingContext2D.prototype={font:""};sandbox.window = sandbox; sandbox.globalThis = sandbox; sandbox.self = sandbox;
  vm.createContext(sandbox);
  vm.runInContext(code, sandbox, { filename: 'game.js' });
  const vmD = s => { try { return vm.runInContext("__dbg(" + JSON.stringify(s) + ")", sandbox, { timeout: +(process.env.DTIMEOUT||0) || undefined }); } catch (e) { if (/timed out/.test(e.message)) { console.error("HANG in: " + s); process.exit(3); } throw e; } };
  return { D: process.env.DTIMEOUT ? vmD : (s => sandbox.__dbg(s)), sb: sandbox };
}
module.exports = { load };

/* Кэш игры: онлайн берём свежую версию, без сети показываем последнюю скачанную */
var C='kol-v1';
self.addEventListener('install',function(e){self.skipWaiting();e.waitUntil(caches.open(C).then(function(c){return c.add('./')}).catch(function(){}))});
self.addEventListener('activate',function(e){e.waitUntil(self.clients.claim())});
self.addEventListener('fetch',function(e){var r=e.request;if(r.method!=='GET'||r.url.indexOf(self.location.origin)!==0||r.url.indexOf('version.json')>=0)return;
e.respondWith(new Promise(function(ok){var done=false;
function cached(){return caches.open(C).then(function(c){return c.match(r,{ignoreSearch:true}).then(function(m){return m||(r.mode==='navigate'?c.match('./'):null)})})}
var t=setTimeout(function(){cached().then(function(m){if(m&&!done){done=true;ok(m)}})},4000);
fetch(r).then(function(res){clearTimeout(t);if(res&&res.ok){var cp=res.clone();caches.open(C).then(function(c){c.put(r.mode==='navigate'?'./':r,cp)})}if(!done){done=true;ok(res)}}).catch(function(){clearTimeout(t);cached().then(function(m){if(!done){done=true;ok(m||Response.error())}})})}))});

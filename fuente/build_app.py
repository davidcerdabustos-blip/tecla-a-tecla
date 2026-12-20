# Genera la app para celular (PWA) en ./app a partir de index.html.
# Uso: python3 build_app.py   (vuelve a ejecutarlo cada vez que cambie index.html)
import os, json, re, time
D = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(D, "app")
os.makedirs(os.path.join(OUT, "icons"), exist_ok=True)
src = open(os.path.join(D, "index.html"), encoding="utf8").read()
VERSION = time.strftime("%Y%m%d%H%M%S")

HEAD = """<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#a8102c">
<meta name="description" content="Aprende piano por niveles con tu teclado de verdad.">
<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" href="icons/icon-192.png">
<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="Tecla a Tecla">
<style>body{margin:0}img{max-width:100%}:root{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}html{-webkit-tap-highlight-color:transparent}</style>
</head>
<body>
"""

MOBILE = r"""
<style>
/* Ajustes para celular */
body{overscroll-behavior:none}
#game{touch-action:manipulation}
.app-banner{display:flex;gap:10px 14px;align-items:center;flex-wrap:wrap;background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:10px 14px;font-size:14px}
.app-banner p{margin:0;flex:1;min-width:200px}
.rotate-tip{position:absolute;left:50%;top:58%;animation:tipout .6s ease 5s forwards;transform:translateX(-50%);z-index:5;display:none;flex-direction:column;align-items:center;gap:8px;text-align:center;font-size:15px;max-width:260px;background:rgba(5,6,12,.8);border-radius:14px;padding:14px 16px;pointer-events:none}
.rotate-tip svg{width:44px;height:44px}
@keyframes tipout{to{opacity:0}}
@media (orientation:portrait) and (max-width:700px){ .rotate-tip{display:flex} .gtitle{order:10;flex-basis:100%} .gstats{flex:1;justify-content:center} }
@media (max-height:520px) and (orientation:landscape){
  .gbar{padding-block:4px 4px}
  .gtitle span{display:none}
  .gtitle strong{font-size:16px}
  .gstats b{font-size:16px}
  .gbtn{padding:4px 12px}
  .stage{min-height:90px}
  .kb{height:34vh}
  /* En partitura el pentagrama necesita más alto: teclado más bajo y sin la línea de ayuda */
  #game.staffview .kb{height:27vh}
  #game.staffview .ghint{display:none}
  .ghint{min-height:0;padding-block:3px;font-size:12px}
  .gmsg{font-size:56px;top:18%}
  .gover .panel{max-height:92vh}
}
</style>
<script>
(() => {
  // Servicio para funcionar sin internet
  if ("serviceWorker" in navigator && location.protocol === "https:") {
    window.addEventListener("load", () => navigator.serviceWorker.register("sw.js").catch(()=>{}));
  }
  const isIOS = /iPad|iPhone|iPod/.test(navigator.userAgent) || (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);
  const standalone = matchMedia("(display-mode: standalone)").matches || navigator.standalone === true;

  // Aviso de instalación
  const home = document.getElementById("home");
  const banner = document.createElement("div");
  banner.className = "app-banner"; banner.hidden = true;
  banner.innerHTML = '<p id="installText"></p><button class="btn primary small" id="installBtn" hidden>Instalar</button><button class="btn ghost small" id="installClose">Ahora no</button>';
  home.prepend(banner);
  let deferred = null;
  const closed = (()=>{ try{ return localStorage.getItem("tat.installClosed")==="1"; }catch(e){ return false; } })();
  window.addEventListener("beforeinstallprompt", e => {
    e.preventDefault(); deferred = e; if (closed || standalone) return;
    document.getElementById("installText").textContent = "Instala Tecla a Tecla en tu celular: queda con su ícono, a pantalla completa y funciona sin internet.";
    document.getElementById("installBtn").hidden = false; banner.hidden = false;
  });
  if (isIOS && !standalone && !closed) {
    document.getElementById("installText").textContent = "Para instalarla en tu iPhone: toca Compartir y luego «Agregar a pantalla de inicio».";
    banner.hidden = false;
  }
  document.getElementById("installBtn").addEventListener("click", async () => {
    if (!deferred) return; deferred.prompt(); await deferred.userChoice.catch(()=>{}); deferred = null; banner.hidden = true;
  });
  document.getElementById("installClose").addEventListener("click", () => { banner.hidden = true; try{ localStorage.setItem("tat.installClosed","1"); }catch(e){} });
  window.addEventListener("appinstalled", () => { banner.hidden = true; });

  // En iPhone no existe MIDI por USB en el navegador
  if (!navigator.requestMIDIAccess) {
    const st = document.getElementById("midiStatus"), b = document.getElementById("midiBtn");
    if (st) st.textContent = isIOS ? "El iPhone no permite USB MIDI en apps web. Usa el micrófono." : "Este navegador no tiene MIDI. Usa Chrome.";
    if (b) b.disabled = true;
  }

  // Aviso para girar el celular
  const stage = document.getElementById("stage");
  if (stage) {
    const tip = document.createElement("div"); tip.className = "rotate-tip";
    tip.innerHTML = '<svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" aria-hidden="true"><rect x="14" y="6" width="20" height="36" rx="4"/><path d="M40 30a14 14 0 0 1-10 10M36 38l-6 2 2-6"/></svg>Gira el celular: el teclado se ve más grande en horizontal.';
    stage.appendChild(tip);
  }

  // Pantalla encendida y horizontal mientras juegas
  const game = document.getElementById("game"); let lock = null;
  new MutationObserver(async () => {
    if (!game.hidden) {
      try { lock = await navigator.wakeLock?.request("screen"); } catch(e) {}
      try { if (standalone) await screen.orientation?.lock?.("landscape"); } catch(e) {}
    } else {
      try { await lock?.release(); } catch(e) {} lock = null;
      try { screen.orientation?.unlock?.(); } catch(e) {}
    }
  }).observe(game, { attributes: true, attributeFilter: ["hidden"] });
  document.addEventListener("visibilitychange", async () => {
    if (!document.hidden && !game.hidden) { try { lock = await navigator.wakeLock?.request("screen"); } catch(e) {} }
  });
})();
</script>
"""

# <title>, <meta> y los <link> de fuentes del principio van dentro de <head>
lead = re.match(r'\s*((?:<(?:title>[^<]*</title|meta [^>]*|link [^>]*)>\s*)+)', src)
head_extra = lead.group(1) if lead else ""
body = src[lead.end():] if lead else src
page = HEAD.replace("</head>", head_extra + "</head>") + body + MOBILE + "\n</body>\n</html>\n"
open(os.path.join(OUT, "index.html"), "w", encoding="utf8").write(page)

manifest = {
  "name": "Tecla a Tecla",
  "short_name": "Tecla a Tecla",
  "description": "Aprende piano por niveles con tu teclado de verdad.",
  "lang": "es",
  "start_url": "./",
  "scope": "./",
  "display": "standalone",
  "orientation": "any",
  "background_color": "#14161c",
  "theme_color": "#a8102c",
  "categories": ["education", "music"],
  "icons": [
    {"src": "icons/icon-192.png", "sizes": "192x192", "type": "image/png"},
    {"src": "icons/icon-512.png", "sizes": "512x512", "type": "image/png"},
    {"src": "icons/icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}
  ]
}
open(os.path.join(OUT, "manifest.webmanifest"), "w", encoding="utf8").write(json.dumps(manifest, ensure_ascii=False, indent=2))

sw = """// Tecla a Tecla: funciona sin internet
const CACHE = "tecla-a-tecla-%s";
const SHELL = ["./", "./index.html", "./manifest.webmanifest", "./icons/icon-192.png", "./icons/icon-512.png", "./fonts/atkinson-hyperlegible-latin.woff2", "./fonts/atkinson-hyperlegible-bold-latin.woff2", "./fonts/bodoni-moda-latin.woff2", "./fonts/noto-music-music.woff2", "./fonts/noto-music-latin.woff2"];
self.addEventListener("install", e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(SHELL)).then(() => self.skipWaiting())); });
self.addEventListener("activate", e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener("fetch", e => {
  const req = e.request; if (req.method !== "GET") return;
  const url = new URL(req.url);
  if (req.mode === "navigate") {
    e.respondWith(fetch(req).then(r => { const cp = r.clone(); caches.open(CACHE).then(c => c.put("./index.html", cp)); return r; }).catch(() => caches.match("./index.html")));
    return;
  }
  if (url.origin === location.origin || url.hostname.endsWith("fonts.googleapis.com") || url.hostname.endsWith("fonts.gstatic.com")) {
    e.respondWith(caches.match(req).then(hit => hit || fetch(req).then(r => { if (r.ok || r.type === "opaque") { const cp = r.clone(); caches.open(CACHE).then(c => c.put(req, cp)); } return r; })));
  }
});
""" % VERSION
open(os.path.join(OUT, "sw.js"), "w", encoding="utf8").write(sw)
open(os.path.join(OUT, ".nojekyll"), "w").write("")
print("app generada", VERSION)

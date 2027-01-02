const CACHE_SURUMU = "v195-scope-pilot";
const CACHE_ADI = `cisey-gezi-pages-${CACHE_SURUMU}`;

const ONBELLEK_DOSYALARI = [
  "./",
  "./index.html",
  "./style.css",
  "./app.js",
  "./style.css?v=20270102-compact-filters",
  "./app.js?v=20270102-scope-pilot",
  "./manifest.webmanifest",
  "./favicon.svg",
  "./atlas-icon-192.png",
  "./atlas-icon-512.png",
  "./atlas-shell.js?v=20270101-compact-rating",
  "./atlas-shell.css?v=20270102-neutral-city",
  "./data/yerler.json?v=20270102-selimaga-pin",
  "./data/scope_areas.json?v=20270102-scope-pilot",
  "./data/kumeler.json",
  "./vendor/leaflet.css",
  "./vendor/leaflet.js",
  "./vendor/MarkerCluster.css",
  "./vendor/MarkerCluster.Default.css",
  "./vendor/leaflet.markercluster.js",
];

self.addEventListener("install", (event) => {
  event.waitUntil((async () => {
    const cache = await caches.open(CACHE_ADI);
    await cache.addAll(ONBELLEK_DOSYALARI.map(path => new Request(new URL(path, self.registration.scope), {cache: "reload"})));
    // Keep the legacy unversioned path offline-compatible without a second data download.
    const places = await cache.match("./data/yerler.json?v=20270102-selimaga-pin");
    if (places) await cache.put("./data/yerler.json", places);
    for (const file of ["atlas-shell.js","atlas-shell.css"]) {
      const response = await cache.match("./" + file + "?v=20270101-compact-rating");
      if (response) {
        await cache.put("./" + file, response.clone());
        await cache.put("./" + file + "?v=20270101-guide-responsive", response.clone());
        await cache.put("./" + file + "?v=20270101-title-home", response.clone());
        await cache.put("./" + file + "?v=20270101-rounded-header", response);
      }
    }
  })());
  self.skipWaiting();
});

self.addEventListener("activate", (event) => {
  event.waitUntil((async () => {
    await self.clients.claim();
    const keys = await caches.keys();
    await Promise.all(keys
      .filter(key => key.startsWith("cisey-gezi-pages-") && key !== CACHE_ADI)
      .map(key => caches.delete(key)));
  })());
});

self.addEventListener("fetch", (event) => {
  const req = event.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;
  const scope = new URL(self.registration.scope);
  if (!url.pathname.startsWith(scope.pathname)) return;

  const path = url.pathname;
  const isVendor = path.includes("/vendor/");
  const isDataJson = path.includes("/data/") && path.endsWith(".json");
  const explicitRefresh = req.headers.get("X-Gezi-Refresh") === "1";
  const cache = caches.open(CACHE_ADI);

  if (isDataJson) {
    const network = cache.then(async (c) => {
      const res = await fetch(req);
      if (res.ok) {
        try {
          const data = await res.clone().json();
          if (Array.isArray(data)) await c.put(req, res.clone());
        } catch {}
      }
      return res;
    });
    // Keep background refresh alive even when the cached response returns first.
    event.waitUntil(network.then(() => {}, () => {}));
    event.respondWith(explicitRefresh
      ? network.catch(() => Response.error())
      : cache.then(async c => (await c.match(req)) || network).catch(() => Response.error()));
    return;
  }

  if (isVendor) {
    const response = cache.then(async c => {
      const cached = await c.match(req);
      if (cached) return cached;
      const res = await fetch(req);
      if (res.ok) try { await c.put(req, res.clone()); } catch {}
      return res;
    });
    event.respondWith(response.catch(() => Response.error()));
    return;
  }

  const response = cache.then(async c => {
    try {
      const sharedGuideAsset = /(?:\/atlas-shell\.(?:css|js)|\/rehberler\/rehber\.(?:css|js))$/.test(path);
      const res = await fetch(req, (req.mode === "navigate" || sharedGuideAsset) ? {cache: "no-cache"} : undefined);
      if (res.ok) try { await c.put(req, res.clone()); } catch {}
      return res;
    } catch {
      const cached = await c.match(req);
      if (cached) return cached;
      if (req.mode === "navigate") {
        if (path === scope.pathname || path === scope.pathname + "index.html") {
          const shell = await c.match("./index.html");
          if (shell) return shell;
        }
        return new Response("<!doctype html><html lang=tr><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'><title>Çevrimdışı</title><main><h1>Bu sayfa çevrimdışı açılamıyor.</h1><p>İnternet bağlantısını kontrol edip tekrar deneyin.</p></main></html>",
          {status: 503, headers: {"Content-Type": "text/html; charset=utf-8"}});
      }
      return Response.error();
    }
  });
  event.respondWith(response);
});

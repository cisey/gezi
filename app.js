(() => {
  "use strict";

  const PLACES_DATA_URL = "./data/yerler.json?v=20270102-selimaga-pin";
  const SCOPE_DATA_URL = "./data/scope_areas.json?v=20270102-scope-pilot";
  let scopeAreas = new Map();

  function parseScopeAreas(raw) {
    if (!Array.isArray(raw) || raw.length !== 44) throw new Error("Alan kapsamı verisi eksik.");
    const result = new Map();
    for (const area of raw) {
      if (!area || typeof area.id !== "string" || !area.id || result.has(area.id)
          || typeof area.city !== "string" || !area.city || !["collection", "multi"].includes(area.kind)
          || !Array.isArray(area.districts) || !area.districts.length
          || area.districts.some(d => typeof d !== "string" || !d)
          || new Set(area.districts).size !== area.districts.length
          || (area.kind === "collection" && area.districts.length !== 1)) throw new Error("Alan kapsamı geçersiz.");
      result.set(area.id, area);
    }
    return result;
  }
  const scopeLabel = p => p._scope.kind === "collection" ? "İlçe geneli" : "Birden çok ilçe / il";
  const scopeLocation = p => p._scope
    ? p.city + " / " + p._scope.districts.join(", ") + " · " + scopeLabel(p)
    : (p.district ? p.city + " / " + p.district : p.city);
  const districtMemberships = p => p._scope ? p._scope.districts : [p.district || UNKNOWN_DISTRICT];
  const isRoutable = p => Boolean(p && !p._scope);
  const STORAGE_KEYS = {
    VOTES: "gezi_votes_v1",
    NAME: "gezi_user_name_v1",
    FRIENDS: "gezi_friends_v1",
    LOCATION: "gezi_location_v1",
  };

  const GROUP_META = {
    "Arkeoloji": { color: "#D55E00", icon: "🏛️" },
    "Kale ve Savunma": { color: "#0072B2", icon: "🏰" },
    "Müze": { color: "#CC79A7", icon: "🏺" },
    "Dini ve Mezar": { color: "#009E73", icon: "🕌" },
    "Tarihi Yapı ve Çarşı": { color: "#E69F00", icon: "🏪" },
    "Doğa": { color: "#56B4E9", icon: "🌿" },
    "Diğer": { color: "#6B7280", icon: "📍" },
  };



  // Bellek içi yedek depo (localStorage erişimi engellenirse çökmeyi önler)
  const memoryStore = {};
  function storageGet(key, fallback) {
    try {
      const raw = window.localStorage.getItem(key);
      return raw !== null ? JSON.parse(raw) : fallback;
    } catch {
      return Object.prototype.hasOwnProperty.call(memoryStore, key)
        ? memoryStore[key]
        : fallback;
    }
  }

  function storageSet(key, value) {
    memoryStore[key] = value;
    try {
      window.localStorage.setItem(key, JSON.stringify(value));
    } catch {
      // Sessizce bellek içi depoda tutmaya devam et
    }
  }

  // The verified tomb duplicate was removed; preserve existing local/share votes.
  const TOMB_ALIAS = "osm-way-331191334";
  const TOMB_ID = "9016";
  function normalizeTombVotes(votes) {
    if (!votes || typeof votes !== "object" || !Object.prototype.hasOwnProperty.call(votes, TOMB_ALIAS)) return votes;
    const next = {...votes};
    if (!Object.prototype.hasOwnProperty.call(next, TOMB_ID)) next[TOMB_ID] = next[TOMB_ALIAS];
    delete next[TOMB_ALIAS];
    return next;
  }
  function normalizeTombFriend(friend) {
    if (!friend || !["g", "b", "x"].some(key => Array.isArray(friend[key]) && friend[key].includes(TOMB_ALIAS))) return friend;
    const next = {...friend};
    const existing = ["g","b","x"].some(key => Array.isArray(friend[key]) && friend[key].includes(TOMB_ID));
    let mapped = existing;
    for (const key of ["g","b","x"]) {
      const values = Array.isArray(friend[key]) ? friend[key] : [];
      const alias = values.includes(TOMB_ALIAS);
      next[key] = values.filter(id => id !== TOMB_ALIAS);
      if (alias && !mapped) { next[key].push(TOMB_ID); mapped = true; }
    }
    return next;
  }
  function migratedVotes() {
    const original = storageGet(STORAGE_KEYS.VOTES, {});
    const next = normalizeTombVotes(original);
    if (next !== original) storageSet(STORAGE_KEYS.VOTES, next);
    return next;
  }
  function migratedFriends() {
    const original = storageGet(STORAGE_KEYS.FRIENDS, []);
    if (!Array.isArray(original)) return original;
    const next = original.map(normalizeTombFriend);
    if (next.some((value, i) => value !== original[i])) storageSet(STORAGE_KEYS.FRIENDS, next);
    return next;
  }

  function foldTr(text) {
    return String(text || "")
      .replace(/İ/g, "i")
      .replace(/I/g, "ı")
      .toLowerCase()
      .replace(/ş/g, "s")
      .replace(/ı/g, "i")
      .replace(/ğ/g, "g")
      .replace(/ü/g, "u")
      .replace(/ö/g, "o")
      .replace(/ç/g, "c")
      .replace(/â/g, "a")
      .replace(/î/g, "i")
      .replace(/û/g, "u");
  }

  // Treat data URLs as external input. Exact source hosts and paths are allowed.
  function safePublicUrl(value, kind) {
    if (typeof value !== "string" || /[\u0000-\u0020\u007f<>"\\]/.test(value)) return "";
    try {
      const u = new URL(value);
      if (u.protocol !== "https:" || u.username || u.password || u.port) return "";
      const rules = {
        wiki: [u.hostname === "tr.wikipedia.org", u.pathname.startsWith("/wiki/")],
        image: [
          ["upload.wikimedia.org", "commons.wikimedia.org"].includes(u.hostname),
          u.pathname.startsWith("/wikipedia/") || u.pathname.startsWith("/wiki/"),
        ],
        portal: [u.hostname === "www.kulturportali.gov.tr", u.pathname.startsWith("/turkiye/")],
        maps: [u.hostname === "www.google.com", u.pathname === "/maps" || u.pathname.startsWith("/maps/")],
      };
      return rules[kind]?.every(Boolean) ? value : "";
    } catch { return ""; }
  }

  function escapeHtml(str) {
    return String(str || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function escapeXml(str) {
    return String(str || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&apos;");
  }

  // UTF-8 uyumlu URL-güvenli Base64
  function encodeShareCode(payload) {
    const json = JSON.stringify(payload);
    const bytes = new TextEncoder().encode(json);
    let bin = "";
    for (let i = 0; i < bytes.length; i++) {
      bin += String.fromCharCode(bytes[i]);
    }
    return btoa(bin).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
  }

  function decodeShareCode(input) {
    let code = String(input || "").trim();
    const hashIdx = code.indexOf("#k=");
    if (hashIdx !== -1) {
      code = code.slice(hashIdx + 3);
    } else if (code.startsWith("k=")) {
      code = code.slice(2);
    }
    code = code.split("&")[0].trim();
    if (!code) throw new Error("Boş kod");

    let b64 = code.replace(/-/g, "+").replace(/_/g, "/");
    while (b64.length % 4 !== 0) b64 += "=";
    const bin = atob(b64);
    const bytes = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) {
      bytes[i] = bin.charCodeAt(i);
    }
    const json = new TextDecoder().decode(bytes);
    const obj = JSON.parse(json);
    if (!obj || obj.v !== 1 || typeof obj.n !== "string") {
      throw new Error("Geçersiz paylaşım kodu biçimi");
    }
    return normalizeTombFriend({
      n: obj.n.trim() || "Arkadaş",
      g: Array.isArray(obj.g) ? obj.g.map(String) : [],
      b: Array.isArray(obj.b) ? obj.b.map(String) : [],
      x: Array.isArray(obj.x) ? obj.x.map(String) : [],
    });
  }

  function haversineKm(lat1, lon1, lat2, lon2) {
    const R = 6371;
    const toRad = (d) => (d * Math.PI) / 180;
    const dLat = toRad(lat2 - lat1);
    const dLon = toRad(lon2 - lon1);
    const a =
      Math.sin(dLat / 2) * Math.sin(dLat / 2) +
      Math.cos(toRad(lat1)) * Math.cos(toRad(lat2)) * Math.sin(dLon / 2) * Math.sin(dLon / 2);
    return R * 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
  }

  function buildGoogleMapsPlaceUrl(place) {
    if (!isRoutable(place)) return "";
    if (place.google_cid) {
      return `https://www.google.com/maps?cid=${encodeURIComponent(place.google_cid)}`;
    }
    const coordinates = buildGoogleMapsCoordUrl(place);
    return place.google_place_id
      ? `${coordinates}&query_place_id=${encodeURIComponent(place.google_place_id)}`
      : coordinates;
  }

  function buildGoogleMapsCoordUrl(place) {
    if (!isRoutable(place)) return "";
    return `https://www.google.com/maps/search/?api=1&query=${place.lat}%2C${place.lon}`;
  }

  function formatDuration(mins) {
    if (mins < 60) return `~${mins} dk`;
    const h = Math.floor(mins / 60);
    const m = mins % 60;
    return m > 0 ? `~${h} sa ${m} dk` : `~${h} sa`;
  }

  function formatReviewCount(n) {
    return Number.isSafeInteger(n) && n > 0 ? n.toLocaleString("tr-TR") + " oy" : "";
  }

  // Uygulama Durumu
  const state = {
    places: [],
    placesById: new Map(),
    extraLoaded: false,
    votes: migratedVotes(),
    userName: storageGet(STORAGE_KEYS.NAME, ""),
    friends: migratedFriends(),
    filters: {
      search: "",
      sort: "puan",
      status: "all",
      cities: new Set(),
      districts: new Set(),
      groups: new Set(),
      durations: new Set(),
      periods: new Set(),
      together: "",
      minRating: 0,
      minReviews: 0,
      showUnimportantMounds: false,
      showHidden: false,
      onlyMuzekart: false,
    },
    nearby: {
      active: false,
      lat: null,
      lon: null,
      radiusKm: 30,
    },
    planStartByCity: {},
    mobileView: "list",
    filteredPlaces: [],
    kumeler: [],
    kumeSet: null,
    kumeInfo: null,
  };

  const LIST_PAGE_SIZE = 40;
  let map = null;
  let pendingMapViewport = null;
  let automaticMapViewport = null;
  let applyingMapViewport = false;
  let refreshPromise = null;
  let initKumePromise = null;
  const UNKNOWN_DISTRICT = "__unknown_district__";
  let clusterGroup = null;
  let userLocMarker = null;
  let kumeCircle = null;
  let toastTimer = null;
  let extraLoadPromise = null;
  const markerCache = new Map();
  const markerKeyCache = new Map();
  let lastMapSetSig = "";
  let mapDirty = false;
  let friendsVersion = 0;
  let filterDrawerDirty = true;
  let lastDistrictKey = "";

  function hashPlaceId(id) {
    const s = String(id);
    let h = 2166136261;
    for (let i = 0; i < s.length; i++) {
      h ^= s.charCodeAt(i);
      h = Math.imul(h, 16777619);
    }
    return h >>> 0;
  }

  function decoratePlaces(raw, areas = scopeAreas) {
    if (!Array.isArray(raw)) throw new Error("Geçersiz yer verisi.");
    return raw.map((record) => {
      if (!record || !Number.isFinite(record.lat) || Math.abs(record.lat) > 90 ||
          !Number.isFinite(record.lon) || Math.abs(record.lon) > 180) {
        throw new Error("Geçersiz yer koordinatı.");
      }
      const p = {
        ...record,
        wikipedia_tr: safePublicUrl(record.wikipedia_tr, "wiki"),
        image_url: safePublicUrl(record.image_url, "image"),
        kultur_portali_url: Array.isArray(record.kultur_portali_url)
          ? record.kultur_portali_url.map(u => safePublicUrl(u, "portal")).filter(Boolean) : [],
        ziyaret_dk: Number.isFinite(record.ziyaret_dk) && record.ziyaret_dk >= 0 ? record.ziyaret_dk : 30,
      };
      const area = areas.get(String(p.id));
      if (area && (area.city !== p.city || p.district || !p.kultur_portali_url.length)) throw new Error("Alan kimliği değişmiş.");
      return {
        ...p,
        _scope: area || null,
        _foldedName: foldTr(p.name),
        _foldedCity: foldTr(p.city),
        _foldedDistrict: foldTr(area ? area.districts.join(" ") : (p.district || "")),
        _w: 0.5 + (p.wikipedia_tr || p.wikidata_id ? 1.5 : 0) + (p.image_url ? 0.5 : 0) + (p.muzekart === "evet" ? 1.5 : 0),
        _idHash: hashPlaceId(p.id),
      };
    });
  }

  async function ensureExtraPlacesLoaded() {
    if (state.extraLoaded) return true;
    if (extraLoadPromise) return extraLoadPromise;
    extraLoadPromise = (async () => {
      try {
        const res = await fetch("./data/yerler_diger.json");
        if (!res.ok) throw new Error("Ek kayıtlar alınamadı");
        const raw = await res.json();
        const extra = decoratePlaces(raw);
        for (const p of extra) {
          if (!state.placesById.has(p.id)) {
            state.placesById.set(p.id, p);
            state.places.push(p);
          }
        }
        state.extraLoaded = true;
        lastDistrictKey = "";
        populateCitySelects();
        return true;
      } catch {
        extraLoadPromise = null;
        showToast("Ek kayıtlar yüklenemedi.");
        return false;
      }
    })();
    return extraLoadPromise;
  }

  function showToast(msg) {
    const el = document.getElementById("toast");
    el.textContent = msg;
    el.classList.remove("hidden");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => el.classList.add("hidden"), 2600);
  }

  function isExtraRecord(place) {
    return place.gizli === "evet" || place.onem === "dusuk" ||
      (place.onem === undefined && ["Höyük", "Tepe / Dağ"].includes(place.tur) && !place.wikipedia_tr && !place.image_url);
  }

  function isDefaultHidden(place) {
    if (place.gizli === "evet" && !state.filters.showHidden) return true;
    if (place.gizli !== "evet" && !state.filters.showUnimportantMounds) {
      if (place.onem === "dusuk") return true;
      if (place.onem === undefined) {
        const isMoundOrHill = place.tur === "Höyük" || place.tur === "Tepe / Dağ";
        if (isMoundOrHill && !place.wikipedia_tr && !place.image_url) return true;
      }
    }
    return false;
  }

  function getDurationBucket(dk) {
    if (dk <= 25) return "kisa";
    if (dk <= 75) return "orta";
    return "uzun";
  }

  function getPlaceVoteStats(placeId) {
    const myVote = state.votes[placeId] || "";
    const stars = myVote === "g" ? [state.userName || "Ben"] : [];
    const maybes = myVote === "b" ? [state.userName || "Ben"] : [];
    const nos = myVote === "x" ? [state.userName || "Ben"] : [];

    for (const f of state.friends) {
      if (f.g.includes(placeId)) stars.push(f.n);
      else if (f.b.includes(placeId)) maybes.push(f.n);
      else if (f.x.includes(placeId)) nos.push(f.n);
    }

    return {
      myVote,
      stars,
      maybes,
      nos,
      totalPeople: 1 + state.friends.length,
    };
  }

  function visibleByChoice(place) {
    return !isDefaultHidden(place) || (state.filters.status === "g" && state.votes[place.id] === "g");
  }

  function matchesBaseFilters(place, ignoreKey = "") {
    if (!visibleByChoice(place)) return false;

    const f = state.filters;
    if (state.kumeSet && !state.kumeSet.has(place.id)) return false;
    if (f.onlyMuzekart && place.muzekart !== "evet") return false;
    if (f.minRating > 0 && (place.google_puan || 0) < f.minRating) return false;
    if (f.minReviews > 0 && (place.google_oy || 0) < f.minReviews) return false;
    if (f.search) {
      const q = foldTr(f.search);
      if (
        !place._foldedName.includes(q) &&
        !place._foldedCity.includes(q) &&
        !place._foldedDistrict.includes(q)
      ) {
        return false;
      }
    }

    const myVote = state.votes[place.id] || "";
    if (f.status === "new" && myVote !== "") return false;
    if (f.status === "g" && myVote !== "g") return false;
    if (f.status === "b" && myVote !== "b") return false;
    if (f.status === "x" && myVote !== "x") return false;

    if (ignoreKey !== "cities" && f.cities.size > 0 && !f.cities.has(place.city)) return false;
    if (ignoreKey !== "districts" && f.districts.size > 0 && !districtMemberships(place).some(d => f.districts.has(d))) return false;
    if (ignoreKey !== "groups" && f.groups.size > 0 && !f.groups.has(place.grup)) return false;
    if (ignoreKey !== "durations" && f.durations.size > 0 && (!isRoutable(place) || !f.durations.has(getDurationBucket(place.ziyaret_dk)))) {
      return false;
    }

    if (f.together && state.friends.length > 0) {
      const stats = getPlaceVoteStats(place.id);
      if (f.together === "all_star" && stats.stars.length < stats.totalPeople) return false;
      if (f.together === "min2_star" && stats.stars.length < 2) return false;
      if (f.together === "no_x" && stats.nos.length > 0) return false;
    }

    if (state.nearby.active && state.nearby.lat !== null) {
      if (!isRoutable(place)) { place._distKm = null; return false; }
      const dist = haversineKm(state.nearby.lat, state.nearby.lon, place.lat, place.lon);
      place._distKm = dist;
      if (state.nearby.radiusKm > 0 && dist > state.nearby.radiusKm) return false;
    } else {
      place._distKm = null;
    }

    return true;
  }

  function applyFiltersAndRender(resetPaging = true) {
    if (!["all", "g"].includes(state.filters.status)) state.filters.status = "all";
    state.filters.periods.clear();
    const filtered = state.places.filter((p) => matchesBaseFilters(p));
    const sortMode = state.filters.sort;

    if (sortMode === "yakin" && state.nearby.active && state.nearby.lat !== null) {
      filtered.sort((a, b) => (a._distKm ?? 99999) - (b._distKm ?? 99999));
    } else if (sortMode === "puan") {
      filtered.sort((a, b) => {
        const ha = a.google_puan ? 1 : 0;
        const hb = b.google_puan ? 1 : 0;
        if (ha !== hb) return hb - ha;
        return (
          (b.google_puan || 0) - (a.google_puan || 0) ||
          (b.google_oy || 0) - (a.google_oy || 0) ||
          b._w - a._w ||
          a.name.localeCompare(b.name, "tr")
        );
      });
    } else if (sortMode === "oy") {
      filtered.sort((a, b) => {
        const ha = a.google_oy ? 1 : 0;
        const hb = b.google_oy ? 1 : 0;
        if (ha !== hb) return hb - ha;
        return (
          (b.google_oy || 0) - (a.google_oy || 0) ||
          (b.google_puan || 0) - (a.google_puan || 0) ||
          b._w - a._w ||
          a.name.localeCompare(b.name, "tr")
        );
      });
    }
    state.filteredPlaces = filtered;

    populateCitySelects();
    syncLocationControls();
    syncQuickStripState();
    renderStatusCounts();
    const filtersModalEl = document.getElementById("filtersModal");
    if (filtersModalEl && !filtersModalEl.classList.contains("hidden")) {
      renderFilterDrawerOptions();
      filterDrawerDirty = false;
    } else {
      filterDrawerDirty = true;
    }
    renderPlaceList(resetPaging);
    renderMapMarkers();
    updateFilterBadge();
  }

  function renderStatusCounts() {
    let g = 0;
    for (const p of state.places) {
      const v = state.votes[p.id];
      if (v === "g") g++;
    }
    document.getElementById("cntG").textContent = g;
    document.getElementById("filterResultCount").textContent = state.filteredPlaces.length;
  }

  function setDesktopMapOpen(open, reveal = false) {
    const shell = document.getElementById("app");
    const button = document.getElementById("desktopMapBtn");
    const slot = document.getElementById("desktopMapSlot");
    shell.classList.toggle("desktop-map-open", open);
    button.setAttribute("aria-expanded", String(open));
    button.textContent = open ? "Haritayı kapat" : "Harita";
    if (open && map) requestAnimationFrame(() => {
      if (!shell.classList.contains("desktop-map-open")) return;
      refreshMapViewport();
      if (mapDirty) renderMapMarkers(false);
      if (reveal) slot.scrollIntoView({block:"nearest"});
    });
  }
  function setMobileView(mode) {
    if (document.documentElement.dataset.layout === "desktop") {
      if (mode === "map") setDesktopMapOpen(true, true);
      return;
    }
    state.mobileView = mode === "map" ? "map" : "list";
    const shell = document.getElementById("app");
    shell.classList.toggle("view-map", state.mobileView === "map");
    shell.classList.toggle("view-list", state.mobileView !== "map");
    if (document.documentElement.dataset.layout === "mobile") window.scrollTo(0, 0);
    const listBtn = document.getElementById("viewListBtn");
    const mapBtn = document.getElementById("viewMapBtn");
    if (listBtn) {
      listBtn.classList.toggle("active", state.mobileView !== "map");
      listBtn.setAttribute("aria-pressed", String(state.mobileView !== "map"));
    }
    if (mapBtn) {
      mapBtn.classList.toggle("active", state.mobileView === "map");
      mapBtn.setAttribute("aria-pressed", String(state.mobileView === "map"));
    }
    if (state.mobileView === "map" && map) {
      setTimeout(() => {
        if (state.mobileView !== "map") return;
        refreshMapViewport();
        if (mapDirty) renderMapMarkers(false);
      }, 60);
    }
  }

  function updateFilterBadge() {
    const f = state.filters;
    let count = 0;
    if (f.districts.size) count++;
    if (f.status !== "all") count++;
    if (f.groups.size) count++;
    if (f.durations.size) count++;
    if (f.together) count++;
    if (f.minRating > 0) count++;
    if (f.minReviews > 0) count++;
    if (f.showUnimportantMounds) count++;
    if (f.showHidden) count++;
    if (f.onlyMuzekart) count++;
    if (state.kumeSet) count++;

    const badge = document.getElementById("activeFilterBadge");
    const clearInline = document.getElementById("clearFiltersInlineBtn");
    const hasAny = count > 0 || Boolean(f.search) || state.nearby.active;
    if (count > 0) {
      badge.textContent = count;
      badge.classList.remove("hidden");
    } else {
      badge.classList.add("hidden");
    }
    clearInline.classList.toggle("hidden", !hasAny);
    clearInline.setAttribute("aria-label", state.nearby.active ? "Seçili filtreleri sıfırla; konum korunur" : "Seçili filtreleri sıfırla");
    renderActiveFilterChips();
  }

  function renderActiveFilterChips() {
    const box = document.getElementById("activeFilterChips"), f = state.filters;
    const add = (label, clear, redraw = true) => {
      const button = document.createElement("button");
      button.type = "button"; button.className = "active-filter-chip";
      button.textContent = label + " ×";
      button.setAttribute("aria-label", label + " filtresini kaldır");
      button.onclick = () => {
        clear(); if (redraw) applyFiltersAndRender();
        const focusTarget = document.documentElement.dataset.layout === "desktop" ? "favQuickBtn" : "toggleFiltersBtn";
        document.getElementById(focusTarget).focus({preventScroll:true});
      };
      box.append(button);
    };
    box.replaceChildren();
    if (f.search) add("Ara: " + f.search, () => document.getElementById("clearSearchBtn").click(), false);
    for (const city of f.cities) add(city, () => selectCity("", true), false);
    for (const district of f.districts) add(district === UNKNOWN_DISTRICT ? "İlçe belirsiz" : district, () => selectDistrict(""), false);
    const statusLabels = {g:"Favorilerim"};
    if (statusLabels[f.status]) add(statusLabels[f.status], () => f.status = "all");
    const durationLabels = {kisa:"Kısa (≤25 dk)", orta:"Orta (26–75 dk)", uzun:"Uzun (>75 dk)"};
    for (const key of ["groups", "durations"]) for (const value of f[key])
      add(key === "durations" ? durationLabels[value] || value : value, () => f[key].delete(value));
    const togetherLabels = {all_star:"Herkesin beğendiği", min2_star:"En az 2 kişi beğendi", no_x:"Kimsenin ✖ vermediği"};
    if (f.together && state.friends.length && togetherLabels[f.together]) add(togetherLabels[f.together], () => f.together = "");
    for (const [key,id,label] of [["minRating","minRatingSelect","Puan"],["minReviews","minReviewsSelect","Yorum"]])
      if (f[key] > 0) add(label + " " + f[key].toLocaleString("tr-TR") + "+", () => {f[key] = 0; document.getElementById(id).value = "0";});
    for (const [key,id,label] of [["showUnimportantMounds","showUnimportantMounds","Önemsiz höyükler"],["showHidden","showHiddenRecords","Gizli kayıtlar"],["onlyMuzekart","onlyMuzekart","Müzekart"]])
      if (f[key]) add(label, () => { f[key] = false; document.getElementById(id).checked = false; });
    if (state.kumeSet) add("Küme", () => kumeKapat(false));
    if (state.nearby.active) add(state.nearby.radiusKm > 0 ? "Yakınımda " + state.nearby.radiusKm + " km" : "Yakınımda", () => document.getElementById("clearNearbyBtn").click(), false);
    box.hidden = !box.childElementCount;
  }

  function syncQuickStripState() {
    const favorite = document.getElementById("favQuickBtn");
    favorite.classList.toggle("active", state.filters.status === "g");
    favorite.setAttribute("aria-pressed", String(state.filters.status === "g"));
    document.getElementById("onlyMuzekart").checked = state.filters.onlyMuzekart;
    document.getElementById("nearbyBtn").classList.toggle("active", state.nearby.active);
    document.getElementById("kumeBtn").classList.toggle("active", Boolean(state.kumeSet));
    const sortSel = document.getElementById("sortSelect");
    if (sortSel.value !== state.filters.sort) sortSel.value = state.filters.sort;
    sortSel.classList.toggle("active", state.filters.sort !== "puan");
    document.getElementById("minRatingSelect").classList.toggle("active", state.filters.minRating > 0);
    document.getElementById("minReviewsSelect").classList.toggle("active", state.filters.minReviews > 0);
    document.getElementById("sortHint").textContent = "· " + ({puan:"Puana göre",oy:"Yoruma göre",yakin:"En yakın"}[state.filters.sort] || "Puana göre");

  }

  // ---------- İl & İlçe Seçiciler ----------
  function populateCitySelects() {
    const sayac = new Map();
    for (const p of state.places) {
      if (!visibleByChoice(p)) continue;
      sayac.set(p.city, (sayac.get(p.city) || 0) + 1);
    }
    for (const selected of state.filters.cities) if (!sayac.has(selected)) sayac.set(selected, 0);
    const iller = [...sayac.entries()].sort((x, y) => x[0].localeCompare(y[0], "tr"));
    const optsHtml =
      '<option value="">🗺️ Tüm Türkiye</option>' +
      iller.map(([il, n]) => `<option value="${escapeHtml(il)}">${escapeHtml(il)} (${n})</option>`).join("");

    // The header needs a compact label; detailed province counts remain in Filters.
    document.getElementById("ilSelect").innerHTML = '<option value="">Tüm Türkiye</option>' +
      iller.map(([il]) => `<option value="${escapeHtml(il)}">${escapeHtml(il)}</option>`).join("");
    document.getElementById("filterCitySelect").innerHTML = optsHtml;
  }

  function populateDistrictSelects(city) {
    const key = `${city}|${state.filters.showUnimportantMounds ? 1 : 0}|${state.filters.showHidden ? 1 : 0}|${state.extraLoaded ? 1 : 0}|${state.filters.status}`;
    if (key === lastDistrictKey) return;
    lastDistrictKey = key;

    const quickDist = document.getElementById("ilceSelect");
    const modalDist = document.getElementById("filterDistrictSelect");
    if (!city) {
      quickDist.innerHTML = '<option value="">İlçe</option>';
      quickDist.disabled = true;
      modalDist.innerHTML = '<option value="">İlçe</option>';
      modalDist.disabled = true;
      return;
    }

    const sayac = new Map();
    for (const p of state.places) {
      if (p.city !== city || !visibleByChoice(p)) continue;
      for (const district of districtMemberships(p)) sayac.set(district, (sayac.get(district) || 0) + 1);
    }
    for (const selected of state.filters.districts) if (!sayac.has(selected)) sayac.set(selected, 0);
    const ilceler = [...sayac.entries()].sort((x, y) => x[0].localeCompare(y[0], "tr"));
    if (ilceler.length === 0) {
      quickDist.innerHTML = '<option value="">İlçe bilgisi yok</option>';
      quickDist.disabled = true;
      modalDist.innerHTML = '<option value="">İlçe bilgisi yok</option>';
      modalDist.disabled = true;
      return;
    }

    const optsHtml =
      `<option value="">Tüm ilçeler (${ilceler.length})</option>` +
      ilceler.map(([ilce, n]) => `<option value="${escapeHtml(ilce)}">${ilce === UNKNOWN_DISTRICT ? "İlçe bilinmiyor" : escapeHtml(ilce)} (${n})</option>`).join("");

    quickDist.innerHTML = optsHtml;
    quickDist.disabled = false;
    modalDist.innerHTML = optsHtml;
    modalDist.disabled = false;
  }

  function syncLocationControls() {
    const selectedCity = state.filters.cities.size === 1 ? [...state.filters.cities][0] : "";
    const ilSelect = document.getElementById("ilSelect");
    const filterCity = document.getElementById("filterCitySelect");
    if (ilSelect.value !== selectedCity) ilSelect.value = selectedCity;
    ilSelect.title = selectedCity || "Tüm Türkiye";
    if (filterCity.value !== selectedCity) filterCity.value = selectedCity;
    ilSelect.classList.toggle("active", Boolean(selectedCity));

    populateDistrictSelects(selectedCity);
    const selectedDist = state.filters.districts.size === 1 ? [...state.filters.districts][0] : "";
    const ilceSelect = document.getElementById("ilceSelect");
    const filterDist = document.getElementById("filterDistrictSelect");
    if (selectedDist && [...ilceSelect.options].some((o) => o.value === selectedDist)) {
      ilceSelect.value = selectedDist;
      filterDist.value = selectedDist;
    } else {
      ilceSelect.value = "";
      filterDist.value = "";
    }
    ilceSelect.classList.toggle("active", Boolean(selectedDist));
  }

  function persistLocationPreference() {
    const city = state.filters.cities.size === 1 ? [...state.filters.cities][0] : "";
    const district = city && state.filters.districts.size === 1 ? [...state.filters.districts][0] : "";
    storageSet(STORAGE_KEYS.LOCATION, {v: 1, city, district});
  }

  function restoreLocationPreference() {
    const saved = storageGet(STORAGE_KEYS.LOCATION, null);
    const cityExists = name => state.places.some(place => place.city === name);
    // Older releases did not persist a city; make the new default only once.
    const validSaved = saved && saved.v === 1 && typeof saved.city === "string" &&
      (saved.city === "" || cityExists(saved.city));
    const city = validSaved ? saved.city : cityExists("Gaziantep") ? "Gaziantep" : "";
    const district = validSaved && city && typeof saved.district === "string" &&
      state.places.some(place => place.city === city &&
        districtMemberships(place).includes(saved.district))
      ? saved.district : "";
    state.filters.cities.clear();
    state.filters.districts.clear();
    if (city) state.filters.cities.add(city);
    if (district) state.filters.districts.add(district);
    persistLocationPreference();
  }

  function selectCity(city, zoomToCity = true) {
    state.filters.cities.clear();
    state.filters.districts.clear();
    if (city) state.filters.cities.add(city);
    persistLocationPreference();
    if (state.kumeSet) kumeKapat(false);
    applyFiltersAndRender();
    if (zoomToCity && map) {
      if (!city) fitCountry();
      else fitFilteredPlaces(12);
    }
  }

  function selectDistrict(dist) {
    state.filters.districts.clear();
    if (dist) state.filters.districts.add(dist);
    persistLocationPreference();
    applyFiltersAndRender();
    if (map) fitFilteredPlaces(dist ? 13 : 12);
  }

  function renderChipGroup(containerId, itemsMap, selectedSet, onToggle) {
    const container = document.getElementById(containerId);
    container.innerHTML = "";
    for (const [label, count] of itemsMap.entries()) {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "chip" + (selectedSet.has(label) ? " active" : "");
      btn.setAttribute("aria-pressed", String(selectedSet.has(label)));
      btn.innerHTML = `${escapeHtml(label)} <span class="chip-cnt">${count}</span>`;
      btn.addEventListener("click", () => onToggle(label));
      container.appendChild(btn);
    }
  }

  function renderFilterDrawerOptions() {
    // Gruplar
    const groupCounts = new Map();
    for (const p of state.places) {
      if (matchesBaseFilters(p, "groups")) {
        groupCounts.set(p.grup, (groupCounts.get(p.grup) || 0) + 1);
      }
    }
    const sortedGroups = new Map(
      Object.keys(GROUP_META)
        .filter((g) => groupCounts.has(g) || state.filters.groups.has(g))
        .map((g) => [g, groupCounts.get(g) || 0])
    );
    renderChipGroup("groupChips", sortedGroups, state.filters.groups, (grup) => {
      if (state.filters.groups.has(grup)) state.filters.groups.delete(grup);
      else state.filters.groups.add(grup);
      applyFiltersAndRender();
    });

    // Süre sayaçları
    const durCounts = { kisa: 0, orta: 0, uzun: 0 };
    for (const p of state.places) {
      if (isRoutable(p) && matchesBaseFilters(p, "durations")) {
        durCounts[getDurationBucket(p.ziyaret_dk)]++;
      }
    }
    document.querySelectorAll("#durationChips .chip").forEach((btn) => {
      const key = btn.dataset.dur;
      btn.classList.toggle("active", state.filters.durations.has(key));
      btn.setAttribute("aria-pressed", String(state.filters.durations.has(key)));
      btn.querySelector("[data-dur-cnt]").textContent = durCounts[key] || 0;
    });

    // Birlikte süzgeç görünürlüğü
    const tgWrap = document.getElementById("togetherFiltersGroup");
    if (state.friends.length > 0) {
      tgWrap.classList.remove("hidden");
      tgWrap.querySelectorAll(".chip").forEach((btn) => {
        btn.classList.toggle("active", state.filters.together === btn.dataset.together);
      });
    } else {
      tgWrap.classList.add("hidden");
    }
  }

  // ---------- Yer Kartları ----------
  function createPlaceListItem(place, showShared = false) {
    const li = document.createElement("li");
    const myVote = state.votes[place.id] || "";
    li.className = "place-item" + (myVote === "x" ? " is-x" : "");
    const meta = GROUP_META[place.grup] || GROUP_META["Diğer"];

    const locText = scopeLocation(place);
    const stats = state.friends.length > 0 ? getPlaceVoteStats(place.id) : null;

    let voteBadge = "";
    if (myVote === "b") voteBadge = `<span class="vote-tag b">🤔 Belki</span>`;
    else if (myVote === "x") voteBadge = `<span class="vote-tag x">✖ İstemiyorum</span>`;

    const sharedBadge =
      stats && (showShared || stats.stars.length > 0)
        ? `<span class="shared-tag">${stats.stars.length}/${stats.totalPeople} ⭐</span>`
        : "";

    const hiddenTag =
      place.gizli === "evet" && place.gizli_sebep
        ? `<span class="hidden-reason-tag">${escapeHtml(place.gizli_sebep)}</span>`
        : isExtraRecord(place) ? `<span class="hidden-reason-tag">Ek kayıt</span>` : "";

    const mzTag = place.muzekart === "evet" ? `<span class="mzk-tag" title="Müzekart geçerli">🎫</span>` : "";

    const gRatingTag = place.google_puan
      ? `<span class="g-rating-tag" title="Arşiv Google Haritalar puanı; edinim tarihi doğrulanmadı">★ ${place.google_puan.toFixed(1).replace(".", ",")}${formatReviewCount(place.google_oy) ? ` (${formatReviewCount(place.google_oy)})` : ""}</span>`
      : "";

    const distTag =
      place._distKm !== null && place._distKm !== undefined
        ? `<span class="dist-tag">• ${place._distKm.toFixed(1)} km</span>`
        : "";

    const thumbImg = place.image_url
      ? `<img src="${escapeHtml(place.image_url)}" alt="" loading="lazy" referrerpolicy="no-referrer" onerror="this.remove()">`
      : "";

    li.innerHTML = `
      <div class="place-thumb" style="background:${meta.color}1f" aria-hidden="true">
        <span>${meta.icon}</span>
        ${thumbImg}
      </div>
      <div class="place-item-main">
        <div class="place-item-title">
          ${escapeHtml(place.name)}${mzTag}${hiddenTag}
        </div>
        <div class="place-item-sub">
          ${gRatingTag}
          <span>${escapeHtml(locText)}</span>
          <span>•</span>
          <span class="place-kind-label">${escapeHtml(place.tur)}</span>
          ${isRoutable(place) ? `<span>•</span><span>${escapeHtml(place.ziyaret_suresi)}</span>` : ""}
          ${distTag}
        </div>
      </div>
      <div class="place-item-right">
        ${sharedBadge}
        ${voteBadge}
        <button type="button" class="star-btn ${myVote === "g" ? "on" : ""}" aria-label="Beğendiklerime ekle veya çıkar" title="Beğendiklerime ekle">${myVote === "g" ? "⭐" : "☆"}</button>
      </div>
    `;

    li.querySelector(".star-btn").addEventListener("click", (ev) => {
      ev.stopPropagation();
      setVote(place.id, "g", li);
    });

    li.addEventListener("click", () => {
      openPlaceDetail(place.id);
      if (map && isRoutable(place)) {
        setMapViewport(() => map.setView([place.lat, place.lon], Math.max(map.getZoom(), 12), { animate: true }));
      }
    });
    return li;
  }

  let listShown = LIST_PAGE_SIZE;
  function renderPlaceList(resetPaging = true) {
    if (resetPaging) listShown = LIST_PAGE_SIZE;
    const listEl = document.getElementById("placeList");
    const documentScroll = true;
    const previousScroll = documentScroll ? window.scrollY : listEl.scrollTop;
    const setResultScroll = top => {
      if (documentScroll) window.scrollTo(0, top);
      else listEl.scrollTop = top;
    };
    const summaryEl = document.getElementById("listSummary");
    const total = state.filteredPlaces.length;
    summaryEl.textContent = `${total} yer` + (total > listShown ? ` (ilk ${listShown})` : "");
    listEl.innerHTML = "";
    if (resetPaging) setResultScroll(0);

    if (total === 0) {
      listEl.innerHTML = `<li class="empty-hint" style="padding:18px;text-align:center;">Seçili süzgeçlere uyan yer bulunamadı.</li>`;
      return;
    }

    const frag = document.createDocumentFragment();
    const n = Math.min(total, listShown);
    for (let k = 0; k < n; k++) {
      frag.appendChild(createPlaceListItem(state.filteredPlaces[k]));
    }
    if (total > n) {
      const li = document.createElement("li");
      li.className = "more-row";
      li.innerHTML = `<button type="button" class="btn btn-outline more-btn">Daha fazla göster (+${LIST_PAGE_SIZE}, kalan ${total - n})</button>`;
      li.querySelector("button").addEventListener("click", () => {
        listShown += LIST_PAGE_SIZE;
        renderPlaceList(false);
      });
      frag.appendChild(li);
    }
    listEl.appendChild(frag);
    if (!resetPaging) setResultScroll(previousScroll);
  }

  // ---------- Harita ----------
  function setMapViewport(update, automatic = false) {
    automaticMapViewport = automatic ? update : null;
    pendingMapViewport = update;
    refreshMapViewport();
  }

  function refreshMapViewport() {
    const container = map.getContainer();
    if (!container.clientWidth || !container.clientHeight) return;
    map.invalidateSize({pan: false, debounceMoveend: true});
    const update = pendingMapViewport || automaticMapViewport;
    pendingMapViewport = null;
    if (update) {
      applyingMapViewport = true;
      try { update(); } finally { applyingMapViewport = false; }
    }
  }

  function fitCountry() {
    setMapViewport(() => map.fitBounds([[35.8, 26.0], [42.1, 44.8]], { animate: false }), true);
  }

  function fitFilteredPlaces(maxZoom) {
    const pts = state.filteredPlaces.filter(p => isRoutable(p) && Number.isFinite(p.lat) && Number.isFinite(p.lon)).map(p => [p.lat, p.lon]);
    if (pts.length) setMapViewport(() => map.fitBounds(L.latLngBounds(pts), { padding: [30, 30], maxZoom, animate: false }), true);
    else automaticMapViewport = null;
  }

  function initMap() {
    map = L.map("map", { zoomControl: true, minZoom: 4, maxZoom: 19, zoomSnap: 0.25, worldCopyJump: false }).setView([39, 35.4], 5);
    map.on("dragstart zoomstart boxzoomstart", () => {
      if (!applyingMapViewport) automaticMapViewport = null;
    });
    fitCountry();
    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      maxZoom: 19,
      noWrap: true,
      attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> katkıcıları',
    }).addTo(map);

    clusterGroup = L.markerClusterGroup({
      chunkedLoading: false,
      chunkInterval: 100,
      chunkDelay: 25,
      maxClusterRadius: 50,
      disableClusteringAtZoom: 15,
      removeOutsideVisibleBounds: true,
    });
    map.addLayer(clusterGroup);
  }

  function isMapVisible() {
    return document.documentElement.dataset.layout === "desktop" ? document.getElementById("app").classList.contains("desktop-map-open") : state.mobileView === "map";
  }

  function computeMarkerVisual(place, hasFriends) {
    const meta = GROUP_META[place.grup] || GROUP_META["Diğer"];
    const myVote = state.votes[place.id] || "";
    const stats = hasFriends ? getPlaceVoteStats(place.id) : null;

    let voteClass = "";
    let badgeHtml = "";
    if (myVote === "g") {
      voteClass = "vote-g";
      badgeHtml = `<span class="marker-badge">⭐</span>`;
    } else if (myVote === "b") {
      voteClass = "vote-b";
      badgeHtml = `<span class="marker-badge">🤔</span>`;
    } else if (myVote === "x") {
      voteClass = "vote-x";
      badgeHtml = `<span class="marker-badge">✖</span>`;
    }

    const hotStars = stats && stats.stars.length >= 2 ? stats.stars.length : 0;
    if (hotStars > 0) {
      voteClass += " shared-hot";
      badgeHtml = `<span class="marker-badge">${hotStars}⭐</span>`;
    }

    return {
      key: `${place.grup}|${myVote}|${hotStars}`,
      voteClass,
      badgeHtml,
      color: meta.color,
      icon: meta.icon,
    };
  }

  function buildMarkerIcon(vis) {
    return L.divIcon({
      className: "custom-marker-wrap",
      iconSize: [34, 34],
      iconAnchor: [17, 17],
      html: `<div class="marker-pin ${vis.voteClass}" style="background:${vis.color}">${vis.icon}${vis.badgeHtml}</div>`,
    });
  }

  function getOrCreateMarker(place, hasFriends) {
    const vis = computeMarkerVisual(place, hasFriends);
    let marker = markerCache.get(place.id);
    if (!marker) {
      marker = L.marker([place.lat, place.lon], { icon: buildMarkerIcon(vis) });
      marker.on("click", () => openPlaceDetail(place.id));
      markerCache.set(place.id, marker);
      markerKeyCache.set(place.id, vis.key);
    } else if (markerKeyCache.get(place.id) !== vis.key) {
      marker.setIcon(buildMarkerIcon(vis));
      markerKeyCache.set(place.id, vis.key);
    }
    return marker;
  }

  function updateSingleMarker(placeId) {
    const marker = markerCache.get(placeId);
    const place = state.placesById.get(placeId);
    if (!marker || !place) return;
    const vis = computeMarkerVisual(place, state.friends.length > 0);
    if (markerKeyCache.get(placeId) !== vis.key) {
      marker.setIcon(buildMarkerIcon(vis));
      markerKeyCache.set(placeId, vis.key);
    }
  }

  function computeFilteredIdSig(list) {
    let sum = 0;
    let xor = 0;
    for (let i = 0; i < list.length; i++) {
      const h = list[i]._idHash;
      sum = (sum + h) >>> 0;
      xor = (xor ^ h) >>> 0;
    }
    return `${list.length}:${friendsVersion}:${sum}:${xor}`;
  }

  function renderMapMarkers(force = false) {
    if (!clusterGroup) return;
    if (!isMapVisible()) {
      mapDirty = true;
      return;
    }
    const sig = computeFilteredIdSig(state.filteredPlaces);
    mapDirty = false;
    if (!force && sig === lastMapSetSig) {
      return;
    }
    lastMapSetSig = sig;
    clusterGroup.clearLayers();
    const markers = [];
    const hasFriends = state.friends.length > 0;

    for (const p of state.filteredPlaces) {
      if (!isRoutable(p) || typeof p.lat !== "number" || typeof p.lon !== "number") continue;
      markers.push(getOrCreateMarker(p, hasFriends));
    }

    clusterGroup.addLayers(markers);
  }

  function setVote(placeId, vote, card = null) {
    if (state.votes[placeId] === vote) {
      delete state.votes[placeId];
    } else {
      state.votes[placeId] = vote;
    }
    storageSet(STORAGE_KEYS.VOTES, state.votes);
    lastDistrictKey = "";
    if (state.filters.status !== "all" || state.filters.together) {
      applyFiltersAndRender(false);
      return;
    }
    renderStatusCounts();
    if (card && card.isConnected) {
      const hadFocus = card.contains(document.activeElement);
      const replacement = createPlaceListItem(state.placesById.get(placeId));
      card.replaceWith(replacement);
      if (hadFocus) replacement.querySelector(".star-btn").focus({preventScroll: true});
    } else renderPlaceList(false);
    updateSingleMarker(placeId);
  }

  function openPlaceDetail(placeId) {
    const place = state.placesById.get(placeId);
    if (!place) return;
    const meta = GROUP_META[place.grup] || GROUP_META["Diğer"];
    const myVote = state.votes[place.id] || "";
    const locText = scopeLocation(place);

    const DEPREM_YUMUSAK = ["Kahramanmaraş", "Adıyaman", "Gaziantep", "Osmaniye", "Malatya", "Kilis", "Adana", "Diyarbakır", "Şanlıurfa", "Elazığ"];
    const hatayWarn =
      place.city === "Hatay"
        ? `<div class="hatay-warning">⚠️ Şubat 2023 depremlerinden sonra bu bölgede birçok tarihi yapı hasar gördü veya kapalı. Gitmeden önce güncel durumu kontrol edin.</div>`
        : DEPREM_YUMUSAK.includes(place.city)
        ? `<div class="hatay-warning">⚠️ Bu bölge Şubat 2023 depremlerinden etkilendi; bazı tarihi yapılar hasarlı veya kapalı olabilir. Gitmeden önce güncel durumu kontrol edin.</div>`
        : "";

    const hiddenNote =
      place.gizli === "evet" && place.gizli_sebep
        ? `<div class="hidden-reason-tag" style="margin-bottom:8px;display:inline-block;">Gizli kayıt sebebi: ${escapeHtml(place.gizli_sebep)}</div>`
        : "";

    const photoHtml = place.image_url
      ? `<div class="detail-photo-wrap" id="detailPhotoWrap">
           <img src="${escapeHtml(place.image_url)}" alt="${escapeHtml(place.name)}" loading="lazy" referrerpolicy="no-referrer" onerror="document.getElementById('detailPhotoWrap').style.display='none'">
         </div>`
      : "";

    const donemText = place.donem
      ? place.donem_kaynagi === "metin tahmini"
        ? `${place.donem} (tahmini)`
        : place.donem
      : "";

    let friendsHtml = "";
    if (state.friends.length > 0) {
      const stats = getPlaceVoteStats(place.id);
      friendsHtml = `
        <div class="friends-votes-box">
          <strong>Ortak Durum (${stats.stars.length}/${stats.totalPeople} ⭐)</strong>
          ${stats.stars.length ? `<div>⭐ Gidelim: ${escapeHtml(stats.stars.join(", "))}</div>` : ""}
          ${stats.maybes.length ? `<div>🤔 Belki: ${escapeHtml(stats.maybes.join(", "))}</div>` : ""}
          ${stats.nos.length ? `<div>✖ İstemiyoruz: ${escapeHtml(stats.nos.join(", "))}</div>` : ""}
        </div>
      `;
    }

    const gmapsOpen = buildGoogleMapsPlaceUrl(place);
    const destinationId = place.google_place_id ? `&destination_place_id=${encodeURIComponent(place.google_place_id)}` : "";
    const gmapsDir = isRoutable(place) ? `https://www.google.com/maps/dir/?api=1&destination=${place.lat}%2C${place.lon}${destinationId}` : "";
    const wikiBtn = place.wikipedia_tr
      ? `<a href="${escapeHtml(place.wikipedia_tr)}" target="_blank" rel="noopener noreferrer" class="btn btn-outline btn-sm">📖 Vikipedi'de oku</a>`
      : "";

    const body = document.getElementById("detailBody");
    const gRatingChip = place.google_puan
      ? `<span class="meta-chip g-rating-chip" title="Arşiv Google Haritalar puanı; edinim tarihi doğrulanmadı">★ ${place.google_puan.toFixed(1).replace(".", ",")}${formatReviewCount(place.google_oy) ? ` (${formatReviewCount(place.google_oy)})` : ""}</span>`
      : "";
    body.innerHTML = `
      ${hatayWarn}
      ${hiddenNote}
      <h2 id="detailTitle" class="modal-title">${meta.icon} ${escapeHtml(place.name)}</h2>
      <div class="detail-meta">
        ${gRatingChip}
        <span class="meta-chip">${isRoutable(place) ? "📍 " : ""}${escapeHtml(locText)}</span>
        <span class="meta-chip">${escapeHtml(place.grup)} • ${escapeHtml(place.tur)}</span>
        ${isRoutable(place) ? `<span class="meta-chip">⏱️ ${escapeHtml(place.ziyaret_suresi)} (~${place.ziyaret_dk} dk)</span>` : ""}
        ${place.muzekart === "evet" ? `<span class="meta-chip" style="background:#fef3c7;color:#92400e;">🎫 Müzekart</span>` : ""}
        ${donemText ? `<span class="meta-chip">🏛️ ${escapeHtml(donemText)}</span>` : ""}
      </div>
      ${photoHtml}
      <div class="vote-actions">
        <button type="button" class="vote-btn ${myVote === "g" ? "active-g" : ""}" data-vote="g">⭐ Gideceğim</button>
        <button type="button" class="vote-btn ${myVote === "b" ? "active-b" : ""}" data-vote="b">🤔 Belki</button>
        <button type="button" class="vote-btn ${myVote === "x" ? "active-x" : ""}" data-vote="x">✖ İstemiyorum</button>
      </div>
      ${friendsHtml}
      <div class="detail-links">
        ${isRoutable(place) ? `<a href="${gmapsOpen}" target="_blank" rel="noopener noreferrer" class="btn btn-primary btn-sm">${place.google_place_id || place.google_cid ? "🗺️ Google Haritalar" : "📍 Konumu aç"}</a>
        <a href="${gmapsDir}" target="_blank" rel="noopener noreferrer" class="btn btn-outline btn-sm">🧭 Yol tarifi</a>
        <button id="detailShowOnMapBtn" type="button" class="btn btn-outline btn-sm">📍 Haritada göster</button>` : ""}
        ${(place.kultur_portali_url || []).map(url => `<a href="${escapeHtml(url)}" target="_blank" rel="noopener noreferrer" class="btn btn-outline btn-sm">Kültür Portalı’nda oku</a>`).join("")}
        ${wikiBtn}
      </div>
      <p class="detail-note">${isRoutable(place) ? "Açılış saati ve giriş bilgisi için Google Haritalar'a bakabilirsiniz." : "Alan kapsamı; tek ziyaret noktası değil. Konum, yakınlık ve rota kullanılmaz. Kaynağı inceleyebilirsiniz."}</p>
    `;

    body.querySelectorAll(".vote-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        setVote(place.id, btn.dataset.vote);
        openPlaceDetail(place.id);
      });
    });

    document.getElementById("detailShowOnMapBtn")?.addEventListener("click", () => {
      document.getElementById("detailModal").classList.add("hidden");
      setMobileView("map");
      if (map) {
        setMapViewport(() => map.setView([place.lat, place.lon], 15, { animate: true }));
      }
    });

    document.getElementById("detailModal").classList.remove("hidden");
  }

  // ---------- Paylaşım & Birlikte ----------
  function buildShareCode() {
    const g = [];
    const b = [];
    const x = [];
    for (const [id, v] of Object.entries(state.votes)) {
      const compactId = /^\d+$/.test(id) ? Number(id) : id;
      if (v === "g") g.push(compactId);
      else if (v === "b") b.push(compactId);
      else if (v === "x") x.push(compactId);
    }
    return encodeShareCode({
      v: 1,
      n: state.userName || "Gezgin",
      g,
      b,
      x,
    });
  }

  function openShareModal() {
    const code = buildShareCode();
    const link = `${location.origin}${location.pathname}#k=${code}`;
    const gCount = Object.values(state.votes).filter((v) => v === "g").length;
    const bCount = Object.values(state.votes).filter((v) => v === "b").length;

    document.getElementById("shareStats").textContent =
      `Gönderen: ${state.userName || "Gezgin"} • ⭐ ${gCount} Gideceğim, 🤔 ${bCount} Belki`;
    document.getElementById("shareLinkBox").value = link;

    const nativeBtn = document.getElementById("nativeShareBtn");
    if (navigator.share) {
      nativeBtn.classList.remove("hidden");
      nativeBtn.onclick = async () => {
        try {
          await navigator.share({
            title: "Türkiye Gezi Seçimlerim",
            text: `${state.userName || "Gezgin"} gezi seçimlerini paylaştı:`,
            url: link,
          });
        } catch {
          // Kullanıcı iptal etti
        }
      };
    } else {
      nativeBtn.classList.add("hidden");
    }

    document.getElementById("copyLinkBtn").onclick = () => copyText(link, "Bağlantı panoya kopyalandı!");
    document.getElementById("copyCodeBtn").onclick = () => copyText(code, "Kod panoya kopyalandı!");
    document.getElementById("shareModal").classList.remove("hidden");
  }

  function upsertFriend(friendData) {
    let idx = state.friends.findIndex((f) => foldTr(f.n) === foldTr(friendData.n));
    if (idx !== -1) {
      const guncelle = window.confirm(
        `"${friendData.n}" adlı biri zaten listede.\n\nTamam: o kişinin seçimlerini güncelle.\nİptal: farklı bir kişi olarak ekle (adın yanına (2) eklenir).`
      );
      if (!guncelle) {
        const base = friendData.n;
        let k = 2;
        while (state.friends.some((f) => foldTr(f.n) === foldTr(`${base} (${k})`))) k++;
        friendData.n = `${base} (${k})`;
        idx = -1;
      }
    }
    if (idx !== -1) {
      state.friends[idx] = friendData;
    } else {
      state.friends.push(friendData);
    }
    friendsVersion++;
    storageSet(STORAGE_KEYS.FRIENDS, state.friends);
    updateFriendsUI();
    applyFiltersAndRender();
    if (!document.getElementById("ortakModal").classList.contains("hidden")) renderOrtakTab();
    if (!state.extraLoaded) {
      const ids = [...friendData.g, ...friendData.b, ...friendData.x];
      if (ids.some((id) => !state.placesById.has(String(id)))) {
        ensureExtraPlacesLoaded().then(() => {
          applyFiltersAndRender();
          if (!document.getElementById("ortakModal").classList.contains("hidden")) renderOrtakTab();
        });
      }
    }
  }

  function updateFriendsUI() {
    const count = state.friends.length;
    for (const id of ["friendsBadge", "friendsMenuBadge"]) {
      const el = document.getElementById(id);
      if (!el) continue;
      if (count > 0) {
        el.textContent = count;
        el.classList.remove("hidden");
      } else {
        el.classList.add("hidden");
      }
    }
    document.getElementById("totalPeopleCount").textContent = count;

    const ortakOpt = document.querySelector('#planSource option[value="ortak"]');
    if (ortakOpt) {
      ortakOpt.disabled = count === 0;
      ortakOpt.textContent = count > 0 ? "Ortak liste" : "Ortak liste (arkadaş ekleyince)";
    }
  }

  function getOrtakPlaces(excludeAnyX = true, includeExtra = false) {
    const list = [];
    for (const p of state.places) {
      if (!includeExtra && isDefaultHidden(p)) continue;
      const stats = getPlaceVoteStats(p.id);
      if (stats.stars.length === 0) continue;
      if (excludeAnyX && stats.nos.length > 0) continue;
      list.push({ place: p, starsCount: stats.stars.length });
    }
    list.sort((a, b) => b.starsCount - a.starsCount || a.place.name.localeCompare(b.place.name, "tr"));
    return list.map((item) => item.place);
  }

  function renderOrtakTab() {
    const listEl = document.getElementById("friendsList");
    const controlsEl = document.getElementById("ortakControls");
    const ortakListEl = document.getElementById("ortakList");

    if (state.friends.length === 0) {
      listEl.innerHTML = `<p class="empty-hint">Henüz arkadaş eklenmedi. Seçimlerini paylaş veya arkadaşından gelen kodu ekle.</p>`;
      controlsEl.classList.add("hidden");
      ortakListEl.innerHTML = "";
      return;
    }

    listEl.innerHTML = "";
    for (let i = 0; i < state.friends.length; i++) {
      const f = state.friends[i];
      const pill = document.createElement("div");
      pill.className = "friend-pill";
      pill.innerHTML = `
        <span>👤 ${escapeHtml(f.n)} (⭐ ${f.g.length})</span>
        <button type="button" class="friend-remove" aria-label="${escapeHtml(f.n)} kişisini kaldır">✕</button>
      `;
      pill.querySelector(".friend-remove").addEventListener("click", () => {
        state.friends.splice(i, 1);
        friendsVersion++;
        storageSet(STORAGE_KEYS.FRIENDS, state.friends);
        updateFriendsUI();
        applyFiltersAndRender();
        renderOrtakTab();
      });
      listEl.appendChild(pill);
    }

    controlsEl.classList.remove("hidden");
    const excludeAnyX = document.getElementById("excludeAnyX").checked;
    const places = getOrtakPlaces(excludeAnyX);

    ortakListEl.innerHTML = "";
    if (places.length === 0) {
      ortakListEl.innerHTML = `<li class="empty-hint">Ortak ⭐ verilmiş yer henüz yok.</li>`;
      return;
    }
    const frag = document.createDocumentFragment();
    for (const p of places) {
      frag.appendChild(createPlaceListItem(p, true));
    }
    ortakListEl.appendChild(frag);
  }

  // ---------- Plan ve Dışa Aktar ----------
  function getPlanSourcePlaces() {
    const source = document.getElementById("planSource").value;
    const includeExtra = document.getElementById("includeExtraPlan").checked;
    let picked;
    if (source === "ortak" && state.friends.length > 0) {
      const excludeAnyX = document.getElementById("excludeAnyX").checked;
      picked = getOrtakPlaces(excludeAnyX, includeExtra);
    } else picked = state.places.filter((p) => state.votes[p.id] === "g");
    return picked.filter(p => isRoutable(p) && (includeExtra || !isExtraRecord(p)));
  }

  function orderNearestNeighbor(places, startId) {
    if (places.length <= 1) return [...places];
    const remaining = [...places];
    let startIdx = remaining.findIndex((p) => p.id === startId);
    if (startIdx === -1) {
      startIdx = 0;
      for (let i = 1; i < remaining.length; i++) {
        if (remaining[i].lon < remaining[startIdx].lon) startIdx = i;
      }
    }
    const ordered = [remaining.splice(startIdx, 1)[0]];
    while (remaining.length > 0) {
      const last = ordered[ordered.length - 1];
      let bestIdx = 0;
      let bestDist = Infinity;
      for (let i = 0; i < remaining.length; i++) {
        const d = haversineKm(last.lat, last.lon, remaining[i].lat, remaining[i].lon);
        if (d < bestDist) {
          bestDist = d;
          bestIdx = i;
        }
      }
      ordered.push(remaining.splice(bestIdx, 1)[0]);
    }
    return ordered;
  }

  function buildCityPlans() {
    const selected = getPlanSourcePlaces();
    const byCity = new Map();
    for (const p of selected) {
      if (!byCity.has(p.city)) byCity.set(p.city, []);
      byCity.get(p.city).push(p);
    }

    const maxDays = Math.max(1, parseInt(document.getElementById("planDays").value, 10) || 3);
    const dailyMinutes = Math.max(60, (parseInt(document.getElementById("planHours").value, 10) || 9) * 60);

    const cityPlans = [];
    for (const [city, items] of [...byCity.entries()].sort((a, b) => a[0].localeCompare(b[0], "tr"))) {
      const ordered = orderNearestNeighbor(items, state.planStartByCity[city]);
      const days = [];
      let currentDay = { stops: [], visitMin: 0, travelMin: 0 };

      for (let i = 0; i < ordered.length; i++) {
        const stop = ordered[i];
        let legTravel = 0;
        if (currentDay.stops.length > 0) {
          const prev = currentDay.stops[currentDay.stops.length - 1];
          const km = haversineKm(prev.lat, prev.lon, stop.lat, stop.lon);
          legTravel = Math.round(km * 1.3);
        }
        const wouldTotal = currentDay.visitMin + currentDay.travelMin + stop.ziyaret_dk + legTravel;
        if (currentDay.stops.length > 0 && wouldTotal > dailyMinutes && days.length + 1 < maxDays) {
          days.push(currentDay);
          currentDay = { stops: [stop], visitMin: stop.ziyaret_dk, travelMin: 0 };
        } else {
          currentDay.stops.push(stop);
          currentDay.visitMin += stop.ziyaret_dk;
          currentDay.travelMin += legTravel;
        }
      }
      if (currentDay.stops.length > 0) days.push(currentDay);

      const totalVisitMin = ordered.reduce((acc, p) => acc + p.ziyaret_dk, 0);
      cityPlans.push({ city, ordered, days, totalVisitMin });
    }
    return cityPlans;
  }

  function buildGoogleMapsLinks(stops) {
    if (!stops || stops.length === 0 || stops.some(p => !isRoutable(p))) return [];
    if (stops.length === 1) {
      const s = stops[0];
      return [{ label: `Haritada aç (${s.name})`, url: buildGoogleMapsPlaceUrl(s) }];
    }

    const links = [];
    let startIdx = 0;
    let part = 1;
    while (startIdx < stops.length - 1) {
      const endIdx = Math.min(startIdx + 9, stops.length - 1);
      const chunk = stops.slice(startIdx, endIdx + 1);
      const origin = `${chunk[0].lat},${chunk[0].lon}`;
      const dest = `${chunk[chunk.length - 1].lat},${chunk[chunk.length - 1].lon}`;
      let url = `https://www.google.com/maps/dir/?api=1&origin=${origin}&destination=${dest}`;
      if (chunk.length > 2) {
        const wps = chunk.slice(1, -1).map((p) => `${p.lat},${p.lon}`).join("%7C");
        url += `&waypoints=${wps}`;
      }
      const label =
        stops.length <= 10
          ? `🗺️ Google Haritalar Rota (${stops.length} durak)`
          : `🗺️ ${part}. Bölüm (${startIdx + 1}–${endIdx + 1})`;
      links.push({ label, url });
      if (endIdx === stops.length - 1) break;
      startIdx = endIdx;
      part++;
    }
    return links;
  }

  function renderPlanTab() {
    const container = document.getElementById("planContent");
    const cityPlans = buildCityPlans();
    const scopedFavorites = state.places.some(p => p._scope && state.votes[p.id] === "g");
    if (cityPlans.length === 0) {
      container.innerHTML = `<p class="empty-hint">${scopedFavorites ? "Alan kayıtları favorilerde kalır; rota planına eklenmez." : "Plan oluşturmak için en az bir yeri ⭐ olarak işaretle."}</p>`;
      return;
    }

    container.innerHTML = scopedFavorites ? '<p class="empty-hint">Alan kayıtları favorilerde kalır; rota planına eklenmez.</p>' : "";
    for (const cp of cityPlans) {
      const card = document.createElement("div");
      card.className = "plan-city-card";

      const optionsHtml = cp.ordered
        .map(
          (p) =>
            `<option value="${escapeHtml(p.id)}" ${p.id === cp.ordered[0].id ? "selected" : ""}>${escapeHtml(p.name)}</option>`
        )
        .join("");

      const daysHtml = cp.days
        .map((d, idx) => {
          const visitH = (d.visitMin / 60).toFixed(1).replace(".0", "");
          const stopsLi = d.stops
            .map((s) => `<li>${escapeHtml(s.name)} <span class="muted-hint">(${escapeHtml(s.ziyaret_suresi)})</span></li>`)
            .join("");
          return `
            <div class="plan-day-box">
              <div class="plan-day-title">${idx + 1}. Gün: ~${visitH} saat ziyaret + kabaca ~${d.travelMin} dk yol</div>
              <ol class="plan-stop-list">${stopsLi}</ol>
            </div>
          `;
        })
        .join("");

      const gmapsLinks = buildGoogleMapsLinks(cp.ordered)
        .map(
          (l) =>
            `<a href="${l.url}" target="_blank" rel="noopener noreferrer" class="btn btn-outline btn-sm">${escapeHtml(l.label)}</a>`
        )
        .join("");

      card.innerHTML = `
        <div class="plan-city-head">
          <h3 class="plan-city-title">${escapeHtml(cp.city)}</h3>
          <span class="plan-city-stats">${cp.ordered.length} yer • ${formatDuration(cp.totalVisitMin)}</span>
        </div>
        <div class="plan-start-row">
          <label>Başlangıç:</label>
          <select class="select-sm city-start-select">${optionsHtml}</select>
        </div>
        ${daysHtml}
        <div class="plan-gmaps-links">${gmapsLinks}</div>
      `;

      card.querySelector(".city-start-select").addEventListener("change", (e) => {
        state.planStartByCity[cp.city] = e.target.value;
        renderPlanTab();
      });

      container.appendChild(card);
    }
  }

  function downloadFile(filename, content, mimeType) {
    const blob = new Blob([content], { type: mimeType });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
  }

  function exportKml() {
    const cityPlans = buildCityPlans();
    if (cityPlans.length === 0) {
      showToast("Dışa aktarılacak ⭐ yer yok.");
      return;
    }

    const folders = cityPlans
      .map((cp) => {
        const placemarks = cp.ordered
          .map((p) => {
            const gmaps = buildGoogleMapsPlaceUrl(p);
            const desc = `${p.tur} | Süre: ${p.ziyaret_suresi} | Harita: ${gmaps}`;
            return `      <Placemark>
        <name>${escapeXml(p.name)}</name>
        <description>${escapeXml(desc)}</description>
        <Point><coordinates>${p.lon},${p.lat},0</coordinates></Point>
      </Placemark>`;
          })
          .join("\n");
        return `    <Folder>
      <name>${escapeXml(cp.city)}</name>
${placemarks}
    </Folder>`;
      })
      .join("\n");

    const kml = `<?xml version="1.0" encoding="UTF-8"?>
<kml xmlns="http://www.opengis.net/kml/2.2">
  <Document>
    <name>Türkiye Gezi Planı</name>
${folders}
  </Document>
</kml>`;

    downloadFile("turkiye-gezi-plani.kml", kml, "application/vnd.google-earth.kml+xml;charset=utf-8");
    showToast("KML dosyası indirildi!");
  }

  function exportCsv() {
    const cityPlans = buildCityPlans();
    if (cityPlans.length === 0) {
      showToast("Dışa aktarılacak ⭐ yer yok.");
      return;
    }
    // Excel/Calc may interpret even quoted strings as formulas.
    const csvCell = (val) => {
      let value = String(val ?? "");
      if (typeof val !== "number" && (/^[\t\r\n]/.test(value) ||
          /^[\s\u0000-\u001f\u007f]*[=+\-@＝＋－＠]/.test(value))) {
        value = "'" + value;
      }
      return `"${value.replace(/"/g, '""')}"`;
    };
    const rows = [["İl", "İlçe", "Ad", "Grup", "Tür", "Süre", "Dakika", "Enlem", "Boylam", "Google Haritalar"]];
    for (const cp of cityPlans) {
      for (const p of cp.ordered) {
        rows.push([
          p.city,
          p.district,
          p.name,
          p.grup,
          p.tur,
          p.ziyaret_suresi,
          p.ziyaret_dk,
          p.lat,
          p.lon,
          buildGoogleMapsCoordUrl(p),
        ]);
      }
    }
    const csvContent = "\uFEFF" + rows.map((r) => r.map(csvCell).join(",")).join("\r\n");
    downloadFile("turkiye-gezi-plani.csv", csvContent, "text/csv;charset=utf-8");
    showToast("CSV dosyası indirildi!");
  }

  function copyPlanText() {
    const cityPlans = buildCityPlans();
    if (cityPlans.length === 0) {
      showToast("Kopyalanacak ⭐ yer yok.");
      return;
    }
    const lines = [];
    for (const cp of cityPlans) {
      lines.push(`=== ${cp.city} (${cp.ordered.length} yer, ${formatDuration(cp.totalVisitMin)}) ===`);
      cp.ordered.forEach((p, idx) => {
        lines.push(`${idx + 1}. ${p.name} (${p.ziyaret_suresi}) - ${buildGoogleMapsPlaceUrl(p)}`);
      });
      lines.push("");
    }
    copyText(lines.join("\n"), "Gezi listesi panoya kopyalandı!");
  }

  async function copyText(text, successMsg) {
    try {
      await navigator.clipboard.writeText(text);
      showToast(successMsg);
    } catch {
      const ta = document.createElement("textarea");
      ta.value = text;
      document.body.appendChild(ta);
      ta.select();
      document.execCommand("copy");
      ta.remove();
      showToast(successMsg);
    }
  }

  function handleIncomingHash() {
    if (!location.hash || !location.hash.includes("k=")) return;
    try {
      const friend = decodeShareCode(location.hash);
      history.replaceState(null, "", location.pathname + location.search);
      const ok = window.confirm(
        `${friend.n}'in seçimlerini ekle? (${friend.g.length} Gideceğim, ${friend.b.length} Belki)`
      );
      if (ok) {
        upsertFriend(friend);
        showToast(`${friend.n} eklendi!`);
      }
    } catch {
      history.replaceState(null, "", location.pathname + location.search);
      showToast("Paylaşım bağlantısı okunamadı.");
    }
  }

  // ---------- Yürünebilir Kümeler ----------
  function kumeKapat(yenile = true) {
    state.kumeSet = null;
    state.kumeInfo = null;
    document.getElementById("kumeBanner").classList.add("hidden");
    if (kumeCircle && map) {
      map.removeLayer(kumeCircle);
      kumeCircle = null;
    }
    if (yenile) applyFiltersAndRender();
  }

  function kumeSec(c) {
    if (!Array.isArray(c.ids) || c.ids.some(id => scopeAreas.has(String(id)))) return;
    state.kumeSet = new Set(c.ids);
    state.kumeInfo = c;
    document.getElementById("kumeModal").classList.add("hidden");
    document.getElementById("kumeBannerText").textContent =
      `🚶 ${c.ad} · ${c.n} yer · yürüyüş ${formatDuration(c.yuruyus_dk)}`;
    document.getElementById("kumeBanner").classList.remove("hidden");
    applyFiltersAndRender();
    if (map) {
      if (kumeCircle) map.removeLayer(kumeCircle);
      kumeCircle = L.circle([c.lat, c.lon], { radius: c.r, color: "#e08a00", weight: 2, fillOpacity: 0.08 }).addTo(map);
      const bounds = kumeCircle.getBounds();
      setMapViewport(() => map.fitBounds(bounds, { padding: [30, 30], maxZoom: 17 }));
    }
  }

  function kumeListele() {
    const ul = document.getElementById("kumeList");
    const q = foldTr(document.getElementById("kumeSearch").value || "");
    let liste = state.kumeler.map((c) => {
      let d = null;
      if (state.nearby.active && state.nearby.lat !== null) d = haversineKm(state.nearby.lat, state.nearby.lon, c.lat, c.lon);
      return { c, d };
    });
    if (state.filters.cities.size) liste = liste.filter((x) => state.filters.cities.has(x.c.city));
    if (q) liste = liste.filter((x) => foldTr(x.c.ad + " " + x.c.city + " " + (x.c.district || "")).includes(q));
    if (state.nearby.active && state.nearby.lat !== null) {
      if (state.nearby.radiusKm > 0) liste = liste.filter((x) => x.d <= state.nearby.radiusKm);
      liste.sort((a, b) => a.d - b.d);
    } else {
      liste.sort((a, b) => b.c.skor - a.c.skor);
    }
    const toplam = liste.length;
    liste = liste.slice(0, 80);
    if (!liste.length) {
      ul.innerHTML = '<li class="empty-hint" style="padding:10px">Bu süzgeçle küme bulunamadı.</li>';
      return;
    }
    ul.innerHTML =
      liste
        .map((x, i) => {
          const c = x.c;
          const mz = c.mzk ? ` · 🎫 ${c.mzk}` : "";
          const dist = x.d !== null ? ` · ${x.d.toFixed(1)} km` : "";
          const yer = c.district ? `${c.city} / ${c.district}` : c.city;
          return `<li class="kume-item" data-i="${i}"><div class="kume-title">${escapeHtml(c.ad)}</div>
            <div class="kume-sub">${escapeHtml(yer)} · ${c.n} yer · yürüyüş ${formatDuration(c.yuruyus_dk)} · önemli yerler ${formatDuration(c.ziyaret_dk)}${mz}${dist}</div></li>`;
        })
        .join("") + (toplam > 80 ? `<li class="empty-hint" style="padding:10px">+${toplam - 80} küme daha var, aramayı daralt.</li>` : "");

    ul.querySelectorAll(".kume-item").forEach((li) => {
      li.addEventListener("click", () => kumeSec(liste[Number(li.dataset.i)].c));
    });
  }

  async function initKume() {
    state.kumeler = [];
    state.kumeSet = null;
    const btn = document.getElementById("kumeBtn");
    try {
      const res = await fetch("./data/kumeler.json");
      if (!res.ok) throw new Error("yok");
      state.kumeler = (await res.json()).filter(c => Array.isArray(c.ids) && !c.ids.some(id => scopeAreas.has(String(id))));
      if (!state.kumeler.length) btn.classList.add("hidden");
    } catch {
      btn.classList.add("hidden");
    }
    btn.addEventListener("click", () => {
      kumeListele();
      document.getElementById("kumeModal").classList.remove("hidden");
    });
    document.getElementById("kumeSearch").addEventListener("input", kumeListele);
    document.getElementById("kumeClearBtn").addEventListener("click", () => kumeKapat(true));
  }

  // ---------- Sol Gezinti & Rehber Menüsü ----------
  const SLUG_TR_MAP = {
    "ç": "c", "ğ": "g", "ı": "i", "ö": "o", "ş": "s", "ü": "u",
    "Ç": "C", "Ğ": "G", "İ": "I", "Ö": "O", "Ş": "S", "Ü": "U",
    "â": "a", "î": "i", "û": "u", "Â": "A", "Î": "I", "Û": "U",
  };

  function slugParca(s) {
    const mapped = String(s || "").trim().replace(/[çğıöşüÇĞİÖŞÜâîûÂÎÛ]/g, (c) => SLUG_TR_MAP[c] || c);
    return mapped.replace(/[^A-Za-z0-9]+/g, "-").replace(/^-+|-+$/g, "") || "diger";
  }

  function pySortKey(s) {
    return String(s || "").replace(/İ/g, "i").replace(/I/g, "ı").toLowerCase();
  }

  function cmpCodepoint(a, b) {
    const ka = pySortKey(a);
    const kb = pySortKey(b);
    return ka < kb ? -1 : ka > kb ? 1 : 0;
  }

  let guideIndexCache = null;
  let navTouchedExpanded = false;
  const navExpandedCities = new Set();

  function getGuideIndex() {
    if (guideIndexCache) return guideIndexCache;
    const vis = state.places.filter((p) => !p.gizli && p.onem !== "dusuk");
    const byIl = new Map();
    for (const p of vis) {
      if (!p.city) continue;
      let entry = byIl.get(p.city);
      if (!entry) {
        entry = { n: 0, dist: new Map() };
        byIl.set(p.city, entry);
      }
      entry.n += 1;
      for (const d of districtMemberships(p)) if (d !== UNKNOWN_DISTRICT) entry.dist.set(d, (entry.dist.get(d) || 0) + 1);
    }

    const items = [];
    const byIlMap = new Map();
    let totalDistricts = 0;

    for (const il of [...byIl.keys()].sort(cmpCodepoint)) {
      const info = byIl.get(il);
      const ilSlug = slugParca(il);
      const ilFile = `${ilSlug}.html`;
      const usedSlugs = new Set();
      const districts = [];
      const distMap = new Map();

      for (const d of [...info.dist.keys()].sort(cmpCodepoint)) {
        const baseSlug = `${ilSlug}-${slugParca(d)}`;
        let s = baseSlug;
        let say = 2;
        while (usedSlugs.has(s)) {
          s = `${baseSlug}-${say}`;
          say += 1;
        }
        usedSlugs.add(s);
        const file = `${s}.html`;
        const dObj = { name: d, folded: foldTr(d), file, n: info.dist.get(d) };
        districts.push(dObj);
        distMap.set(d, dObj);
      }

      districts.sort((a, b) => a.name.localeCompare(b.name, "tr"));
      totalDistricts += districts.length;
      const ilObj = { name: il, folded: foldTr(il), file: ilFile, n: info.n, districts, distMap };
      items.push(ilObj);
      byIlMap.set(il, ilObj);
    }

    items.sort((a, b) => a.name.localeCompare(b.name, "tr"));
    guideIndexCache = { items, byIlMap, totalProvinces: items.length, totalDistricts };
    const metaEl = document.getElementById("navTotalMeta");
    if (metaEl) metaEl.textContent = `${items.length} İl · ${totalDistricts} İlçe →`;
    return guideIndexCache;
  }

  function renderNavContextLink() {
    const slot = document.getElementById("navContextLink");
    if (!slot) return;
    if (state.filters.cities.size !== 1) {
      slot.classList.add("hidden");
      slot.innerHTML = "";
      return;
    }
    const idx = getGuideIndex();
    const [il] = state.filters.cities;
    const ilObj = idx.byIlMap.get(il);
    if (!ilObj) {
      slot.classList.add("hidden");
      slot.innerHTML = "";
      return;
    }
    let href = `./rehberler/${ilObj.file}`;
    let label = `${il} Rehberini Aç`;
    if (state.filters.districts.size === 1) {
      const [ilce] = state.filters.districts;
      const dObj = ilObj.distMap.get(ilce);
      if (dObj) {
        href = `./rehberler/${dObj.file}`;
        label = `${ilce} (${il}) Rehberi`;
      }
    }
    slot.innerHTML = `<a class="nav-context-link" href="${escapeHtml(href)}"><span>📍 ${escapeHtml(label)}</span><span aria-hidden="true">→</span></a>`;
    slot.classList.remove("hidden");
  }

  function renderNavGuideList(rawQuery) {
    const listEl = document.getElementById("navGuideList");
    if (!listEl) return;
    const idx = getGuideIndex();
    const fq = foldTr((rawQuery || "").trim());

    if (!fq && !navTouchedExpanded && state.filters.cities.size === 1) {
      const [il] = state.filters.cities;
      navExpandedCities.add(il);
    }

    const htmlParts = [];
    for (const ilObj of idx.items) {
      const ilHit = !fq || ilObj.folded.includes(fq);
      const distHits = fq ? ilObj.districts.filter((d) => d.folded.includes(fq)) : [];
      if (fq && !ilHit && distHits.length === 0) continue;

      const isExpanded = fq ? distHits.length > 0 || (ilHit && ilObj.districts.length > 0 && idx.items.filter((x) => x.folded.includes(fq)).length <= 3) : navExpandedCities.has(ilObj.name);
      const shownDistricts = fq && !ilHit ? distHits : ilObj.districts;

      const toggleBtn = ilObj.districts.length
        ? `<button type="button" class="nav-prov-toggle" data-nav-prov="${escapeHtml(ilObj.name)}" aria-expanded="${isExpanded ? "true" : "false"}">${ilObj.districts.length} ${isExpanded ? "▴" : "▾"}</button>`
        : "";

      const distHtml = isExpanded && shownDistricts.length
        ? `<div class="nav-dist-list">${shownDistricts
            .map((d) => {
              const hitCls = fq && d.folded.includes(fq) ? " hit" : "";
              return `<a class="nav-dist-link${hitCls}" href="./rehberler/${escapeHtml(d.file)}">${escapeHtml(d.name)} <span>(${d.n})</span></a>`;
            })
            .join("")}</div>`
        : "";

      htmlParts.push(
        `<div class="nav-prov-item">` +
          `<div class="nav-prov-row">` +
            `<a class="nav-prov-link" href="./rehberler/${escapeHtml(ilObj.file)}">` +
              `<span>${escapeHtml(ilObj.name)}</span>` +
              `<span class="nav-cnt">${ilObj.n}</span>` +
            `</a>` +
            toggleBtn +
          `</div>` +
          distHtml +
        `</div>`
      );
    }

    listEl.innerHTML = htmlParts.length
      ? htmlParts.join("")
      : `<p class="empty-hint" style="padding:10px 4px;">Eşleşen il veya ilçe bulunamadı.</p>`;
  }

  function openNavDrawer() {
    const drawer = document.getElementById("navDrawer");
    const openBtn = document.getElementById("openNavBtn");
    if (!drawer || drawer.open) return;
    drawer.showModal();
    drawer.setAttribute("aria-hidden", "false");
    if (openBtn) openBtn.setAttribute("aria-expanded", "true");
    renderNavContextLink();
    const searchEl = document.getElementById("navGuideSearch");
    renderNavGuideList(searchEl ? searchEl.value : "");
  }

  function closeNavDrawer() {
    const drawer = document.getElementById("navDrawer");
    const openBtn = document.getElementById("openNavBtn");
    if (!drawer) return;
    if (drawer.open) drawer.close();
    drawer.setAttribute("aria-hidden", "true");
    if (openBtn) openBtn.setAttribute("aria-expanded", "false");
  }

  // ---------- Olay Bağlantıları ----------
  function bindEvents() {
    // Mobil Liste <-> Harita geçişi (üst çubuk)
    document.getElementById("viewListBtn").addEventListener("click", () => setMobileView("list"));
    document.getElementById("viewMapBtn").addEventListener("click", () => setMobileView("map"));
    document.getElementById("desktopMapBtn").addEventListener("click", () => setDesktopMapOpen(!document.getElementById("app").classList.contains("desktop-map-open")));

    // Arama (220 ms debounce)
    const searchInput = document.getElementById("searchInput");
    const clearSearchBtn = document.getElementById("clearSearchBtn");
    let searchDebounceTimer = null;
    searchInput.addEventListener("input", () => {
      const val = searchInput.value;
      clearSearchBtn.classList.toggle("hidden", !val);
      clearTimeout(searchDebounceTimer);
      searchDebounceTimer = setTimeout(() => {
        state.filters.search = val;
        applyFiltersAndRender();
      }, 220);
    });
    clearSearchBtn.addEventListener("click", () => {
      clearTimeout(searchDebounceTimer);
      searchInput.value = "";
      state.filters.search = "";
      clearSearchBtn.classList.add("hidden");
      applyFiltersAndRender();
    });

    // İl / İlçe (üst şerit + süzgeç çekmecesi senkron)
    document.getElementById("ilSelect").addEventListener("change", (e) => selectCity(e.target.value, true));
    document.getElementById("filterCitySelect").addEventListener("change", (e) => selectCity(e.target.value, true));
    document.getElementById("ilceSelect").addEventListener("change", (e) => selectDistrict(e.target.value));
    document.getElementById("filterDistrictSelect").addEventListener("change", (e) => selectDistrict(e.target.value));

    // Hızlı şerit hapları
    document.getElementById("favQuickBtn").addEventListener("click", () => {
      state.filters.status = state.filters.status === "g" ? "all" : "g";
      applyFiltersAndRender();
    });

    // Süzgeç çekmecesi modalı
    const filtersModal = document.getElementById("filtersModal");
    filtersModal.querySelectorAll("details.filter-details").forEach((details) => {
      const summary = details.querySelector("summary");
      const syncExpanded = () => summary.setAttribute("aria-expanded", String(details.open));
      details.addEventListener("toggle", syncExpanded);
      syncExpanded();
    });
    document.getElementById("toggleFiltersBtn").addEventListener("click", () => {
      filtersModal.classList.remove("hidden");
      if (filterDrawerDirty) {
        renderFilterDrawerOptions();
        filterDrawerDirty = false;
      }
    });
    document.getElementById("applyFiltersBtn").addEventListener("click", () => {
      if (document.documentElement.dataset.layout === "desktop") {
        document.getElementById("placeList").scrollIntoView({block:"start"});
      } else filtersModal.classList.add("hidden");
    });

    let resizeTimer = null;
    window.addEventListener("resize", () => {
      clearTimeout(resizeTimer);
      resizeTimer = setTimeout(() => {
        if (document.documentElement.dataset.layout === "desktop" && filterDrawerDirty && state.places.length) {
          renderFilterDrawerOptions();
          filterDrawerDirty = false;
        }
        if (map && isMapVisible()) {
          refreshMapViewport();
          if (mapDirty) renderMapMarkers(false);
        }
      }, 150);
    });

    const resetAllFilters = () => {
      clearTimeout(searchDebounceTimer);
      state.filters.search = "";
      document.getElementById("searchInput").value = "";
      document.getElementById("clearSearchBtn").classList.add("hidden");
      state.filters.status = "all";
      state.filters.districts.clear();
      persistLocationPreference();
      state.filters.groups.clear();
      state.filters.durations.clear();
      state.filters.periods.clear();
      state.filters.together = "";
      state.filters.minRating = 0;
      state.filters.minReviews = 0;
      state.filters.sort = state.nearby.active ? "yakin" : "puan";
      state.filters.showUnimportantMounds = false;
      state.filters.showHidden = false;
      state.filters.onlyMuzekart = false;
      if (state.kumeSet) kumeKapat(false);
      document.getElementById("minRatingSelect").value = "0";
      document.getElementById("minReviewsSelect").value = "0";
      document.getElementById("sortSelect").value = state.filters.sort;
      document.getElementById("onlyMuzekart").checked = false;
      document.getElementById("showUnimportantMounds").checked = false;
      document.getElementById("showHiddenRecords").checked = false;
      applyFiltersAndRender();
    };
    document.getElementById("resetFiltersBtn").addEventListener("click", resetAllFilters);
    document.getElementById("clearFiltersInlineBtn").addEventListener("click", resetAllFilters);

    // Çekmece içi süre, birlikte ve anahtarlar
    document.querySelectorAll("#durationChips .chip").forEach((btn) => {
      btn.addEventListener("click", () => {
        const k = btn.dataset.dur;
        if (state.filters.durations.has(k)) state.filters.durations.delete(k);
        else state.filters.durations.add(k);
        applyFiltersAndRender();
      });
    });
    document.querySelectorAll("#togetherFiltersGroup .chip").forEach((btn) => {
      btn.addEventListener("click", () => {
        const val = btn.dataset.together;
        state.filters.together = state.filters.together === val ? "" : val;
        applyFiltersAndRender();
      });
    });
    document.getElementById("onlyMuzekart").addEventListener("change", (e) => {
      state.filters.onlyMuzekart = e.target.checked;
      applyFiltersAndRender();
    });
    document.getElementById("showUnimportantMounds").addEventListener("change", (e) => {
      state.filters.showUnimportantMounds = e.target.checked;
      if (e.target.checked && !state.extraLoaded) {
        ensureExtraPlacesLoaded().then(() => applyFiltersAndRender());
        return;
      }
      applyFiltersAndRender();
    });
    document.getElementById("showHiddenRecords").addEventListener("change", (e) => {
      state.filters.showHidden = e.target.checked;
      if (e.target.checked && !state.extraLoaded) {
        ensureExtraPlacesLoaded().then(() => applyFiltersAndRender());
        return;
      }
      applyFiltersAndRender();
    });
    document.getElementById("minRatingSelect").addEventListener("change", (e) => {
      state.filters.minRating = parseFloat(e.target.value) || 0;
      applyFiltersAndRender();
    });
    document.getElementById("minReviewsSelect").addEventListener("change", (e) => {
      state.filters.minReviews = parseInt(e.target.value, 10) || 0;
      applyFiltersAndRender();
    });
    document.getElementById("sortSelect").addEventListener("change", (e) => {
      const val = e.target.value;
      if (val === "yakin" && !state.nearby.active) {
        e.target.value = state.filters.sort;
        startNearby(false);
        return;
      }
      state.filters.sort = val;
      applyFiltersAndRender();
    });

    // Yakınımda
    const nearbyBtn = document.getElementById("nearbyBtn");
    const radiusSelect = document.getElementById("radiusSelect");
    const clearNearbyBtn = document.getElementById("clearNearbyBtn");
    const nearbyMsg = document.getElementById("nearbyMsg");

    function clearNearby() {
      state.nearby.active = false;
      state.nearby.lat = null;
      state.nearby.lon = null;
      if (state.filters.sort === "yakin") state.filters.sort = "puan";
      radiusSelect.classList.add("hidden");
      clearNearbyBtn.classList.add("hidden");
      nearbyMsg.textContent = "";
      if (userLocMarker && map) {
        map.removeLayer(userLocMarker);
        userLocMarker = null;
      }
      applyFiltersAndRender();
    }

    function startNearby(silent) {
      if (!navigator.geolocation) {
        if (!silent) showToast("Tarayıcı konum özelliğini desteklemiyor.");
        return;
      }
      nearbyMsg.textContent = "Konum alınıyor...";
      navigator.geolocation.getCurrentPosition(
        (pos) => {
          state.nearby.active = true;
          state.nearby.lat = pos.coords.latitude;
          state.nearby.lon = pos.coords.longitude;
          if (!silent || state.filters.sort === "puan") {
            state.filters.sort = "yakin";
          }
          const istenen = parseInt(radiusSelect.value, 10) || 0;
          const sayi = (km) => {
            state.nearby.radiusKm = km;
            return state.places.filter((p) => matchesBaseFilters(p)).length;
          };
          const adaylar =
            istenen === 0 ? [0] : [istenen, 60, 0].filter((c, n, arr) => arr.indexOf(c) === n && (c === 0 || c >= istenen));
          let secilen = adaylar[adaylar.length - 1];
          for (const c of adaylar) {
            if (sayi(c) > 0) {
              secilen = c;
              break;
            }
          }
          state.nearby.radiusKm = secilen;
          radiusSelect.value = String(secilen);
          radiusSelect.classList.remove("hidden");
          clearNearbyBtn.classList.remove("hidden");
          nearbyMsg.textContent = secilen === 0 ? "Yakından uzağa" : `${secilen} km içinde`;
          if (map) {
            if (userLocMarker) map.removeLayer(userLocMarker);
            userLocMarker = L.circleMarker([state.nearby.lat, state.nearby.lon], {
              radius: 8,
              color: "#0f766e",
              fillColor: "#14b8a6",
              fillOpacity: 0.9,
            }).addTo(map);
            const center = [state.nearby.lat, state.nearby.lon];
            setMapViewport(() => map.setView(center, secilen === 0 ? 8 : 10));
          }
          applyFiltersAndRender();
        },
        () => {
          nearbyMsg.textContent = "";
          if (!silent) showToast("Konum izni verilmedi.");
        },
        { enableHighAccuracy: false, timeout: 8000 }
      );
    }

    nearbyBtn.addEventListener("click", () => {
      if (state.nearby.active) clearNearby();
      else startNearby(false);
    });
    clearNearbyBtn.addEventListener("click", clearNearby);
    radiusSelect.addEventListener("change", () => {
      state.nearby.radiusKm = parseInt(radiusSelect.value, 10) || 0;
      nearbyMsg.textContent = state.nearby.radiusKm === 0 ? "Yakından uzağa" : `${state.nearby.radiusKm} km içinde`;
      applyFiltersAndRender();
    });
    state.startNearby = startNearby;

    // Sol Menü & Rehber Çekmecesi
    const openNavBtn = document.getElementById("openNavBtn");
    const closeNavBtn = document.getElementById("closeNavBtn");
    const navDrawer = document.getElementById("navDrawer");
    const navGuideSearch = document.getElementById("navGuideSearch");
    const navGuideSearchClear = document.getElementById("navGuideSearchClear");
    const navGuideList = document.getElementById("navGuideList");
    let navSearchTimer = null;

    if (openNavBtn) {
      openNavBtn.addEventListener("click", openNavDrawer);
    }
    if (closeNavBtn) {
      closeNavBtn.addEventListener("click", closeNavDrawer);
    }
    if (navDrawer) {
      navDrawer.addEventListener("cancel", (event) => { event.preventDefault(); closeNavDrawer(); });
      navDrawer.addEventListener("close", () => {
        navDrawer.setAttribute("aria-hidden", "true");
        if (openNavBtn) openNavBtn.setAttribute("aria-expanded", "false");
      });
      navDrawer.addEventListener("click", (event) => {
        if (event.target !== navDrawer) return;
        const rect = navDrawer.getBoundingClientRect();
        if (event.clientX < rect.left || event.clientX > rect.right || event.clientY < rect.top || event.clientY > rect.bottom) closeNavDrawer();
      });
    }
    if (navGuideSearch) {
      navGuideSearch.addEventListener("input", () => {
        const val = navGuideSearch.value;
        if (navGuideSearchClear) navGuideSearchClear.classList.toggle("hidden", !val);
        clearTimeout(navSearchTimer);
        navSearchTimer = setTimeout(() => renderNavGuideList(val), 120);
      });
    }
    if (navGuideSearchClear) {
      navGuideSearchClear.addEventListener("click", () => {
        clearTimeout(navSearchTimer);
        if (navGuideSearch) navGuideSearch.value = "";
        navGuideSearchClear.classList.add("hidden");
        renderNavGuideList("");
      });
    }
    if (navGuideList) {
      navGuideList.addEventListener("click", (e) => {
        const btn = e.target.closest(".nav-prov-toggle");
        if (!btn) return;
        const prov = btn.dataset.navProv;
        if (!prov) return;
        navTouchedExpanded = true;
        if (navExpandedCities.has(prov)) navExpandedCities.delete(prov);
        else navExpandedCities.add(prov);
        renderNavGuideList(navGuideSearch ? navGuideSearch.value : "");
      });
    }
    document.querySelectorAll("[data-nav-action]").forEach((btn) => btn.addEventListener("click", closeNavDrawer));

    document.getElementById("openPlanBtn").addEventListener("click", () => {
      renderPlanTab();
      document.getElementById("planModal").classList.remove("hidden");
    });
    document.getElementById("openOrtakBtn").addEventListener("click", () => {
      renderOrtakTab();
      document.getElementById("ortakModal").classList.remove("hidden");
    });

    // İsim düzenleme
    document.getElementById("editNameBtn").addEventListener("click", () => {
      document.getElementById("nameInput").value = state.userName || "";
      document.getElementById("nameModal").classList.remove("hidden");
    });
    document.getElementById("saveNameBtn").addEventListener("click", () => {
      const val = document.getElementById("nameInput").value.trim() || "Gezgin";
      state.userName = val;
      storageSet(STORAGE_KEYS.NAME, val);
      document.getElementById("userNameDisplay").textContent = val;
      document.getElementById("nameModal").classList.add("hidden");
      showToast(`Adın "${val}" olarak kaydedildi.`);
    });
    document.getElementById("skipNameBtn").addEventListener("click", () => {
      document.getElementById("nameModal").classList.add("hidden");
    });

    // Paylaş & İçe aktar
    document.getElementById("shareBtn").addEventListener("click", openShareModal);
    const openImport = () => {
      document.getElementById("importInput").value = "";
      document.getElementById("importError").classList.add("hidden");
      document.getElementById("importModal").classList.remove("hidden");
    };
    document.getElementById("importBtn").addEventListener("click", openImport);
    document.getElementById("importBtnInline").addEventListener("click", openImport);

    document.getElementById("importConfirmBtn").addEventListener("click", () => {
      const errEl = document.getElementById("importError");
      try {
        const friend = decodeShareCode(document.getElementById("importInput").value);
        const ok = window.confirm(
          `${friend.n}'in seçimlerini ekle? (${friend.g.length} Gideceğim, ${friend.b.length} Belki)`
        );
        if (ok) {
          upsertFriend(friend);
          document.getElementById("importModal").classList.add("hidden");
          showToast(`${friend.n} eklendi!`);
        }
      } catch {
        errEl.textContent = "Kod geçersiz görünüyor. Lütfen eksiksiz yapıştırdığından emin ol.";
        errEl.classList.remove("hidden");
      }
    });

    // Ortak liste & Plan kontrolleri
    document.getElementById("excludeAnyX").addEventListener("change", renderOrtakTab);
    document.getElementById("ortakToPlanBtn").addEventListener("click", () => {
      document.getElementById("ortakModal").classList.add("hidden");
      document.getElementById("planSource").value = "ortak";
      renderPlanTab();
      document.getElementById("planModal").classList.remove("hidden");
    });
    document.getElementById("planSource").addEventListener("change", renderPlanTab);
    document.getElementById("includeExtraPlan").addEventListener("change", renderPlanTab);
    document.getElementById("planDays").addEventListener("input", renderPlanTab);
    document.getElementById("planHours").addEventListener("input", renderPlanTab);
    document.getElementById("exportKmlBtn").addEventListener("click", exportKml);
    document.getElementById("exportCsvBtn").addEventListener("click", exportCsv);
    document.getElementById("copyTextBtn").addEventListener("click", copyPlanText);

    // Modal kapatma
    document.querySelectorAll("[data-close]").forEach((el) => {
      el.addEventListener("click", () => {
        document.getElementById(el.dataset.close).classList.add("hidden");
      });
    });
  }

  async function init() {
    initMap();
    bindEvents();

    document.getElementById("userNameDisplay").textContent = state.userName || "Gezgin";
    updateFriendsUI();

    try {
      const [res, scopeRes] = await Promise.all([fetch(PLACES_DATA_URL), fetch(SCOPE_DATA_URL)]);
      if (!res.ok || !scopeRes.ok) throw new Error("Veri yüklenemedi");
      const [raw, scopeRaw] = await Promise.all([res.json(), scopeRes.json()]);
      scopeAreas = parseScopeAreas(scopeRaw);
      state.places = decoratePlaces(raw);
      for (const p of state.places) {
        state.placesById.set(p.id, p);
      }
      restoreLocationPreference();
      populateCitySelects();
      applyFiltersAndRender();
      if (state.filters.cities.size) fitFilteredPlaces(state.filters.districts.size ? 13 : 12);
      initKumePromise = initKume();
      handleIncomingHash();

      const hasMissingVoteId =
        Object.keys(state.votes).some((id) => !state.placesById.has(id)) ||
        state.friends.some((f) => [...f.g, ...f.b, ...f.x].some((id) => !state.placesById.has(String(id))));
      if (hasMissingVoteId) {
        ensureExtraPlacesLoaded().then(() => {
          renderStatusCounts();
          if (state.filters.status !== "all" || state.filters.together || state.filters.showHidden || state.filters.showUnimportantMounds) {
            applyFiltersAndRender();
          }
        });
      }
    } catch {
      document.getElementById("listSummary").textContent = "Veri yüklenirken hata oluştu.";
      showToast("yerler.json yüklenemedi. Sayfayı yenileyin.");
    }

    if ("serviceWorker" in navigator) {
      navigator.serviceWorker.register("./sw.js", {updateViaCache: "none"}).then(reg => reg.update()).catch(() => {});
    }
  }

  window.__GEZI_APP__ = {
    foldTr,
    encodeShareCode,
    decodeShareCode,
    getState: () => state,
  };


  async function fetchFreshArray(path) {
    const response = await fetch(path, {cache: "reload", headers: {"X-Gezi-Refresh": "1"}});
    if (!response.ok) throw new Error("Güncel veri alınamadı.");
    const data = await response.json();
    if (!Array.isArray(data)) throw new Error("Beklenmeyen veri biçimi.");
    return data;
  }

  async function refreshPlaces() {
    if (refreshPromise) return refreshPromise;
    const status = document.getElementById("pull-refresh-status");
    status.hidden = false;
    status.textContent = "Veriler yenileniyor…";
    refreshPromise = (async () => {
      try {
        if (initKumePromise) await initKumePromise;
        if (extraLoadPromise) await extraLoadPromise;
        let loadExtra = state.extraLoaded || state.filters.showHidden || state.filters.showUnimportantMounds ||
          Object.keys(state.votes).some(id => !state.placesById.has(id));
        let [main, extra, clusters, scopeRaw] = await Promise.all([
          fetchFreshArray(PLACES_DATA_URL),
          loadExtra ? fetchFreshArray("./data/yerler_diger.json") : Promise.resolve([]),
          fetchFreshArray("./data/kumeler.json"),
          fetchFreshArray(SCOPE_DATA_URL)
        ]);
        if (!loadExtra && (state.extraLoaded || extraLoadPromise || state.filters.showHidden || state.filters.showUnimportantMounds)) {
          if (extraLoadPromise) await extraLoadPromise;
          extra = await fetchFreshArray("./data/yerler_diger.json");
          loadExtra = true;
        }
        if (!main.length || main.concat(extra).some(p => !p || !p.id || typeof p.name !== "string" ||
            typeof p.city !== "string" || !Number.isFinite(p.lat) || !Number.isFinite(p.lon))) {
          throw new Error("Yer verisi geçersiz.");
        }
        const nextScope = parseScopeAreas(scopeRaw);
        const places = decoratePlaces(main.concat(extra), nextScope);
        const byId = new Map(places.map(p => [p.id, p]));
        if (byId.size !== places.length || clusters.some(c => !c || !Array.isArray(c.ids))) {
          throw new Error("Tekrarlanan yer veya geçersiz küme.");
        }
        clusters = clusters.filter(c => !c.ids.some(id => nextScope.has(String(id))));
        const oldCluster = state.kumeInfo;
        const sameCluster = oldCluster && clusters.find(c => c.id === oldCluster.id &&
          c.ids.length === oldCluster.ids.length && c.ids.every(id => state.kumeSet.has(id)));
        scopeAreas = nextScope;
        state.places = places;
        state.placesById = byId;
        state.extraLoaded = loadExtra;
        extraLoadPromise = null;
        state.kumeler = clusters;
        document.getElementById("kumeBtn").classList.toggle("hidden", !clusters.length);
        markerCache.clear();
        markerKeyCache.clear();
        lastMapSetSig = "";
        lastDistrictKey = "";
        if (oldCluster) {
          if (sameCluster) kumeSec(sameCluster);
          else { kumeKapat(false); showToast("Küme değişti; yeniden seçebilirsin."); }
        }
        applyFiltersAndRender();
        if (automaticMapViewport && state.filters.cities.size) fitFilteredPlaces(state.filters.districts.size ? 13 : 12);
        status.textContent = "Veriler güncellendi.";
      } catch {
        status.textContent = "Güncellenemedi; mevcut veriler korunuyor.";
      } finally {
        setTimeout(() => { if (!refreshPromise) status.hidden = true; }, 2200);
        refreshPromise = null;
      }
    })();
    return refreshPromise;
  }

  // Mobile uses document scrolling; desktop keeps the result-list scroller.
  // One pull gesture refreshes data without losing active filters or votes.
  function setupPullRefresh() {
    const list = document.getElementById("placeList");
    const status = document.getElementById("pull-refresh-status");
    const mobile = () => document.documentElement.dataset.layout === "mobile";
    const scrollTop = () => window.scrollY;
    const modalOpen = () => document.querySelector(".modal:not(.hidden):not([data-desktop-filter]),#navDrawer[open]");
    let start = null, distance = 0;
    document.addEventListener("touchstart", (event) => {
      if (refreshPromise || event.touches.length !== 1 || scrollTop() > 0 || modalOpen() ||
          !(event.target instanceof Element) || !event.target.closest("#app") ||
          event.target.closest(".map-wrap,button,input,select,a") ||
          (!mobile() && !list.contains(event.target))) { start = null; return; }
      start = { x: event.touches[0].clientX, y: event.touches[0].clientY };
      distance = 0;
    }, { passive: true });
    document.addEventListener("touchmove", (event) => {
      if (!start) return;
      if (event.touches.length !== 1 || scrollTop() > 0 || modalOpen()) { start = null; status.hidden = true; return; }
      const dy = event.touches[0].clientY - start.y, dx = event.touches[0].clientX - start.x;
      if (Math.abs(dx) > Math.abs(dy)) { start = null; status.hidden = true; return; }
      distance = dy;
      status.hidden = dy < 30;
      if (dy >= 30) status.textContent = dy >= 100 ? "Yenilemek için bırak" : "Yenilemek için aşağı çek";
    }, { passive: true });
    document.addEventListener("touchend", () => {
      if (!start) return;
      if (distance >= 100 && scrollTop() <= 0 && !modalOpen()) refreshPlaces();
      else status.hidden = true;
      start = null; distance = 0;
    }, { passive: true });
    document.addEventListener("touchcancel", () => {
      if (!start) return;
      start = null; distance = 0; status.hidden = true;
    }, { passive: true });
  }
  document.addEventListener("DOMContentLoaded", () => { setupPullRefresh(); init(); });
})();

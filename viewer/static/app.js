// Trip viewer map: numbered stops, grid-reference rails, the trip's driving line and the day's legs.
(() => {
  const data = window.TRIP_MAP;
  if (!data || !window.L) return;
  const focusDay = window.FOCUS_DAY;
  const css = getComputedStyle(document.documentElement);
  const color = (v) => css.getPropertyValue(v).trim();
  const byId = Object.fromEntries(data.stops.map((s) => [s.id, s]));
  const focusIds = new Set(focusDay ? data.days[String(focusDay)] || [] : []);
  const mapcol = document.getElementById("mapcol");
  const mapEl = document.getElementById("map");
  const openBtn = document.getElementById("mapopen");
  const closeBtn = document.getElementById("mapclose");
  const KIND_RANK = { base: 0, transit: 1, info: 2, sight: 3 };
  const desktopMap = () => mapcol && !mapcol.classList.contains("overlay-only") &&
    window.matchMedia("(min-width: 1024px)").matches;

  let map = null;
  let frame = () => {};
  const markers = {};

  const dayLink = (n) => window.DAY_URL.replace(/00$/, String(n).padStart(2, "0"));

  function popupHtml(s) {
    const days = s.days.length
      ? `Day${s.days.length > 1 ? "s" : ""} ${s.days.map((d) => `<a href="${dayLink(d)}">${d}</a>`).join(", ")} · `
      : "";
    const gmaps = `https://www.google.com/maps/search/?api=1&query=${s.lat},${s.lon}`;
    return `<div class="pop-h"><span class="mk-stop k-${s.kind} on">${s.num}</span>${s.name}</div>` +
      (s.note ? `<div class="pop-n">${s.note}</div>` : "") +
      `<div class="pop-d">${days}grid ${s.grid} · <a href="#place=${s.id}">Details</a> · ` +
      `<a href="${gmaps}" target="_blank" rel="noopener">Google Maps</a></div>`;
  }

  // ---- grid: lines on the map, letters and numbers on rails fixed to its edges ----
  const rails = { top: document.createElement("div"), left: document.createElement("div") };
  rails.top.className = "rail rail-top";
  rails.left.className = "rail rail-left";

  function drawGrid() {
    const b = data.bounds;
    const style = { color: color("--ink"), weight: 1, opacity: 0.3, interactive: false };
    const cols = data.cols.length, rows = data.rows;
    const dLon = (b.e - b.w) / cols, dLat = (b.n - b.s) / rows;
    for (let i = 0; i <= cols; i++) L.polyline([[b.s, b.w + i * dLon], [b.n, b.w + i * dLon]], style).addTo(map);
    for (let j = 0; j <= rows; j++) L.polyline([[b.n - j * dLat, b.w], [b.n - j * dLat, b.e]], style).addTo(map);
    mapEl.appendChild(rails.top);
    mapEl.appendChild(rails.left);
    const place = () => {
      const size = map.getSize();
      const mid = map.getCenter();
      const tops = [], lefts = [];
      for (let i = 0; i < cols; i++) {
        const x0 = map.latLngToContainerPoint([mid.lat, b.w + i * dLon]).x;
        const x1 = map.latLngToContainerPoint([mid.lat, b.w + (i + 1) * dLon]).x;
        const lo = Math.max(x0, 24), hi = Math.min(x1, size.x);
        if (hi - lo > 18) tops.push(`<span style="left:${(lo + hi) / 2}px">${data.cols[i]}</span>`);
      }
      for (let j = 0; j < rows; j++) {
        const y0 = map.latLngToContainerPoint([b.n - j * dLat, mid.lng]).y;
        const y1 = map.latLngToContainerPoint([b.n - (j + 1) * dLat, mid.lng]).y;
        const lo = Math.max(y0, 24), hi = Math.min(y1, size.y);
        if (hi - lo > 18) lefts.push(`<span style="top:${(lo + hi) / 2}px">${j + 1}</span>`);
      }
      rails.top.innerHTML = tops.join("");
      rails.left.innerHTML = lefts.join("");
    };
    map.on("move zoom resize", place);
    place();
  }

  // ---- markers: push overlapping stops apart, with a leader line back to the true spot ----
  function layoutMarkers() {
    const MIN = 32;
    const pts = data.stops.map((s) => {
      const p = map.latLngToContainerPoint([s.lat, s.lon]);
      return { s, x0: p.x, y0: p.y, x: p.x, y: p.y, w: s.kind === "base" ? 0.25 : 1 };
    });
    for (let it = 0; it < 80; it++) {
      let moved = false;
      for (let i = 0; i < pts.length; i++) {
        for (let j = i + 1; j < pts.length; j++) {
          const a = pts[i], b = pts[j];
          let dx = b.x - a.x, dy = b.y - a.y;
          let d = Math.hypot(dx, dy);
          if (d >= MIN) continue;
          if (d < 0.01) { dx = Math.cos(i + j); dy = Math.sin(i + j); d = 1; }
          const push = (MIN - d) / 2 + 0.5;
          const wa = a.w / (a.w + b.w), wb = b.w / (a.w + b.w);
          a.x -= (dx / d) * push * 2 * wa; a.y -= (dy / d) * push * 2 * wa;
          b.x += (dx / d) * push * 2 * wb; b.y += (dy / d) * push * 2 * wb;
          moved = true;
        }
      }
      if (!moved) break;
    }
    pts.forEach((pt) => {
      const el = markers[pt.s.id].getElement();
      if (!el) return;
      const wrap = el.querySelector(".mk-wrap");
      const dx = Math.round(pt.x - pt.x0), dy = Math.round(pt.y - pt.y0);
      wrap.style.setProperty("--dx", `${dx}px`);
      wrap.style.setProperty("--dy", `${dy}px`);
      wrap.style.setProperty("--len", `${Math.hypot(dx, dy)}px`);
      wrap.style.setProperty("--ang", `${Math.atan2(dy, dx)}rad`);
      wrap.classList.toggle("fanned", Math.hypot(dx, dy) > 4);
    });
  }

  // ---- routes (OSRM, cached; straight lines if it fails) ----
  async function route(ids) {
    const pts = ids.map((id) => byId[id]).filter(Boolean);
    const dedup = pts.filter((p, i) => i === 0 || p.id !== pts[i - 1].id);
    if (dedup.length < 2) return null;
    const coords = dedup.map((p) => `${p.lon},${p.lat}`).join(";");
    const key = "osrm2:" + coords;
    try {
      const cached = localStorage.getItem(key);
      if (cached) return JSON.parse(cached);
    } catch (_) { /* storage unavailable */ }
    const straight = { line: dedup.map((p) => [p.lat, p.lon]), km: null, min: null };
    try {
      const r = await fetch(`https://router.project-osrm.org/route/v1/driving/${coords}?overview=full&geometries=geojson`);
      const j = await r.json();
      if (j.code !== "Ok") return straight;
      const res = {
        line: j.routes[0].geometry.coordinates.map(([lon, lat]) => [lat, lon]),
        km: j.routes[0].distance / 1000, min: j.routes[0].duration / 60,
      };
      try { localStorage.setItem(key, JSON.stringify(res)); } catch (_) { /* full */ }
      return res;
    } catch (_) {
      return straight;
    }
  }

  function showDrive(r) {
    const cell = document.getElementById("drive");
    if (!cell || !r || r.km == null) return;
    const h = Math.floor(r.min / 60), m = Math.round(r.min % 60);
    document.getElementById("drive-val").textContent =
      `${h ? `${h} h ${String(m).padStart(2, "0")}` : `${m} min`} · ${Math.round(r.km)} km`;
    cell.hidden = false;
  }

  async function drawRoutes() {
    const days = Object.keys(data.days).sort((a, b) => a - b);
    const res = await Promise.all(days.map((d) => route(data.days[d])));
    res.forEach((r) => {
      if (!r) return;
      L.polyline(r.line, { color: "#c99c12", weight: 8, opacity: 0.9, interactive: false }).addTo(map);
      L.polyline(r.line, { color: color("--yellow"), weight: 5, interactive: false }).addTo(map);
    });
    if (focusDay) {
      const r = res[days.indexOf(String(focusDay))];
      if (r) {
        L.polyline(r.line, { color: color("--ink"), weight: 8, interactive: false }).addTo(map);
        L.polyline(r.line, { color: color("--red"), weight: 5, interactive: false }).addTo(map);
        showDrive(r);
      }
    }
  }

  function init() {
    if (map) return;
    map = L.map(mapEl, { zoomControl: false, scrollWheelZoom: true, zoomSnap: 0.25 });
    L.control.zoom({
      position: "topright",
      zoomInText: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 5v14M5 12h14"/></svg>',
      zoomOutText: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14"/></svg>',
    }).addTo(map);
    L.control.scale({ imperial: false, position: "bottomleft", maxWidth: 140 }).addTo(map);
    L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
      maxZoom: 18,
      attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
    }).addTo(map);
    data.stops.forEach((s) => {
      const on = !focusDay || focusIds.has(s.id);
      const icon = L.divIcon({
        className: "",
        html: `<div class="mk-wrap"><span class="mk-lead"></span><span class="mk-pin"></span>` +
          `<div class="mk-stop k-${s.kind}${on && focusDay ? " on" : ""}" data-stop="${s.id}">${s.num}</div></div>`,
        iconSize: [28, 28], iconAnchor: [14, 14], popupAnchor: [0, -14],
      });
      markers[s.id] = L.marker([s.lat, s.lon], {
        icon, title: `${s.num} ${s.name}`,
        zIndexOffset: (on ? 500 : 0) + (4 - (KIND_RANK[s.kind] ?? 3)) * 50,
      }).addTo(map).bindPopup(popupHtml(s), {
        closeButton: true,
      });
    });
    const fit = focusDay && focusIds.size
      ? [...focusIds].map((id) => byId[id]).filter(Boolean).map((s) => [s.lat, s.lon])
      : data.stops.map((s) => [s.lat, s.lon]);
    frame = () => {
      if (fit.length === 1) map.setView(fit[0], 11);
      else map.fitBounds(fit, { padding: [64, 64], maxZoom: 11 });
    };
    map.on("zoomend viewreset", layoutMarkers);
    frame();
    drawGrid();
    layoutMarkers();
    window.addEventListener("load", () => { map.invalidateSize(); frame(); }, { once: true });
    drawRoutes();
  }

  function openOverlay() {
    document.body.classList.add("map-open");
    const first = !map;
    init();
    setTimeout(() => { map.invalidateSize(); if (first) frame(); layoutMarkers(); }, 40);
    closeBtn && closeBtn.focus({ preventScroll: true });
  }
  function closeOverlay() {
    document.body.classList.remove("map-open");
    openBtn && openBtn.focus({ preventScroll: true });
  }

  function showStop(id) {
    const s = byId[id];
    if (!s) return;
    if (!desktopMap()) openOverlay(); else init();
    setTimeout(() => {
      map.invalidateSize();
      map.flyTo([s.lat, s.lon], Math.max(map.getZoom(), 11), { duration: 0.8 });
      map.once("moveend", () => {
        markers[id].openPopup();
        const el = mapEl.querySelector(`.mk-stop[data-stop="${id}"]`);
        if (el) { el.classList.add("flash"); setTimeout(() => el.classList.remove("flash"), 700); }
      });
    }, 60);
  }

  window.showStop = showStop;
  if (desktopMap()) init();
  window.matchMedia("(min-width: 1024px)").addEventListener("change", () => {
    if (desktopMap()) { document.body.classList.remove("map-open"); init(); setTimeout(() => map.invalidateSize(), 40); }
  });
  // Day pages on a phone: fetch the drive totals even before the map is opened.
  if (!desktopMap() && focusDay) route(data.days[String(focusDay)] || []).then(showDrive);
  openBtn && openBtn.addEventListener("click", openOverlay);
  closeBtn && closeBtn.addEventListener("click", closeOverlay);
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && document.body.classList.contains("map-open") &&
        !document.body.classList.contains("place-open")) closeOverlay();
  });
  document.querySelectorAll(".stop-ref").forEach((b) => b.addEventListener("click", () => showStop(b.dataset.stop)));
})();

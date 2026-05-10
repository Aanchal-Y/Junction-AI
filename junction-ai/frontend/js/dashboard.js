/* ═══════════════════════════════════════════════════════════
   JUNCTION AI · Dashboard
   - protected (requires JWT)
   - listens for city-changed event, swaps junction list/metrics/map smoothly
   - polls junction snapshot every 1s, detail every 6s, metrics every 5s
   ═══════════════════════════════════════════════════════════ */

if (!requireAuth()) { /* redirected */ }

const TOMTOM_KEY_CACHE = "ja_tomtom_key";

const state = {
  city: Cities.get(),
  junctions: [],
  currentJid: null,
  detail: null,
  metrics: null,
  cars: [],
  emergencyDir: "N",
  emergencyOn: false,
  forecastSeries: [],
  tomtomKey: localStorage.getItem(TOMTOM_KEY_CACHE) || "",
  map: null,
  markers: [],
  mapReady: false,
  trafficVisible: true,
  pendingMapCenter: null,
};

// ─── Init ──────────────────────────────────────────────────────────────
async function init() {
  // Hydrate sidebar profile
  const u = Auth.user || {};
  document.getElementById("sideName").textContent = u.username || "—";
  document.getElementById("sideEmail").textContent = u.email || "—";
  document.getElementById("sideAvatar").textContent = getInitials(u.username || u.email);

  document.getElementById("navLogout").addEventListener("click", () => {
    Auth.logout();
    Toast.success("Signed out");
    setTimeout(() => { window.location.href = "/"; }, 600);
  });

  // Run verify + config in parallel — map can boot the moment we have the key.
  const verifyP = API.verify().catch(err => { state.authFailed = true; });
  const configP = API.config().then(cfg => {
    const key = (cfg.tomtom_key || "").trim();
    if (key && key !== state.tomtomKey) {
      state.tomtomKey = key;
      localStorage.setItem(TOMTOM_KEY_CACHE, key);
    }
  }).catch(() => {});

  bindEmergency();
  bindSidebarJumps();
  bindSaveCurrent();
  bindMapControls();

  await verifyP;
  if (state.authFailed) return;
  // Don't block on configP — if the key is cached we can render the map immediately.

  // City changes
  window.addEventListener("city-changed", (e) => {
    state.city = e.detail.key;
    onCityChange();
  });

  // First load
  await loadCity();

  // Poll loops
  setInterval(refreshSnapshot, 1000);
  setInterval(refreshDetail, 6000);
  setInterval(refreshMetrics, 5000);
  setInterval(refreshOverview, 8000);
  setInterval(loadSidebar, 15000);

  // Continuous animation
  requestAnimationFrame(animate);
}

// ─── City switching ────────────────────────────────────────────────────
async function onCityChange() {
  // Fade transition on key panels
  ["junctionUl", "dashMain"].forEach(id => {
    const el = document.getElementById(id);
    if (el) {
      el.classList.remove("fade-swap");
      void el.offsetWidth;  // restart animation
      el.classList.add("fade-swap");
    }
  });
  await loadCity();
}

async function loadCity() {
  document.getElementById("kpiCity").textContent = Cities.name(state.city);
  document.getElementById("cityNetTitle").textContent = Cities.name(state.city);

  // Fetch junctions
  let resp;
  try {
    resp = await API.cityJunctions(state.city);
  } catch (err) {
    Toast.error(`Failed to load ${state.city}: ${err.message}`);
    return;
  }
  state.junctions = resp.junctions;
  document.getElementById("kpiJunctions").textContent = resp.junctions.length;
  document.getElementById("junctionCount").textContent = resp.junctions.length;
  state.currentJid = resp.junctions[0]?.id || null;

  // Boot the map as soon as we know where to centre it.
  // If the TomTom key is still in flight we stash the centre and fire on arrival.
  state.pendingMapCenter = { center: resp.center, zoom: resp.zoom };
  initOrCenterMap(resp.center, resp.zoom);

  // Fire all data refreshes in parallel — don't gate the map on them.
  loadSidebar();
  Promise.all([refreshOverview(), refreshDetail(), refreshMetrics()]).catch(() => {});
}

// ─── Junction list ─────────────────────────────────────────────────────
async function refreshOverview() {
  let data;
  try { data = await API.cityOverview(state.city); }
  catch { return; }

  const ul = document.getElementById("junctionUl");
  ul.innerHTML = data.junctions.map(j => `
    <li data-jid="${j.id}" class="${j.id === state.currentJid ? 'active' : ''}">
      <span class="j-status j-status--${j.status}"></span>
      <span class="j-name">${j.name}</span>
      <span class="j-density">${Math.round(j.avg_density * 100)}%</span>
    </li>
  `).join("");

  ul.querySelectorAll("li").forEach(li => {
    li.addEventListener("click", () => {
      state.currentJid = li.dataset.jid;
      ul.querySelectorAll("li").forEach(x => x.classList.remove("active"));
      li.classList.add("active");
      refreshDetail();

      // Track recent search (per-user, scoped server-side by JWT)
      const j = state.junctions.find(x => x.id === li.dataset.jid);
      if (j) {
        trackSearch({ query: j.name, lat: j.lat, lon: j.lon });
      }

      // Pan map
      if (state.map && j) {
        state.map.flyTo({ center: [j.lon, j.lat], zoom: 15, duration: 1200 });
      }
    });
  });

  updateMapMarkers(data.junctions);
}

// ─── Junction detail ───────────────────────────────────────────────────
async function refreshDetail() {
  if (!state.currentJid) return;
  let d;
  try { d = await API.junction(state.city, state.currentJid); }
  catch { return; }
  state.detail = d;

  // Header
  document.getElementById("jcName").textContent = d.name;
  document.getElementById("jcCoords").textContent =
    `${d.lat.toFixed(4)}°N  ${d.lon.toFixed(4)}°E  ·  ${d.city_name}`;
  const statusEl = document.getElementById("jcStatus");
  statusEl.textContent = d.status;
  statusEl.dataset.status = d.status;

  // Meters
  ["N", "E", "S", "W"].forEach(dir => {
    const v = d.densities[dir] || 0;
    document.getElementById(`meter${dir}`).style.width = `${v * 100}%`;
    document.getElementById(`meter${dir}Val`).textContent = `${Math.round(v * 100)}%`;
  });

  // Signal plan
  const p = d.signal_plan;
  document.getElementById("nsSec").textContent = `${p.green_NS}s`;
  document.getElementById("ewSec").textContent = `${p.green_EW}s`;
  document.getElementById("cycleSec").textContent = `${p.cycle}s`;
  document.getElementById("confidence").textContent = `${Math.round((p.confidence||0)*100)}%`;
  document.getElementById("reason").textContent = p.reason || "—";
  const total = (p.green_NS + p.green_EW) || 1;
  document.getElementById("nsBar").style.width = `${(p.green_NS / total) * 100}%`;
  document.getElementById("ewBar").style.width = `${(p.green_EW / total) * 100}%`;

  // Forecast
  const f = d.forecast;
  document.getElementById("fcNow").textContent = Math.round(f.now * 100);
  document.getElementById("fc5").textContent = Math.round(f.in_5min * 100);
  document.getElementById("fc10").textContent = Math.round(f.in_10min * 100);
  document.getElementById("fc15").textContent = Math.round(f.in_15min * 100);
  document.getElementById("forecastTrend").textContent = (f.trend || "stable").toUpperCase();
  document.getElementById("forecastTrend").dataset.trend = f.trend || "stable";

  state.forecastSeries = f.series || [];
  state.forecastFuture = [f.in_5min, f.in_10min, f.in_15min];
  drawForecast();

  // Emergency UI
  state.emergencyOn = !!d.emergency_active;
  state.emergencyDir = d.emergency_direction || state.emergencyDir;
  document.querySelectorAll(".dir-btn").forEach(b => {
    b.classList.toggle("active", b.dataset.dir === state.emergencyDir);
  });
  const eBtn = document.getElementById("emergencyBtn");
  eBtn.classList.toggle("active", state.emergencyOn);
  document.getElementById("emergencyLabel").textContent =
    state.emergencyOn ? "GREEN WAVE ACTIVE" : "PRE-EMPT GREEN WAVE";
  document.getElementById("emergencyPanel").classList.toggle("active", state.emergencyOn);

  drawJunction();
}

async function refreshSnapshot() {
  if (!state.currentJid) return;
  try {
    const s = await API.junctionSnapshot(state.city, state.currentJid);
    if (state.detail) {
      state.detail.current_phase = s.current_phase;
      state.detail.phase_elapsed = s.phase_elapsed;
      state.detail.signal_plan = s.signal_plan;
    }
  } catch {}
}

async function refreshMetrics() {
  let m;
  try { m = await API.cityMetrics(state.city); }
  catch { return; }
  state.metrics = m;
  document.getElementById("kpiThroughput").textContent = m.throughput_per_hour;
  document.getElementById("kpiAiWait").textContent = `${m.ai_wait_avg}s`;
  document.getElementById("kpiSaved").textContent = `${m.saved_pct}%`;
}

// ─── Sidebar (saved + recent) ──────────────────────────────────────────
async function loadSidebar() {
  // Saved
  try {
    const { locations } = await API.savedLocations();
    const list = document.getElementById("savedList");
    if (!locations.length) {
      list.innerHTML = '<li class="empty">No saved spots yet</li>';
    } else {
      list.innerHTML = locations.map(l => `
        <li data-lat="${l.lat}" data-lon="${l.lon}" data-id="${l._id}">
          <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M19 21l-7-5-7 5V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2z"/></svg>
          <span style="flex:1; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;">${escapeHtml(l.name)}</span>
        </li>
      `).join("");
      list.querySelectorAll("li").forEach(li => {
        li.addEventListener("click", () => {
          if (state.map) {
            state.map.flyTo({ center: [+li.dataset.lon, +li.dataset.lat], zoom: 15 });
          }
        });
      });
    }
  } catch {}

  // Recent
  try {
    const { searches } = await API.recentSearches();
    const list = document.getElementById("recentList");
    if (!searches.length) {
      list.innerHTML = '<li class="empty">No recent activity</li>';
    } else {
      list.innerHTML = searches.slice(0, 8).map(s => `
        <li data-lat="${s.lat || ''}" data-lon="${s.lon || ''}">
          <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>
          <span style="flex:1; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;">${escapeHtml(s.query)}</span>
        </li>
      `).join("");
      list.querySelectorAll("li").forEach(li => {
        li.addEventListener("click", () => {
          if (li.dataset.lat && state.map) {
            state.map.flyTo({ center: [+li.dataset.lon, +li.dataset.lat], zoom: 15 });
          }
        });
      });
    }
  } catch {}
}

// Awaited so loadSidebar runs after the insert lands (was racy on a 500ms timeout).
async function trackSearch(entry) {
  try { await API.addSearch(entry); } catch {}
  loadSidebar();
}

function bindSidebarJumps() {
  document.getElementById("navSavedJump")?.addEventListener("click", () => {
    document.getElementById("savedSection")?.scrollIntoView({ behavior: "smooth", block: "center" });
  });
  document.getElementById("navHistJump")?.addEventListener("click", () => {
    document.getElementById("historySection")?.scrollIntoView({ behavior: "smooth", block: "center" });
  });
}

function bindSaveCurrent() {
  document.getElementById("saveCurrentBtn")?.addEventListener("click", async () => {
    if (!state.detail) return Toast.error("No junction selected");
    try {
      await API.saveLocation({
        name: `${state.detail.name} · ${state.detail.city_name}`,
        lat: state.detail.lat, lon: state.detail.lon,
        city: state.city,
      });
      Toast.success("Location saved");
      loadSidebar();
    } catch (err) { Toast.error(err.message); }
  });
}

// ─── Emergency ─────────────────────────────────────────────────────────
function bindEmergency() {
  document.querySelectorAll(".dir-btn").forEach(b => {
    b.addEventListener("click", () => {
      state.emergencyDir = b.dataset.dir;
      document.querySelectorAll(".dir-btn").forEach(x => x.classList.toggle("active", x === b));
    });
  });

  document.getElementById("emergencyBtn").addEventListener("click", async () => {
    if (!state.currentJid) return;
    state.emergencyOn = !state.emergencyOn;
    try {
      await API.emergency(state.city, state.currentJid, {
        active: state.emergencyOn,
        direction: state.emergencyDir,
      });
      Toast[state.emergencyOn ? "info" : "success"](
        state.emergencyOn
          ? `Green wave: ${state.emergencyDir} approach`
          : "Emergency cleared"
      );
      refreshDetail();
    } catch (err) { Toast.error(err.message); }
  });

  // --- AUTOMATIC EMERGENCY SIMULATOR ---
  let dirIndex = 0;
  const directions = ["N", "E", "S", "W"];
  setInterval(async () => {
    if (!state.currentJid) return;
    
    // Pick the next direction
    state.emergencyDir = directions[dirIndex];
    dirIndex = (dirIndex + 1) % directions.length;
    state.emergencyOn = true;

    try {
      // 1. Autodetect ambulance & activate pre-emption
      if (state.detail) {
        state.detail.emergency_active = true;
        state.detail.emergency_direction = state.emergencyDir;
        drawJunction();
      }
      await API.emergency(state.city, state.currentJid, {
        active: true,
        direction: state.emergencyDir,
      });
      Toast.info(`🚑 Auto-detected ambulance from ${state.emergencyDir}`);
      refreshDetail();

      // 2. Clear emergency after 5s (when ambulance crossed)
      setTimeout(async () => {
        state.emergencyOn = false;
        if (state.detail) {
          state.detail.emergency_active = false;
          state.detail.emergency_direction = null;
          drawJunction();
        }
        await API.emergency(state.city, state.currentJid, {
          active: false,
          direction: state.emergencyDir,
        });
        refreshDetail();
      }, 5000);

    } catch (err) { console.error("Sim error:", err); }
  }, 45000); // exactly 45s interval
}

// ─── SVG junction visualizer ───────────────────────────────────────────
function drawJunction() {
  if (!state.detail) return;
  const svg = document.getElementById("junctionSvg");
  const d = state.detail;
  const W = 400, H = 400, cx = 200, cy = 200, road = 80;
  const phase = d.current_phase || "NS";
  const isEm = d.emergency_active;

  const lights = {
    N: phase === "NS" || phase === "N" ? "green" : "red",
    S: phase === "NS" || phase === "S" ? "green" : "red",
    E: phase === "EW" || phase === "E" ? "green" : "red",
    W: phase === "EW" || phase === "W" ? "green" : "red",
  };
  if (isEm) {
    ["N","S","E","W"].forEach(k => lights[k] = (k === d.emergency_direction || k === "NS" || k === "EW") && k === d.emergency_direction ? "green" : "red");
    lights[d.emergency_direction] = "green";
  }

  // Cars: maintain a small set per direction
  if (state.cars.length === 0) seedCars();
  updateCars(d.densities);

  let html = `
    <defs>
      <linearGradient id="roadGrad" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0%" stop-color="var(--ink)" stop-opacity="0.04"/>
        <stop offset="100%" stop-color="var(--ink)" stop-opacity="0.10"/>
      </linearGradient>
      <radialGradient id="centerGlow">
        <stop offset="0%" stop-color="var(--violet)" stop-opacity="0.4"/>
        <stop offset="100%" stop-color="transparent"/>
      </radialGradient>
    </defs>
    <!-- Road base -->
    <rect x="${cx-road/2}" y="0" width="${road}" height="${H}" fill="url(#roadGrad)"/>
    <rect x="0" y="${cy-road/2}" width="${W}" height="${road}" fill="url(#roadGrad)"/>
    <!-- Lane markers -->
    <line x1="${cx}" y1="0" x2="${cx}" y2="${cy-road/2}" stroke="var(--ink)" stroke-width="1.5" stroke-dasharray="6 8" stroke-opacity="0.2"/>
    <line x1="${cx}" y1="${cy+road/2}" x2="${cx}" y2="${H}" stroke="var(--ink)" stroke-width="1.5" stroke-dasharray="6 8" stroke-opacity="0.2"/>
    <line x1="0" y1="${cy}" x2="${cx-road/2}" y2="${cy}" stroke="var(--ink)" stroke-width="1.5" stroke-dasharray="6 8" stroke-opacity="0.2"/>
    <line x1="${cx+road/2}" y1="${cy}" x2="${W}" y2="${cy}" stroke="var(--ink)" stroke-width="1.5" stroke-dasharray="6 8" stroke-opacity="0.2"/>
    <!-- Center glow -->
    <circle cx="${cx}" cy="${cy}" r="50" fill="url(#centerGlow)"/>
  `;

  // Cars
  state.cars.forEach(c => {
    const color = c.color;
    const w = 12, h = 18;
    const tx = c.dir === "N" || c.dir === "S" ? c.x - w/2 : c.x - h/2;
    const ty = c.dir === "N" || c.dir === "S" ? c.y - h/2 : c.y - w/2;
    const rotate = c.dir === "E" || c.dir === "W" ? 90 : 0;
    html += `<rect x="${tx}" y="${ty}" width="${w}" height="${h}" rx="3"
              fill="${color}" opacity="${c.opacity}"
              transform="rotate(${rotate} ${c.x} ${c.y})"/>`;
  });

  // Emergency vehicle
  if (isEm && state.emergencyVehicle) {
    const ev = state.emergencyVehicle;
    html += `
      <g transform="translate(${ev.x} ${ev.y}) rotate(${ev.rotation})">
        <rect x="-8" y="-14" width="16" height="28" rx="3" fill="white"/>
        <rect x="-8" y="-14" width="16" height="6" fill="${(Date.now()%600<300)?'#ef4444':'#3b82f6'}"/>
      </g>
    `;
  }

  // Traffic lights at junction corners
  const lpos = {
    N: { x: cx + road/2 + 10, y: cy - road/2 - 14 },
    S: { x: cx - road/2 - 10, y: cy + road/2 + 14 },
    E: { x: cx + road/2 + 14, y: cy + road/2 + 10 },
    W: { x: cx - road/2 - 14, y: cy - road/2 - 10 },
  };
  Object.entries(lpos).forEach(([k, p]) => {
    const isGreen = lights[k] === "green";
    const color = isGreen ? "#34d399" : "#fb7185";
    html += `
      <circle cx="${p.x}" cy="${p.y}" r="6" fill="${color}" opacity="0.95">
        <animate attributeName="r" values="6;7.5;6" dur="2s" repeatCount="indefinite"/>
      </circle>
      <circle cx="${p.x}" cy="${p.y}" r="11" fill="none" stroke="${color}" stroke-width="1" opacity="0.4"/>
    `;
  });

  // Center hub
  html += `
    <circle cx="${cx}" cy="${cy}" r="22" fill="var(--void)" stroke="var(--violet)" stroke-width="1.5" stroke-opacity="0.5"/>
    <circle cx="${cx}" cy="${cy}" r="14" fill="none" stroke="var(--violet)" stroke-width="1" stroke-opacity="0.3">
      <animate attributeName="r" values="14;26;14" dur="3s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="0.6;0;0.6" dur="3s" repeatCount="indefinite"/>
    </circle>
    <text x="${cx}" y="${cy+4}" text-anchor="middle" fill="var(--violet)" font-size="11" font-family="JetBrains Mono" font-weight="600">AI</text>
  `;

  svg.innerHTML = html;
}

function seedCars() {
  state.cars = [];
  const colors = { N: "#a78bfa", S: "#a78bfa", E: "#22d3ee", W: "#22d3ee" };
  // pick a few cars per direction
  ["N", "S", "E", "W"].forEach(dir => {
    for (let i = 0; i < 3; i++) {
      state.cars.push(makeCar(dir, colors[dir]));
    }
  });
}
function makeCar(dir, color) {
  const cx = 200, cy = 200, road = 80;
  let x, y;
  if (dir === "N") { x = cx + 18; y = 400 + Math.random() * 200; }
  if (dir === "S") { x = cx - 18; y = -Math.random() * 200; }
  if (dir === "E") { x = -Math.random() * 200; y = cy + 18; }
  if (dir === "W") { x = 400 + Math.random() * 200; y = cy - 18; }
  return { dir, color, x, y, opacity: 0.85, speed: 0.6 + Math.random() * 0.6 };
}
function updateCars(densities) {
  // Adjust speed based on phase
  const phase = state.detail?.current_phase;
  const isEm = state.detail?.emergency_active;
  const cx = 200, cy = 200, road = 80;
  
  state.cars.forEach(c => {
    let goLight = (phase === "NS" && (c.dir === "N" || c.dir === "S")) ||
                  (phase === "EW" && (c.dir === "E" || c.dir === "W")) ||
                  isEm && c.dir === state.detail.emergency_direction;
    
    // Check if car has already crossed the stop line
    const passedStopLine = 
      (c.dir === "N" && c.y < cy + road/2 - 10) ||
      (c.dir === "S" && c.y > cy - road/2 + 10) ||
      (c.dir === "E" && c.x > cx - road/2 + 10) ||
      (c.dir === "W" && c.x < cx + road/2 - 10);
      
    if (passedStopLine) {
      goLight = true; // Keep going if already inside the junction!
    }

    const density = densities[c.dir] || 0.3;
    const baseSpeed = 1.0 - density * 0.7;
    let target = goLight ? baseSpeed : 0;
    
    // Check if approaching the stop line and light is red
    if (!goLight) {
      const distToLine = 
        (c.dir === "N" ? c.y - (cy + road/2) : 
         c.dir === "S" ? (cy - road/2) - c.y :
         c.dir === "E" ? (cx - road/2) - c.x :
                         c.x - (cx + road/2));
                         
      // Stop smoothly when approaching the line
      if (distToLine < 30 && distToLine > 0) {
        target = 0;
        if (distToLine < 5) c.speed = 0; // Hard stop at the line
      } else if (distToLine > 30) {
        target = baseSpeed; // keep moving until close to the line
      }
    }

    // Distance to car ahead
    let minTtc = 999;
    state.cars.forEach(other => {
      if (c !== other && c.dir === other.dir) {
        let dist = 999;
        if (c.dir === "N" && other.y < c.y && other.y > c.y - 120) dist = c.y - other.y;
        if (c.dir === "S" && other.y > c.y && other.y < c.y + 120) dist = other.y - c.y;
        if (c.dir === "E" && other.x > c.x && other.x < c.x + 120) dist = other.x - c.x;
        if (c.dir === "W" && other.x < c.x && other.x > c.x - 120) dist = c.x - other.x;
        
        if (dist > 0 && dist < minTtc) minTtc = dist;
      }
    });

    if (minTtc < 28) target = 0;
    else if (minTtc < 45) target = Math.min(target, baseSpeed * 0.5);

    c.speed += (target - c.speed) * 0.1;
    // ensure no negative speeds
    if (c.speed < 0) c.speed = 0;
  });
}

function animate() {
  // Move cars
  if (state.detail) {
    const cx = 200, cy = 200, road = 80;
    state.cars.forEach(c => {
      if (c.dir === "N") c.y -= c.speed;
      if (c.dir === "S") c.y += c.speed;
      if (c.dir === "E") c.x += c.speed;
      if (c.dir === "W") c.x -= c.speed;
      // Recycle off-screen
      if (c.dir === "N" && c.y < -30) { c.y = 430; c.opacity = 0.85; }
      if (c.dir === "S" && c.y > 430) { c.y = -30; c.opacity = 0.85; }
      if (c.dir === "E" && c.x > 430) { c.x = -30; c.opacity = 0.85; }
      if (c.dir === "W" && c.x < -30) { c.x = 430; c.opacity = 0.85; }
    });

    // Emergency vehicle path
    if (state.detail.emergency_active) {
      if (!state.emergencyVehicle) {
        const dir = state.detail.emergency_direction;
        const ev = { dir, x: 200, y: 200, rotation: 0 };
        if (dir === "N") { ev.x = 220; ev.y = 430; ev.rotation = 0; }
        if (dir === "S") { ev.x = 180; ev.y = -30; ev.rotation = 180; }
        if (dir === "E") { ev.x = -30; ev.y = 220; ev.rotation = 90; }
        if (dir === "W") { ev.x = 430; ev.y = 180; ev.rotation = -90; }
        state.emergencyVehicle = ev;
      }
      const ev = state.emergencyVehicle;
      const sp = 2.0; // slightly faster so it crosses within ~5sec window
      if (ev.dir === "N") ev.y -= sp;
      if (ev.dir === "S") ev.y += sp;
      if (ev.dir === "E") ev.x += sp;
      if (ev.dir === "W") ev.x -= sp;
      // Note: Re-looping logic removed so the ambulance drives off screen once
    } else {
      state.emergencyVehicle = null;
    }

    drawJunction();
  }
  requestAnimationFrame(animate);
}

// ─── Forecast chart ────────────────────────────────────────────────────
function drawForecast() {
  const svg = document.getElementById("forecastChart");
  if (!svg) return;
  const W = 320, H = 110, pad = 8;
  const series = state.forecastSeries || [];
  const future = state.forecastFuture || [];
  if (series.length < 2) { svg.innerHTML = ""; return; }

  const all = [...series, ...future];
  const max = Math.max(0.1, ...all);
  const span = series.length + future.length - 1;
  const xs = (i) => pad + (i / span) * (W - 2 * pad);
  const ys = (v) => H - pad - (v / max) * (H - 2 * pad);

  // Past path
  let dPast = `M ${xs(0)} ${ys(series[0])}`;
  series.forEach((v, i) => { dPast += ` L ${xs(i)} ${ys(v)}`; });

  // Future path (continues from last past point)
  const startIdx = series.length - 1;
  let dFut = `M ${xs(startIdx)} ${ys(series[series.length-1])}`;
  future.forEach((v, i) => { dFut += ` L ${xs(startIdx + 1 + i)} ${ys(v)}`; });

  // Fill under past line
  let dFill = dPast + ` L ${xs(series.length - 1)} ${H - pad} L ${xs(0)} ${H - pad} Z`;

  svg.innerHTML = `
    <defs>
      <linearGradient id="fcFill" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0%" stop-color="rgba(167,139,250,0.4)"/>
        <stop offset="100%" stop-color="rgba(167,139,250,0)"/>
      </linearGradient>
    </defs>
    <path d="${dFill}" fill="url(#fcFill)"/>
    <path d="${dPast}" fill="none" stroke="#a78bfa" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
    <path d="${dFut}" fill="none" stroke="#22d3ee" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="4 4"/>
    ${future.map((v, i) =>
      `<circle cx="${xs(startIdx + 1 + i)}" cy="${ys(v)}" r="3" fill="#22d3ee"/>`
    ).join("")}
  `;
}

// ─── TomTom map ────────────────────────────────────────────────────────
function setMapStatus(kind, msg, hint) {
  const mapEl = document.getElementById("mapCanvas");
  if (!mapEl) return;
  const cls = `map-status map-status--${kind}`;
  const retry = kind === "error"
    ? `<button class="map-status__retry" id="mapRetryBtn">Retry</button>` : "";
  mapEl.querySelector(".map-status")?.remove();
  const overlay = document.createElement("div");
  overlay.className = cls;
  overlay.innerHTML = `
    <div class="map-status__icon">${kind === "loading" ? '<span class="spinner"></span>' : '◇'}</div>
    <div class="map-status__msg">${msg}</div>
    ${hint ? `<div class="map-status__hint">${hint}</div>` : ""}
    ${retry}
  `;
  mapEl.appendChild(overlay);
  if (kind === "error") {
    document.getElementById("mapRetryBtn")?.addEventListener("click", retryMap);
  }
}

function clearMapStatus() {
  document.querySelector("#mapCanvas .map-status")?.remove();
  document.querySelector("#mapCanvas .loading-overlay")?.remove();
}

function retryMap() {
  state.map = null;
  state.mapReady = false;
  const mc = state.pendingMapCenter;
  if (mc) initOrCenterMap(mc.center, mc.zoom);
}

function initOrCenterMap(center, zoom) {
  state.pendingMapCenter = { center, zoom };

  if (!state.tomtomKey) {
    setMapStatus("loading", "Loading map…", "Fetching TomTom configuration");
    // The key fetch runs in parallel during init(); poll briefly for it.
    if (!state._keyWait) {
      state._keyWait = setInterval(() => {
        if (state.tomtomKey) {
          clearInterval(state._keyWait); state._keyWait = null;
          initOrCenterMap(center, zoom);
        }
      }, 150);
      setTimeout(() => {
        if (state._keyWait) {
          clearInterval(state._keyWait); state._keyWait = null;
          if (!state.tomtomKey) {
            setMapStatus("error", "TomTom key not configured",
              "Set TOMTOM_API_KEY in your .env and restart the server");
          }
        }
      }, 8000);
    }
    return;
  }

  if (typeof tt === "undefined") {
    setMapStatus("error", "TomTom SDK failed to load",
      "Check your internet connection — the SDK is loaded from api.tomtom.com");
    return;
  }

  if (!state.map) {
    const mapEl = document.getElementById("mapCanvas");
    setMapStatus("loading", "Loading live map…", "Connecting to TomTom");
    try {
      state.map = tt.map({
        key: state.tomtomKey,
        container: mapEl,
        center: [center.lon, center.lat],
        zoom: zoom || 12,
        dragRotate: false,
        pitchWithRotate: false,
      });
    } catch (err) {
      console.error("TomTom init failed:", err);
      setMapStatus("error", "Map failed to initialize", String(err && err.message || err));
      state.map = null;
      return;
    }

    state.map.on("error", (e) => {
      console.error("TomTom map error:", e);
      if (!state.mapReady) {
        setMapStatus("error", "Map failed to load",
          "Verify your TomTom key has Maps Display API enabled at developer.tomtom.com");
        state.map = null;
      }
    });

    state.map.on("load", () => {
      state.mapReady = true;
      clearMapStatus();
      // Force a resize once layout settles — fixes blank/clipped tiles.
      requestAnimationFrame(() => {
        try { state.map.resize(); } catch {}
      });
      applyTrafficVisibility();
      // If overview already loaded, drop pins now.
      if (state._pendingMarkers) {
        updateMapMarkers(state._pendingMarkers);
        state._pendingMarkers = null;
      }
    });

    // Re-layout the map when the window or panel resizes
    window.addEventListener("resize", () => {
      if (state.map && state.mapReady) {
        try { state.map.resize(); } catch {}
      }
    });
    if (window.ResizeObserver) {
      new ResizeObserver(() => {
        if (state.map && state.mapReady) {
          try { state.map.resize(); } catch {}
        }
      }).observe(mapEl);
    }
  } else {
    state.map.flyTo({ center: [center.lon, center.lat], zoom: zoom || 12, duration: 900 });
    try { state.map.resize(); } catch {}
  }
}

function applyTrafficVisibility() {
  if (!state.map || !state.mapReady) return;
  try {
    if (state.trafficVisible) {
      state.map.showTrafficFlow();
      state.map.showTrafficIncidents();
    } else {
      state.map.hideTrafficFlow();
      state.map.hideTrafficIncidents();
    }
  } catch {}
  document.getElementById("mapTrafficBtn")?.classList.toggle("active", state.trafficVisible);
}

function bindMapControls() {
  document.getElementById("mapTrafficBtn")?.addEventListener("click", () => {
    state.trafficVisible = !state.trafficVisible;
    applyTrafficVisibility();
  });
  document.getElementById("mapRecenterBtn")?.addEventListener("click", () => {
    const mc = state.pendingMapCenter;
    if (state.map && state.mapReady && mc) {
      state.map.flyTo({ center: [mc.center.lon, mc.center.lat], zoom: mc.zoom || 12, duration: 800 });
    }
  });
}

function updateMapMarkers(junctions) {
  if (!state.map || !state.mapReady) {
    // Queue them for the load event — avoids dropping markers when overview
    // resolves before the map's "load".
    state._pendingMarkers = junctions;
    return;
  }
  state.markers.forEach(m => m.remove());
  state.markers = [];

  const colors = {
    FLOWING: "#34d399", MODERATE: "#fbbf24",
    HEAVY: "#fb923c",   CRITICAL: "#fb7185",
  };
  junctions.forEach(j => {
    const el = document.createElement("div");
    el.style.cssText = `width:14px; height:14px; border-radius:50%;
                        background:${colors[j.status] || '#a78bfa'};
                        box-shadow: 0 0 12px ${colors[j.status] || '#a78bfa'};
                        border: 2px solid rgba(255,255,255,0.8);
                        cursor: pointer;`;
    el.title = j.name;
    el.addEventListener("click", () => {
      state.currentJid = j.id;
      refreshDetail();
      document.querySelectorAll("#junctionUl li").forEach(li =>
        li.classList.toggle("active", li.dataset.jid === j.id));
      trackSearch({ query: j.name, lat: j.lat, lon: j.lon });
    });
    const m = new tt.Marker({ element: el }).setLngLat([j.lon, j.lat]).addTo(state.map);
    state.markers.push(m);
  });
}

// ─── Util ──────────────────────────────────────────────────────────────
function escapeHtml(s) {
  return String(s || "").replace(/[&<>"']/g, c =>
    ({ "&":"&amp;", "<":"&lt;", ">":"&gt;", '"':"&quot;", "'":"&#39;" }[c]));
}

// ─── Boot ──────────────────────────────────────────────────────────────
document.addEventListener("DOMContentLoaded", init);

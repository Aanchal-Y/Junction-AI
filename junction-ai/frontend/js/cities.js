/* Cities module — manages selected city, dropdown, broadcasts changes */

const Cities = (() => {
  const KEY = "ja_city";
  const DEFAULT = "pune";

  // Static catalog (mirrors backend) — lets dropdown render before any API call
  const CATALOG = [
    { key: "pune",      name: "Pune",       hint: "Maharashtra" },
    { key: "mumbai",    name: "Mumbai",     hint: "Maharashtra" },
    { key: "bangalore", name: "Bangalore",  hint: "Karnataka" },
    { key: "chennai",   name: "Chennai",    hint: "Tamil Nadu" },
    { key: "delhi",     name: "Delhi",      hint: "NCR" },
    { key: "hyderabad", name: "Hyderabad",  hint: "Telangana" },
  ];

  function get() { return localStorage.getItem(KEY) || DEFAULT; }
  function set(key) {
    if (!CATALOG.find(c => c.key === key)) return;
    localStorage.setItem(KEY, key);
    refreshActive();
    window.dispatchEvent(new CustomEvent("city-changed", { detail: { key } }));
  }

  function findCity(key) { return CATALOG.find(c => c.key === key); }
  function name(key) { return findCity(key)?.name || key; }

  function populateDropdown() {
    const menu = document.getElementById("cityDropdownMenu");
    if (!menu) return;
    const current = get();
    menu.innerHTML = CATALOG.map(c => `
      <button class="dropdown__item ${c.key === current ? 'active' : ''}" data-city="${c.key}" type="button">
        <span class="dot"></span>
        <div style="display:flex; flex-direction:column; align-items:flex-start; line-height:1.2; flex:1;">
          <span style="font-size:14px;">${c.name}</span>
          <span style="font-size:10px; color:var(--mute); font-family:var(--mono); letter-spacing:0.05em;">${c.hint}</span>
        </div>
      </button>
    `).join("");
    menu.querySelectorAll("[data-city]").forEach(btn => {
      btn.addEventListener("click", (e) => {
        e.stopPropagation();
        const key = btn.dataset.city;
        set(key);
        // Close dropdown
        const dd = btn.closest(".dropdown");
        dd?.classList.remove("open");
        if (typeof Toast !== "undefined") {
          Toast.info(`Switched to ${name(key)}`);
        }
      });
    });
  }

  function refreshActive() {
    const current = get();
    document.querySelectorAll("#cityDropdownMenu [data-city]").forEach(btn => {
      btn.classList.toggle("active", btn.dataset.city === current);
    });
  }

  return { get, set, name, findCity, populateDropdown, CATALOG };
})();

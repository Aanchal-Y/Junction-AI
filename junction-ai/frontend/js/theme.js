/* Dark / light theme toggle */

const Theme = (() => {
  const KEY = "ja_theme";
  function get() { return localStorage.getItem(KEY) || "dark"; }
  function set(t) {
    localStorage.setItem(KEY, t);
    document.documentElement.dataset.theme = t;
    updateToggleIcon(t);
  }
  function toggle() { set(get() === "dark" ? "light" : "dark"); }
  function updateToggleIcon(t) {
    document.querySelectorAll(".theme-toggle").forEach(b => {
      b.innerHTML = t === "dark"
        ? '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/></svg>'
        : '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M4.93 19.07l1.41-1.41M17.66 6.34l1.41-1.41"/></svg>';
    });
  }
  function init() {
    set(get());
  }
  return { init, toggle, get };
})();

// Apply theme immediately to avoid flash
document.documentElement.dataset.theme = localStorage.getItem("ja_theme") || "dark";

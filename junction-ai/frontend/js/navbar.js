/* Navbar — renders consistently across pages, handles mobile + dropdowns */

const Navbar = (() => {
  function buildHTML(currentPath) {
    const path = currentPath || window.location.pathname;
    const isAuthed = Auth.isAuthed();
    const user = Auth.user;
    const isActive = (p) => path === p || path === p + ".html" ? "active" : "";
    const initials = isAuthed ? getInitials(user?.username || user?.email) : "";

    return `
      <nav class="nav" id="mainNav">
        <a href="/" class="nav__brand">
          <span class="nav__mark">
            <svg viewBox="0 0 40 40" width="26" height="26">
              <defs><linearGradient id="navg" x1="0" y1="0" x2="1" y2="1">
                <stop offset="0%" stop-color="#a78bfa"/>
                <stop offset="50%" stop-color="#22d3ee"/>
                <stop offset="100%" stop-color="#f472b6"/>
              </linearGradient></defs>
              <circle cx="20" cy="20" r="17" fill="none" stroke="url(#navg)" stroke-width="2"/>
              <path d="M20 6 L20 34 M6 20 L34 20" stroke="url(#navg)" stroke-width="2" stroke-linecap="round"/>
              <circle cx="20" cy="20" r="4" fill="url(#navg)"/>
            </svg>
          </span>
          Junction <em>AI</em>
        </a>

        <ul class="nav__links">
          <li><a class="nav__link ${isActive('/')}" href="/">Home</a></li>
          <li><a class="nav__link ${isActive('/about')}" href="/about">About</a></li>
          <li><a class="nav__link ${isActive('/contact')}" href="/contact">Contact</a></li>
          ${isAuthed ? `<li><a class="nav__link ${isActive('/dashboard')}" href="/dashboard">Dashboard</a></li>` : ''}

          <li class="dropdown" data-dropdown="locations">
            <button class="dropdown__toggle" aria-haspopup="true">
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/></svg>
              Locations
              <svg class="chev" viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="2"><polyline points="3 5 6 8 9 5"/></svg>
            </button>
            <div class="dropdown__menu" id="cityDropdownMenu">
              <!-- city options injected by cities.js -->
            </div>
          </li>
        </ul>

        <div class="nav__right">
          <button class="theme-toggle" type="button" aria-label="Toggle theme"></button>
          ${isAuthed
            ? `<div class="dropdown" data-dropdown="profile">
                 <button class="avatar" type="button" title="${user?.username || ''}">${initials}</button>
                 <div class="dropdown__menu">
                   <div style="padding: 10px 14px; border-bottom: 1px solid var(--line); margin-bottom: 6px;">
                     <div style="font-size: 14px; color: var(--ink); font-weight: 500;">${user?.username || 'User'}</div>
                     <div style="font-size: 11px; color: var(--mute); font-family: var(--mono); word-break: break-all;">${user?.email || ''}</div>
                   </div>
                   <a class="dropdown__item" href="/dashboard"><span class="dot"></span>Dashboard</a>
                   <button class="dropdown__item" id="logoutBtn"><span class="dot" style="background: var(--rose); box-shadow: 0 0 8px var(--rose);"></span>Sign out</button>
                 </div>
               </div>`
            : `<a href="/login" class="btn btn--ghost">Sign in</a>
               <a href="/signup" class="btn btn--primary">Get started</a>`
          }
          <button class="nav__burger" type="button" aria-label="Menu"><span></span></button>
        </div>
      </nav>
    `;
  }

  function init() {
    const slot = document.getElementById("navSlot");
    if (!slot) return;
    slot.innerHTML = buildHTML();

    const nav = document.getElementById("mainNav");
    const burger = nav.querySelector(".nav__burger");

    // Mobile toggle
    burger?.addEventListener("click", () => {
      nav.classList.toggle("mobile-open");
      burger.classList.toggle("open");
    });

    // Dropdowns
    nav.querySelectorAll("[data-dropdown]").forEach(dd => {
      const toggle = dd.querySelector(".dropdown__toggle, .avatar");
      toggle?.addEventListener("click", (e) => {
        e.stopPropagation();
        nav.querySelectorAll("[data-dropdown].open").forEach(o => {
          if (o !== dd) o.classList.remove("open");
        });
        dd.classList.toggle("open");
      });
    });

    document.addEventListener("click", (e) => {
      if (!nav.contains(e.target)) {
        nav.querySelectorAll("[data-dropdown].open").forEach(o => o.classList.remove("open"));
      }
    });

    // Sticky shadow on scroll
    window.addEventListener("scroll", () => {
      nav.classList.toggle("scrolled", window.scrollY > 20);
    }, { passive: true });

    // Theme toggle
    nav.querySelector(".theme-toggle")?.addEventListener("click", () => Theme.toggle());
    Theme.init();

    // Logout
    document.getElementById("logoutBtn")?.addEventListener("click", () => {
      Auth.logout();
      Toast.success("Signed out");
      setTimeout(() => { window.location.href = "/"; }, 600);
    });

    // Cities dropdown — populate (lazy: cities.js will do this)
    if (typeof Cities !== "undefined" && Cities.populateDropdown) {
      Cities.populateDropdown();
    }
  }

  return { init, buildHTML };
})();

document.addEventListener("DOMContentLoaded", Navbar.init);

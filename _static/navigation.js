// Measure anchor positions when the article's size changes. Scrolling only
// compares cached positions and updates the marker when the section changes.
document.addEventListener("DOMContentLoaded", () => {
  const systemTheme = window.matchMedia("(prefers-color-scheme: dark)");
  const themeButtons = document.querySelectorAll(".theme-toggle");

  function isDark() {
    const theme = document.body.dataset.theme;
    return theme === "dark" || (theme !== "light" && systemTheme.matches);
  }

  function refreshTheme() {
    const dark = isDark();
    document.documentElement.dataset.guideTheme = dark ? "dark" : "light";
    for (const button of themeButtons) {
      button.dataset.nextTheme = dark ? "light" : "dark";
      const label = dark ? "Switch to light mode" : "Switch to dark mode";
      button.title = label;
      button.setAttribute("aria-label", label);
    }
  }

  // Furo supplies the existing sun and moon symbols and responsive buttons.
  // A click switches directly between the two themes.
  document.addEventListener("click", event => {
    if (!event.target.closest(".theme-toggle")) return;
    event.stopImmediatePropagation();
    const theme = isDark() ? "light" : "dark";
    document.body.dataset.theme = theme;
    try { localStorage.setItem("theme", theme); } catch { /* Storage may be disabled. */ }
    refreshTheme();
  }, true);
  systemTheme.addEventListener("change", refreshTheme);
  refreshTheme();

  const links = Array.from(document.querySelectorAll(".guide-navigation a[href^='#']"));
  const targets = links.map(link => ({
    link,
    section: document.getElementById(new URL(link.href).hash.slice(1)),
  })).filter(item => item.section);

  for (const { link } of targets) {
    link.addEventListener("click", () => {
      const drawer = document.getElementById("__navigation");
      if (drawer) drawer.checked = false;
    });
  }

  if (!targets.length) return;
  let current = null;
  let pending = false;

  function update() {
    pending = false;
    const readingPosition = window.scrollY + Math.min(140, window.innerHeight * .24);
    let active = targets[0];
    for (const target of targets) {
      if (target.top <= readingPosition) active = target;
      else break;
    }
    if (active === current) return;
    if (current) current.link.removeAttribute("aria-current");
    active.link.setAttribute("aria-current", "location");
    current = active;
  }

  function measure() {
    for (const target of targets) {
      target.top = target.section.getBoundingClientRect().top + window.scrollY;
    }
    update();
  }

  window.addEventListener("scroll", () => {
    if (!pending) {
      pending = true;
      requestAnimationFrame(update);
    }
  }, { passive: true });
  window.addEventListener("resize", measure);
  window.addEventListener("load", measure);
  if ("ResizeObserver" in window) {
    new ResizeObserver(measure).observe(document.getElementById("furo-main-content"));
  }
  measure();
});

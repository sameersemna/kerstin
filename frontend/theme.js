// Theme selection (light/dark), no dependencies, logic tested with node --test.
// - No saved preference: follow prefers-color-scheme, toggle switches explicitly
//   and persists to localStorage("kerstin.theme") via <html data-theme="…">.
// - The pre-paint snippet in index.html already applied data-theme before CSS.
(function (root) {
  "use strict";

  const THEME_KEY = "kerstin.theme";

  function storedTheme(storage) {
    try {
      const value = storage.getItem(THEME_KEY);
      return value === "light" || value === "dark" ? value : null;
    } catch {
      return null;
    }
  }

  function resolveTheme(stored, prefersDark) {
    if (stored === "light" || stored === "dark") return stored;
    return prefersDark ? "dark" : "light";
  }

  function toggleTheme(current) {
    return current === "dark" ? "light" : "dark";
  }

  function applyTheme(theme) {
    if (theme !== "light" && theme !== "dark") return "light";
    document.documentElement.dataset.theme = theme;
    return theme;
  }

  function initTheme(doc, win) {
    const d = doc || document;
    const w = win || window;
    let current = d.documentElement.dataset.theme;
    if (current !== "light" && current !== "dark") {
      const prefersDark =
        w.matchMedia && w.matchMedia("(prefers-color-scheme: dark)").matches;
      current = applyTheme(resolveTheme(storedTheme(w.localStorage), prefersDark));
    }
    const button = d.getElementById("themeToggle");
    const render = () => {
      if (!button) return current;
      button.textContent = current === "dark" ? "Design: Dunkel" : "Design: Hell";
      button.setAttribute("aria-pressed", String(current === "dark"));
      return current;
    };
    render();
    if (button) {
      button.onclick = () => {
        current = applyTheme(toggleTheme(current));
        try {
          w.localStorage.setItem(THEME_KEY, current);
        } catch {}
        render();
      };
    }
    return current;
  }

  const api = { THEME_KEY, storedTheme, resolveTheme, toggleTheme, applyTheme, initTheme };
  root.ThemeUI = api;
  if (typeof module !== "undefined" && module.exports) module.exports = api;
})(typeof globalThis !== "undefined" ? globalThis : this);

if (typeof document !== "undefined") {
  ThemeUI.initTheme(document, window);
}
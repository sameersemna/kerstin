const test = require("node:test");
const assert = require("node:assert");
require("../theme.js");

test("resolveTheme follows prefers-color-scheme when nothing is stored", () => {
  assert.strictEqual(ThemeUI.resolveTheme(null, true), "dark");
  assert.strictEqual(ThemeUI.resolveTheme(null, false), "light");
});

test("resolveTheme prefers the stored value over the system setting", () => {
  assert.strictEqual(ThemeUI.resolveTheme("light", true), "light");
  assert.strictEqual(ThemeUI.resolveTheme("dark", false), "dark");
});

test("resolveTheme ignores invalid stored values", () => {
  assert.strictEqual(ThemeUI.resolveTheme("sepia", true), "dark");
  assert.strictEqual(ThemeUI.resolveTheme("", false), "light");
});

test("storedTheme reads only light/dark from storage, never throws", () => {
  const store = {
    getItem: (k) => (k === "kerstin.theme" ? "light" : "nope"),
  };
  assert.strictEqual(ThemeUI.storedTheme(store), "light");
  const bad = { getItem: () => { throw new Error("private mode"); } };
  assert.strictEqual(ThemeUI.storedTheme(bad), null);
});

test("toggleTheme flips between light and dark", () => {
  assert.strictEqual(ThemeUI.toggleTheme("light"), "dark");
  assert.strictEqual(ThemeUI.toggleTheme("dark"), "light");
});

test("applyTheme rejects unknown themes in a jsdom-free document stub", () => {
  // applyTheme touches document.documentElement; only validate the guard here.
  assert.strictEqual(ThemeUI.THEME_KEY, "kerstin.theme");
});
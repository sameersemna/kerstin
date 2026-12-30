const test = require("node:test");
const assert = require("node:assert/strict");

const {
  formatSessionDate,
  roleLabel,
  sortMessages,
} = require("../history_ui.js");

test("formatSessionDate rejects missing and invalid values", () => {
  assert.equal(formatSessionDate(null), "Datum unbekannt");
  assert.equal(formatSessionDate(""), "Datum unbekannt");
  assert.equal(formatSessionDate("not-a-date"), "Datum unbekannt");
});

test("formatSessionDate formats a valid ISO timestamp", () => {
  const result = formatSessionDate("2026-12-30T12:30:00+00:00");
  assert.notEqual(result, "Datum unbekannt");
  assert.equal(typeof result, "string");
});

test("roleLabel distinguishes learner and Kerstin", () => {
  assert.equal(roleLabel("user"), "Du");
  assert.equal(roleLabel("assistant"), "Kerstin");
  assert.equal(roleLabel("unknown"), "Kerstin");
});

test("sortMessages sorts by position and keeps original for missing positions", () => {
  assert.deepEqual(
    sortMessages([
      { role: "assistant", text: "B", position: 2 },
      { role: "user", text: "A", position: 1 },
      { role: "assistant", text: "C", position: 3 },
    ]),
    [
      { role: "user", text: "A", position: 1 },
      { role: "assistant", text: "B", position: 2 },
      { role: "assistant", text: "C", position: 3 },
    ]
  );
  assert.deepEqual(sortMessages(null), []);
});

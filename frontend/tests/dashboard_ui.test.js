const test = require("node:test");
const assert = require("node:assert/strict");

const { formatUptime, counterRows } = require("../dashboard_ui.js");

test("formatUptime formats seconds, minutes and hours", () => {
  assert.equal(formatUptime(30), "30s");
  assert.equal(formatUptime(125), "2m 5s");
  assert.equal(formatUptime(3661), "1h 1m");
});

test("counterRows sorts keys and normalizes values", () => {
  assert.deepEqual(
    counterRows({ counters: { turns: 3, auth_401: "2", z: null } }),
    [
      { key: "auth_401", value: 2 },
      { key: "turns", value: 3 },
      { key: "z", value: 0 },
    ]
  );
  assert.deepEqual(counterRows(null), []);
});

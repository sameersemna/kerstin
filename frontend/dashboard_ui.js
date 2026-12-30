// Pure dashboard formatting helpers (no DOM).
(function (root) {
  "use strict";

  function formatUptime(seconds) {
    const total = Math.max(0, Number(seconds) || 0);
    const hours = Math.floor(total / 3600);
    const minutes = Math.floor((total % 3600) / 60);
    const remainder = total % 60;
    if (hours > 0) return `${hours}h ${minutes}m`;
    if (minutes > 0) return `${minutes}m ${remainder}s`;
    return `${remainder}s`;
  }

  function counterRows(snapshot) {
    const counters =
      snapshot && typeof snapshot.counters === "object"
        ? snapshot.counters
        : {};
    return Object.keys(counters)
      .sort()
      .map((key) => ({ key, value: Number(counters[key]) || 0 }));
  }

  const api = { formatUptime, counterRows };
  root.DashboardUI = api;
  if (typeof module !== "undefined" && module.exports) {
    module.exports = api;
  }
})(typeof globalThis !== "undefined" ? globalThis : this);

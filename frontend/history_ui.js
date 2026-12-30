// Pure helpers for the local-history page (no DOM).
(function (root) {
  "use strict";

  function formatSessionDate(value, locale = "de-DE") {
    if (typeof value !== "string" || !value.trim()) return "Datum unbekannt";
    const date = new Date(value);
    if (Number.isNaN(date.getTime())) return "Datum unbekannt";
    try {
      return date.toLocaleString(locale, {
        dateStyle: "medium",
        timeStyle: "short",
      });
    } catch {
      return date.toLocaleString();
    }
  }

  function roleLabel(role) {
    return role === "user" ? "Du" : "Kerstin";
  }

  function sortMessages(messages) {
    if (!Array.isArray(messages)) return [];
    return messages
      .map((message, index) => ({ message, index }))
      .sort((a, b) => {
        const ap = Number.isInteger(a.message.position) ? a.message.position : a.index;
        const bp = Number.isInteger(b.message.position) ? b.message.position : b.index;
        return ap - bp;
      })
      .map((entry) => entry.message);
  }

  const api = { formatSessionDate, roleLabel, sortMessages };
  root.HistoryUI = api;
  if (typeof module !== "undefined" && module.exports) {
    module.exports = api;
  }
})(typeof globalThis !== "undefined" ? globalThis : this);

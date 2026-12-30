(function () {
  "use strict";

  const statusEl = document.getElementById("dashboardStatus");
  const uptimeEl = document.getElementById("dashboardUptime");
  const activeEl = document.getElementById("dashboardActive");
  const countersEl = document.getElementById("dashboardCounters");

  async function refresh() {
    const statusCard = statusEl.closest(".dashboard-status");
    if (statusCard) statusCard.setAttribute("aria-busy", "true");
    try {
      const response = await fetch("/health");
      if (!response.ok) throw new Error("health failed");
      const health = await response.json();
      const snapshot = health.observability || {};
      statusEl.textContent = "bereit";
      uptimeEl.textContent = window.DashboardUI.formatUptime(snapshot.uptime_s);
      activeEl.textContent = String(snapshot.active_sessions || 0);
      const rows = window.DashboardUI.counterRows(snapshot).map((item) => {
        const row = document.createElement("tr");
        const key = document.createElement("th");
        key.scope = "row";
        key.textContent = item.key;
        const value = document.createElement("td");
        value.textContent = String(item.value);
        row.append(key, value);
        return row;
      });
      countersEl.replaceChildren(...rows);
    } catch {
      statusEl.textContent = "nicht erreichbar";
      uptimeEl.textContent = "–";
      activeEl.textContent = "–";
      countersEl.replaceChildren();
    } finally {
      if (statusCard) statusCard.setAttribute("aria-busy", "false");
    }
  }

  refresh();
  setInterval(refresh, 5000);
})();

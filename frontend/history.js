// Local-session history page. All dynamic text uses DOM text nodes.
(function () {
  "use strict";

  const $ = (id) => document.getElementById(id);
  const statusEl = $("historyStatus");
  const listEl = $("historyList");
  const clearBtn = $("clearHistory");
  const logoutBtn = $("historyLogout");
  const loadMoreBtn = $("historyLoadMore");
  const searchForm = $("historySearchForm");
  const searchInput = $("historySearch");
  const searchClear = $("historySearchClear");
  let clearArmed = false;
  let clearTimer = null;
  let nextCursor = null;
  let activeQuery = "";
  const deleteTimers = new Map();

  function resetClearPrompt() {
    clearArmed = false;
    if (clearTimer) clearTimeout(clearTimer);
    clearTimer = null;
    clearBtn.textContent = "Alle löschen";
  }

  function armButton(button, onConfirm) {
    if (button.dataset.armed === "1") {
      button.dataset.armed = "0";
      button.textContent = button.dataset.defaultLabel || "Löschen";
      const timer = deleteTimers.get(button);
      if (timer) clearTimeout(timer);
      deleteTimers.delete(button);
      onConfirm();
      return;
    }
    button.dataset.armed = "1";
    button.dataset.defaultLabel = button.textContent;
    button.textContent = "Wirklich löschen?";
    const timer = setTimeout(() => {
      button.dataset.armed = "0";
      button.textContent = button.dataset.defaultLabel || "Löschen";
      deleteTimers.delete(button);
    }, 5000);
    deleteTimers.set(button, timer);
  }

  async function clearHistory() {
    try {
      const response = await fetch("/api/history", { method: "DELETE" });
      if (!response.ok) throw new Error("clear failed");
      await loadHistory();
    } catch {
      statusEl.textContent = "Verlauf konnte nicht gelöscht werden.";
    }
  }

  clearBtn.onclick = () => {
    if (!clearArmed) {
      clearArmed = true;
      clearBtn.textContent = "Wirklich alles löschen?";
      clearTimer = setTimeout(resetClearPrompt, 5000);
      return;
    }
    resetClearPrompt();
    clearHistory();
  };

  async function deleteSession(id) {
    try {
      const response = await fetch(`/api/history/${encodeURIComponent(id)}`, {
        method: "DELETE",
      });
      if (!response.ok) throw new Error("delete failed");
      await loadHistory();
    } catch {
      statusEl.textContent = "Gespräch konnte nicht gelöscht werden.";
    }
  }

  async function toggleDetail(card, sessionId, openButton, detailEl) {
    if (!detailEl.hidden) {
      detailEl.hidden = true;
      openButton.textContent = "Ansehen";
      return;
    }
    try {
      const response = await fetch(`/api/history/${encodeURIComponent(sessionId)}`);
      if (!response.ok) throw new Error("detail failed");
      const session = await response.json();
      detailEl.replaceChildren();

      const transcript = document.createElement("div");
      transcript.className = "history-messages";
      for (const message of window.HistoryUI.sortMessages(session.messages)) {
        const bubble = document.createElement("div");
        bubble.className =
          message.role === "user"
            ? "history-message history-message-user"
            : "history-message history-message-her";
        const who = document.createElement("span");
        who.className = "history-message-who";
        who.textContent = window.HistoryUI.roleLabel(message.role);
        const text = document.createElement("span");
        text.className = "history-message-text";
        text.textContent = message.text || "";
        bubble.append(who, text);
        transcript.appendChild(bubble);
      }
      detailEl.appendChild(transcript);

      const feedback = document.createElement("section");
      feedback.className = "history-feedback";
      const heading = document.createElement("h4");
      heading.textContent = "Feedback";
      feedback.appendChild(heading);
      if (window.renderMarkdown) {
        feedback.appendChild(window.renderMarkdown(session.feedback || ""));
      } else {
        const text = document.createElement("p");
        text.textContent = session.feedback || "";
        feedback.appendChild(text);
      }
      detailEl.appendChild(feedback);
      detailEl.hidden = false;
      openButton.textContent = "Schließen";
    } catch {
      detailEl.hidden = false;
      detailEl.replaceChildren();
      const error = document.createElement("p");
      error.className = "history-error";
      error.textContent = "Gespräch konnte nicht geladen werden.";
      detailEl.appendChild(error);
    }
  }

  function renderSession(session) {
    const card = document.createElement("article");
    card.className = "history-card";

    const head = document.createElement("div");
    head.className = "history-card-head";
    const title = document.createElement("h3");
    title.textContent = session.title || "Gespräch";
    const meta = document.createElement("p");
    meta.className = "history-meta";
    const dateText = window.HistoryUI.formatSessionDate(session.created_at);
    const examText = session.exam ? ` · Prüfung: ${session.exam}` : "";
    meta.textContent =
      `${dateText}${examText} · ${session.message_count} Nachrichten`;

    const actions = document.createElement("div");
    actions.className = "history-card-actions";
    const openButton = document.createElement("button");
    openButton.type = "button";
    openButton.textContent = "Ansehen";
    const markdownLink = document.createElement("a");
    markdownLink.className = "history-export";
    markdownLink.href =
      `/api/history/${encodeURIComponent(session.id)}/export?format=markdown`;
    markdownLink.textContent = "Markdown";
    markdownLink.download = `kerstin-session-${session.id}.md`;
    const jsonLink = document.createElement("a");
    jsonLink.className = "history-export";
    jsonLink.href =
      `/api/history/${encodeURIComponent(session.id)}/export?format=json`;
    jsonLink.textContent = "JSON";
    jsonLink.download = `kerstin-session-${session.id}.json`;
    const deleteButton = document.createElement("button");
    deleteButton.type = "button";
    deleteButton.textContent = "Löschen";

    actions.append(openButton, markdownLink, jsonLink, deleteButton);
    head.append(title, meta, actions);

    const detail = document.createElement("div");
    detail.className = "history-detail";
    detail.hidden = true;

    openButton.onclick = () =>
      toggleDetail(card, session.id, openButton, detail);
    deleteButton.onclick = () =>
      armButton(deleteButton, () => deleteSession(session.id));

    card.append(head, detail);
    return card;
  }

  async function loadHistory(query = "", cursor = null, append = false) {
    listEl.setAttribute("aria-busy", "true");
    statusEl.textContent = "Wird geladen …";
    try {
      const cursorParam = cursor
        ? `&cursor=${encodeURIComponent(cursor)}`
        : "";
      const url = query
        ? `/api/history/search?q=${encodeURIComponent(query)}&limit=100${cursorParam}`
        : `/api/history?limit=100${cursorParam}`;
      const response = await fetch(url);
      if (!response.ok) throw new Error("history list failed");
      const data = await response.json();
      if (!data.enabled) {
        statusEl.textContent =
          "Verlauf ist deaktiviert. Aktivieren in der Hauptansicht.";
        clearBtn.disabled = true;
        loadMoreBtn.hidden = true;
        listEl.replaceChildren();
        return;
      }
      const sessions = Array.isArray(data.sessions) ? data.sessions : [];
      activeQuery = query;
      nextCursor = data.next_cursor || null;
      clearBtn.disabled = sessions.length === 0;
      statusEl.textContent =
        sessions.length === 0
          ? (query
              ? "Keine Treffer."
              : "Noch keine gespeicherten Gespräche.")
          : (query
              ? `${sessions.length} Treffer.`
              : `${sessions.length} gespeicherte Gespräch${sessions.length === 1 ? "" : "e"}.`);
      const nodes = sessions.map(renderSession);
      if (append) listEl.append(...nodes);
      else listEl.replaceChildren(...nodes);
      loadMoreBtn.hidden = !nextCursor;
      resetClearPrompt();
    } catch {
      statusEl.textContent = "Verlauf konnte nicht geladen werden.";
      clearBtn.disabled = true;
      loadMoreBtn.hidden = true;
      listEl.replaceChildren();
    } finally {
      listEl.setAttribute("aria-busy", "false");
    }
  }

  async function checkAuth() {
    try {
      const response = await fetch("/api/auth/me");
      if (!response.ok) {
        location.assign("/login.html");
        return false;
      }
      const data = await response.json();
      logoutBtn.hidden = !(data.enabled && data.authenticated);
      return true;
    } catch {
      location.assign("/login.html");
      return false;
    }
  }

  searchForm.onsubmit = (event) => {
    event.preventDefault();
    const query = searchInput.value.trim();
    nextCursor = null;
    if (query) loadHistory(query);
    else loadHistory();
  };

  searchClear.onclick = () => {
    searchInput.value = "";
    nextCursor = null;
    activeQuery = "";
    loadHistory();
  };

  loadMoreBtn.onclick = () => {
    if (nextCursor) loadHistory(activeQuery, nextCursor, true);
  };

  logoutBtn.onclick = async () => {
    try {
      await fetch("/api/auth/logout", { method: "POST" });
    } catch {}
    location.assign("/login.html");
  };

  checkAuth().then((authenticated) => {
    if (authenticated) loadHistory();
  });
})();

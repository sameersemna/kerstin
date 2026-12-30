(function () {
  "use strict";

  const form = document.getElementById("loginForm");
  const username = document.getElementById("username");
  const token = document.getElementById("token");
  const status = document.getElementById("loginStatus");
  const button = document.getElementById("loginButton");

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    status.textContent = "";
    button.disabled = true;
    try {
      const response = await fetch("/api/auth/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          username: username.value.trim(),
          token: token.value,
        }),
      });
      if (!response.ok) {
        status.textContent = "Anmeldung fehlgeschlagen.";
        token.value = "";
        button.disabled = false;
        return;
      }
      token.value = "";
      location.assign("/");
    } catch {
      status.textContent = "Anmeldung konnte nicht erreicht werden.";
      button.disabled = false;
    }
  });
})();

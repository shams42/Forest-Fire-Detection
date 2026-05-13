(function () {
  "use strict";

  var API_BASE = "";
  if (typeof window.API_BASE_URL === "string" && window.API_BASE_URL) {
    API_BASE = window.API_BASE_URL.replace(/\/+$/, "");
  }
  function apiUrl(path) {
    return API_BASE + path;
  }

  const form = document.getElementById("risk-form");
  const submitBtn = document.getElementById("submit-btn");
  const btnText = submitBtn.querySelector(".btn__text");
  const btnSpinner = submitBtn.querySelector(".btn__spinner");
  const resetBtn = document.getElementById("reset-btn");
  const resultPanel = document.getElementById("result-panel");
  const resultCard = document.getElementById("result-card");
  const errorCard = document.getElementById("error-card");
  const errorMsg = document.getElementById("error-msg");
  const badge = document.getElementById("result-badge");
  const headline = document.getElementById("result-headline");
  const sub = document.getElementById("result-sub");
  const meterFill = document.getElementById("meter-fill");
  const probabilityEl = document.getElementById("result-probability");
  const tipsList = document.getElementById("result-tips");

  function setLoading(loading) {
    submitBtn.disabled = loading;
    btnSpinner.hidden = !loading;
    btnText.hidden = loading;
  }

  function hideError() {
    errorCard.hidden = true;
  }

  function showError(message) {
    errorMsg.textContent = message;
    errorCard.hidden = false;
    resultCard.hidden = true;
    resultPanel.hidden = false;
  }

  function resetResultVisuals() {
    meterFill.style.width = "0%";
  }

  function showResult(data) {
    hideError();
    resetResultVisuals();
    resultCard.hidden = false;
    resultPanel.hidden = false;

    const high = data.risk_level === "high";
    resultCard.classList.toggle("result-card--danger", high);
    resultCard.classList.toggle("result-card--safe", !high);

    badge.textContent = high ? "Alert band" : "Stable band";
    headline.textContent = data.headline;
    sub.textContent = data.subhead;
    probabilityEl.textContent = data.probability_display;

    tipsList.innerHTML = "";
    (data.recommendations || []).forEach(function (tip) {
      const li = document.createElement("li");
      li.textContent = tip;
      tipsList.appendChild(li);
    });

    requestAnimationFrame(function () {
      requestAnimationFrame(function () {
        const pct = Math.min(100, Math.max(0, data.probability * 100));
        meterFill.style.width = pct + "%";
      });
    });
  }

  form.addEventListener("submit", async function (e) {
    e.preventDefault();
    hideError();
    setLoading(true);

    const fd = new FormData(form);
    const payload = {
      oxygen: fd.get("oxygen"),
      temperature: fd.get("temperature"),
      humidity: fd.get("humidity"),
    };

    try {
      const res = await fetch(apiUrl("/api/predict"), {
        method: "POST",
        headers: { "Content-Type": "application/json", Accept: "application/json" },
        body: JSON.stringify({
          oxygen: Number(payload.oxygen),
          temperature: Number(payload.temperature),
          humidity: Number(payload.humidity),
        }),
      });
      const data = await res.json().catch(function () {
        return { ok: false, error: "Invalid response from server." };
      });
      if (!res.ok || !data.ok) {
        showError(data.error || "Request failed (" + res.status + ").");
        return;
      }
      showResult(data);
    } catch (err) {
      showError("Network error — is the Flask server running?");
    } finally {
      setLoading(false);
    }
  });

  resetBtn.addEventListener("click", function () {
    hideError();
    resultPanel.hidden = true;
    resultCard.classList.remove("result-card--danger", "result-card--safe");
    resetResultVisuals();
  });
})();

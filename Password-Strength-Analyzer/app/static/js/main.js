(() => {
  const passwordInput = document.getElementById("password-input");
  const toggleButton = document.getElementById("toggle-visibility");
  const segments = document.querySelectorAll(".strength-meter__segment");
  const strengthLabel = document.getElementById("strength-label");
  const scoreValue = document.getElementById("score-value");
  const checklist = document.getElementById("checklist");
  const entropyBits = document.getElementById("entropy-bits");
  const poolSize = document.getElementById("pool-size");
  const crackTime = document.getElementById("crack-time");
  const unicodeFlag = document.getElementById("unicode-flag");
  const recommendationsList = document.getElementById("recommendations");

  const STRENGTH_ORDER = ["weak", "medium", "strong"];
  const DEBOUNCE_MS = 220;

  let debounceHandle = null;
  let inFlightController = null;

  toggleButton.addEventListener("click", () => {
    const isPassword = passwordInput.type === "password";
    passwordInput.type = isPassword ? "text" : "password";
    toggleButton.querySelector("span").textContent = isPassword ? "HIDE" : "SHOW";
  });

  passwordInput.addEventListener("input", () => {
    window.clearTimeout(debounceHandle);
    const value = passwordInput.value;

    if (value.length === 0) {
      resetUI();
      return;
    }

    debounceHandle = window.setTimeout(() => analyze(value), DEBOUNCE_MS);
  });

  async function analyze(password) {
    if (inFlightController) {
      inFlightController.abort();
    }
    inFlightController = new AbortController();

    try {
      const response = await fetch("/api/analyze", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ password }),
        signal: inFlightController.signal,
      });

      if (!response.ok) {
        throw new Error(`Server responded ${response.status}`);
      }

      const report = await response.json();
      renderReport(report);
    } catch (error) {
      if (error.name !== "AbortError") {
        console.error("Analysis request failed:", error);
      }
    }
  }

  function renderReport(report) {
    renderMeter(report.strength, report.score);
    renderChecklist(report);
    renderEntropy(report.entropy);
    renderRecommendations(report.recommendations, report.leak.is_leaked);
  }

  function renderMeter(strength, score) {
    const activeCount = STRENGTH_ORDER.indexOf(strength) + 1;

    segments.forEach((segment, index) => {
      segment.classList.remove("is-weak", "is-medium", "is-strong");
      if (index < activeCount) {
        segment.classList.add(`is-${strength}`);
      }
    });

    strengthLabel.textContent = strength.toUpperCase();
    strengthLabel.classList.remove("is-weak", "is-medium", "is-strong");
    strengthLabel.classList.add(`is-${strength}`);

    scoreValue.textContent = `SCORE ${score} / 100`;
  }

  function renderChecklist(report) {
    const checks = {
      length: report.policy.length_ok,
      upper: report.policy.has_upper,
      lower: report.policy.has_lower,
      digit: report.policy.has_digit,
      symbol: report.policy.has_symbol,
      leak: !report.leak.is_leaked,
      pattern: report.pattern.issue_count === 0,
    };

    Object.entries(checks).forEach(([key, passed]) => {
      const item = checklist.querySelector(`[data-check="${key}"]`);
      if (!item) return;
      item.classList.toggle("is-pass", Boolean(passed));
      item.classList.toggle("is-fail", !passed);
    });
  }

  function renderEntropy(entropy) {
    entropyBits.textContent = entropy.bits.toFixed(1);
    poolSize.textContent = entropy.pool_size;
    crackTime.textContent = entropy.estimated_crack_time;
    unicodeFlag.textContent = entropy.uses_unicode ? "YES" : "NO";
  }

  function renderRecommendations(recommendations, isLeaked) {
    recommendationsList.innerHTML = "";
    recommendations.forEach((tip, index) => {
      const li = document.createElement("li");
      li.textContent = tip;
      if (isLeaked && index === 0) {
        li.classList.add("is-critical");
      }
      recommendationsList.appendChild(li);
    });
  }

  function resetUI() {
    segments.forEach((segment) =>
      segment.classList.remove("is-weak", "is-medium", "is-strong")
    );
    strengthLabel.textContent = "AWAITING INPUT";
    strengthLabel.classList.remove("is-weak", "is-medium", "is-strong");
    scoreValue.textContent = "SCORE — / 100";

    checklist.querySelectorAll("li").forEach((item) => {
      item.classList.remove("is-pass", "is-fail");
    });

    entropyBits.textContent = "0.0";
    poolSize.textContent = "0";
    crackTime.textContent = "—";
    unicodeFlag.textContent = "NO";

    recommendationsList.innerHTML =
      '<li class="recommendation-placeholder">Start typing to generate a live security assessment.</li>';
  }
})();

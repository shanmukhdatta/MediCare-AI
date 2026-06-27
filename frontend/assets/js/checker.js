// checker.js — symptom search, selection, and submission to the API.

(function () {
  const searchInput = document.getElementById("symptomSearch");
  const suggestionList = document.getElementById("suggestionList");
  const quickAddChips = document.getElementById("quickAddChips");
  const selectedChips = document.getElementById("selectedChips");
  const emptyState = document.getElementById("emptyState");
  const selectedCount = document.getElementById("selectedCount");
  const analyzeBtn = document.getElementById("analyzeBtn");

  // Highest-severity symptoms double as a sensible "commonly reported" quick-add set.
  const QUICK_ADD_IDS = [
    "fatigue", "headache", "high_fever", "vomiting", "nausea",
    "joint_pain", "cough", "chills", "skin_rash", "abdominal_pain",
  ];

  let selected = new Set();

  function renderSuggestions(query) {
    suggestionList.innerHTML = "";
    if (!query.trim()) return;

    const q = query.trim().toLowerCase();
    const candidates = SYMPTOM_CATALOG.filter(
      (s) => !selected.has(s.id) && s.label.toLowerCase().includes(q)
    );

    // Rank symptoms whose name starts with the query above ones that merely contain it,
    // so typing "itch" surfaces "Itching" before "Internal Itching".
    candidates.sort((a, b) => {
      const aStarts = a.label.toLowerCase().startsWith(q) ? 0 : 1;
      const bStarts = b.label.toLowerCase().startsWith(q) ? 0 : 1;
      if (aStarts !== bStarts) return aStarts - bStarts;
      return a.label.length - b.label.length;
    });

    const matches = candidates.slice(0, 8);

    if (matches.length === 0) {
      const empty = document.createElement("div");
      empty.className = "suggestion-item";
      empty.style.cursor = "default";
      empty.innerHTML = `<span class="symptom-label text-soft">No matching symptom found</span>`;
      suggestionList.appendChild(empty);
      return;
    }

    matches.forEach((s) => {
      const item = document.createElement("div");
      item.className = "suggestion-item";
      item.setAttribute("role", "option");
      item.innerHTML = `
        <span class="symptom-label">${s.label}</span>
        <span style="display:flex; align-items:center; gap:0.6rem;">
          <span class="severity-tag">Severity ${s.severity}</span>
          <span class="add-icon">+</span>
        </span>
      `;
      item.addEventListener("click", () => addSymptom(s.id));
      suggestionList.appendChild(item);
    });
  }

  function renderQuickAdd() {
    quickAddChips.innerHTML = "";
    QUICK_ADD_IDS.forEach((id) => {
      const symptom = SYMPTOM_CATALOG.find((s) => s.id === id);
      if (!symptom) return;
      const chip = document.createElement("button");
      chip.type = "button";
      chip.className = "quick-chip" + (selected.has(id) ? " added" : "");
      chip.textContent = symptom.label;
      chip.addEventListener("click", () => {
        if (selected.has(id)) {
          removeSymptom(id);
        } else {
          addSymptom(id);
        }
      });
      quickAddChips.appendChild(chip);
    });
  }

  function renderSelected() {
    selectedChips.innerHTML = "";
    selectedCount.textContent = `(${selected.size})`;

    if (selected.size === 0) {
      selectedChips.appendChild(emptyState);
      analyzeBtn.disabled = true;
      return;
    }

    analyzeBtn.disabled = false;

    selected.forEach((id) => {
      const symptom = SYMPTOM_CATALOG.find((s) => s.id === id);
      if (!symptom) return;
      const chip = document.createElement("span");
      chip.className = "selected-chip";
      chip.innerHTML = `${symptom.label} <button aria-label="Remove ${symptom.label}">&times;</button>`;
      chip.querySelector("button").addEventListener("click", () => removeSymptom(id));
      selectedChips.appendChild(chip);
    });
  }

  function addSymptom(id) {
    selected.add(id);
    searchInput.value = "";
    renderSuggestions("");
    renderQuickAdd();
    renderSelected();
  }

  function removeSymptom(id) {
    selected.delete(id);
    renderQuickAdd();
    renderSelected();
  }

  searchInput.addEventListener("input", (e) => renderSuggestions(e.target.value));

  analyzeBtn.addEventListener("click", async () => {
    if (selected.size === 0) return;

    showLoading(true);
    try {
      const res = await fetch(`${API_BASE_URL}/api/predict`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ symptoms: Array.from(selected) }),
      });

      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.detail || "Something went wrong while analyzing symptoms.");
      }

      const data = await res.json();
      sessionStorage.setItem("medicareai_result", JSON.stringify(data));
      window.location.href = "results.html";
    } catch (err) {
      showLoading(false);
      showError(
        err.message.includes("fetch")
          ? "Couldn't reach the prediction server. Make sure the backend is running on " + API_BASE_URL + "."
          : err.message
      );
    }
  });

  function showLoading(state) {
    let overlay = document.getElementById("loadingOverlay");
    if (!overlay) {
      overlay = document.createElement("div");
      overlay.id = "loadingOverlay";
      overlay.className = "loading-overlay";
      overlay.innerHTML = `<div class="loading-spinner"></div><p>Analyzing your symptoms…</p>`;
      document.body.appendChild(overlay);
    }
    overlay.classList.toggle("active", state);
  }

  function showError(message) {
    let toast = document.getElementById("errorToast");
    if (!toast) {
      toast = document.createElement("div");
      toast.id = "errorToast";
      toast.className = "error-toast";
      document.body.appendChild(toast);
    }
    toast.textContent = message;
    toast.classList.add("show");
    setTimeout(() => toast.classList.remove("show"), 4500);
  }

  renderQuickAdd();
  renderSelected();
})();

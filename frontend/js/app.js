let selectedFile = null;
let installPrompt = null;

function switchTab(tab, btn) {
  document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
  document.querySelectorAll(".panel").forEach((p) => p.classList.remove("active"));
  btn.classList.add("active");
  document.getElementById(`panel-${tab}`).classList.add("active");
  document.getElementById("result-card").classList.remove("visible");
  if (tab === "history") loadHistory();
}

function handleFileSelect(event) {
  selectedFile = event.target.files[0];
  if (selectedFile) {
    document.getElementById("file-label").textContent =
      `Selected: ${selectedFile.name} (${(selectedFile.size / 1024).toFixed(1)} KB)`;
  }
}

function showStatus(message, type = "error") {
  const notification = document.getElementById("status-notification");
  const statusMessage = document.getElementById("status-message");
  notification.className = `status-notification ${type}`;
  statusMessage.textContent = message;
  window.clearTimeout(showStatus.timer);
  showStatus.timer = window.setTimeout(closeStatus, 5000);
}

function closeStatus() {
  document.getElementById("status-notification").className = "status-notification hidden";
}

function setBusy(button, busy, busyText = "Analyzing...") {
  if (!button) return;
  button.disabled = busy;
  button.textContent = busy ? busyText : button.dataset.label;
}

function renderResults(data) {
  const circle = document.getElementById("score-circle");
  const num = document.getElementById("score-num");
  const title = document.getElementById("verdict-title");
  const desc = document.getElementById("verdict-desc");
  const list = document.getElementById("breakdown-list");
  const meta = document.getElementById("extra-meta");

  num.textContent = data.trust_score;
  title.textContent = data.verdict;
  desc.textContent = data.description;

  if (data.trust_score >= 75) circle.style.borderColor = "var(--safe)";
  else if (data.trust_score >= 45) circle.style.borderColor = "var(--warn)";
  else circle.style.borderColor = "var(--danger)";

  list.innerHTML = "";
  data.checks.forEach((item) => {
    const li = document.createElement("li");
    li.className = `breakdown-item ${item.level}`;
    const badgeText = item.penalty === 0 ? "PASS" : `${item.penalty} pts`;
    li.innerHTML = `<span></span><span class="badge ${item.level}">${badgeText}</span>`;
    li.firstElementChild.textContent = item.text;
    list.appendChild(li);
  });

  meta.textContent = data.meta || "";
  document.getElementById("result-card").classList.add("visible");
}

async function handleURLScan() {
  const url = document.getElementById("url-input").value.trim();
  const button = document.querySelector("#panel-url .analyze-btn");
  if (!url) return showStatus("Please enter a URL first.");
  if (url.length > 2048) return showStatus("URL is too long.");

  button.dataset.label ||= button.textContent;
  setBusy(button, true);
  try {
    renderResults(await scanURLApi(url));
  } catch (err) {
    showStatus(`Could not scan URL: ${err.message}. Check that the backend is running on port 8001.`);
  } finally {
    setBusy(button, false);
  }
}

async function handleSMSScan() {
  const msg = document.getElementById("sms-input").value.trim();
  const button = document.querySelector("#panel-sms .analyze-btn");
  if (!msg) return showStatus("Please paste a message first.");
  if (msg.length > 5000) return showStatus("Message exceeds the 5,000-character limit.");

  button.dataset.label ||= button.textContent;
  setBusy(button, true);
  try {
    renderResults(await scanSMSApi(msg));
  } catch (err) {
    showStatus(`Could not scan message: ${err.message}. Check that the backend is running on port 8001.`);
  } finally {
    setBusy(button, false);
  }
}

async function handleMediaScan() {
  const button = document.querySelector("#panel-media .analyze-btn");
  if (!selectedFile) return showStatus("Please select a file first.");
  if (selectedFile.size > 10 * 1024 * 1024) return showStatus("File exceeds the 10 MB limit.");

  button.dataset.label ||= button.textContent;
  setBusy(button, true);
  try {
    renderResults(await scanMediaApi(selectedFile));
  } catch (err) {
    showStatus(`Could not inspect media: ${err.message}`);
  } finally {
    setBusy(button, false);
  }
}

async function loadHistory() {
  const list = document.getElementById("history-list");
  const filter = document.getElementById("history-filter")?.value || null;
  list.innerHTML = '<p class="history-empty">Loading history...</p>';
  try {
    const data = await getHistoryApi(filter);
    if (!data.items.length) {
      list.innerHTML = '<p class="history-empty">No saved scans found.</p>';
      return;
    }

    list.innerHTML = "";
    data.items.forEach((item) => {
      const row = document.createElement("article");
      row.className = `history-item history-${item.trust_score >= 75 ? "safe" : item.trust_score >= 45 ? "warn" : "danger"}`;
      const timestamp = /(?:Z|[+-]\d{2}:?\d{2})$/.test(item.created_at)
        ? item.created_at
        : `${item.created_at}Z`;
      const date = new Date(timestamp).toLocaleString();
      row.innerHTML = `<div><span class="history-type">${item.scan_type.toUpperCase()}</span><strong>${item.trust_score}</strong></div><p></p><small></small>`;
      row.querySelector("p").textContent = item.target_preview;
      row.querySelector("small").textContent = `${item.verdict} • ${date}`;
      list.appendChild(row);
    });
  } catch (err) {
    list.innerHTML = '<p class="history-empty">Unable to load history.</p>';
    showStatus(err.message);
  }
}

async function clearHistory() {
  const filter = document.getElementById("history-filter")?.value || null;
  if (!confirm(filter ? `Clear ${filter} scan history?` : "Clear all scan history?")) return;
  try {
    await clearHistoryApi(filter);
    showStatus("Scan history cleared.", "success");
    await loadHistory();
  } catch (err) {
    showStatus(err.message);
  }
}

async function promptInstall() {
  if (!installPrompt) {
    showStatus("Use the browser menu and choose Install app.", "success");
    return;
  }
  installPrompt.prompt();
  await installPrompt.userChoice;
  installPrompt = null;
}

window.promptInstall = promptInstall;

window.addEventListener("beforeinstallprompt", (event) => {
  installPrompt = event;
  document.getElementById("install-app-btn")?.classList.remove("hidden");
});

window.addEventListener("appinstalled", () => {
  installPrompt = null;
  document.getElementById("install-app-btn")?.classList.add("hidden");
  showStatus("VeriTrust has been installed.", "success");
});

document.getElementById("install-app-btn")?.addEventListener("click", async () => {
  if (!installPrompt) return;
  installPrompt.prompt();
  await installPrompt.userChoice;
  installPrompt = null;
});

if ("serviceWorker" in navigator) {
  window.addEventListener("load", () => {
    navigator.serviceWorker.register("./sw.js").catch(() => {});
  });
}

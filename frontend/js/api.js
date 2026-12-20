const isNativeApp = window.Capacitor?.isNativePlatform?.() || window.location.protocol === "capacitor:" || window.location.hostname === "app.veritrust.local";

const configuredApiUrl = window.VERITRUST_API_URL || localStorage.getItem("veritrust_api_url");
let deployedApiOrigin = null;
const hostname = window.location.hostname;

if (hostname.includes(".devtunnels.ms")) {
  deployedApiOrigin = `${window.location.protocol}//${hostname.replace(/-5501(?=\.)/, "-8002")}`;
} else if (hostname.includes("app.github.dev") && /-5501\.app\.github\.dev$/.test(hostname)) {
  deployedApiOrigin = `${window.location.protocol}//${hostname.replace("-5501.", "-8002.")}`;
}

const API_BASE = configuredApiUrl
  ? `${configuredApiUrl.replace(/\/$/, "")}/api/scan`
  : window.location.hostname === "localhost" || window.location.hostname === "127.0.0.1"
    ? "http://127.0.0.1:8002/api/scan"
    : isNativeApp
      ? "http://10.0.2.2:8002/api/scan"
      : deployedApiOrigin
        ? `${deployedApiOrigin}/api/scan`
        : `${window.location.origin}/api/scan`;

async function scanURLApi(url) {
  const res = await fetch(`${API_BASE}/url`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ url }),
  });
  if (!res.ok) throw new Error("URL scan request failed.");
  return res.json();
}

async function scanSMSApi(message) {
  const res = await fetch(`${API_BASE}/sms`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message }),
  });
  if (!res.ok) throw new Error("SMS scan request failed.");
  return res.json();
}

async function getHistoryApi(scanType = null) {
  const params = new URLSearchParams({ limit: "50" });
  if (scanType) params.set("scan_type", scanType);
  const res = await fetch(`${API_BASE.replace("/api/scan", "")}/api/history?${params}`);
  if (!res.ok) throw new Error("Could not load scan history.");
  return res.json();
}

async function clearHistoryApi(scanType = null) {
  const params = scanType ? `?scan_type=${encodeURIComponent(scanType)}` : "";
  const res = await fetch(`${API_BASE.replace("/api/scan", "")}/api/history${params}`, { method: "DELETE" });
  if (!res.ok) throw new Error("Could not clear scan history.");
  return res.json();
}

async function scanMediaApi(file) {
  const formData = new FormData();
  formData.append("file", file);
  const res = await fetch(`${API_BASE}/media`, {
    method: "POST",
    body: formData,
  });
  if (!res.ok) throw new Error("Media scan request failed.");
  return res.json();
}

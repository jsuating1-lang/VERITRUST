document.getElementById("scanBtn").addEventListener("click", async () => {
  const out = document.getElementById("out");
  out.textContent = "Scanning...";
  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });

  try {
    const res = await fetch("http://127.0.0.1:8000/api/scan/url", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url: tab.url }),
    });
    const data = await res.json();
    out.innerHTML = `<strong>Score: ${data.trust_score}/100</strong><br/>${data.verdict}`;
  } catch {
    out.textContent = "Backend offline (start FastAPI on port 8000).";
  }
});

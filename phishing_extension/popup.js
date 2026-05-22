chrome.tabs.query({ active: true, currentWindow: true }, function (tabs) {
  const currentUrl = tabs[0].url;
  document.getElementById("url").textContent = currentUrl;

  fetch("http://127.0.0.1:5001/predict", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ url: currentUrl }),
  })
    .then((res) => res.json())
    .then((data) => {
      const box = document.getElementById("result-box");

      document.getElementById("status").textContent = data.label;
      document.getElementById("risk").textContent = data.risk;
      document.getElementById("reason").textContent = data.reason;

      box.className = data.label === "phishing" ? "phishing" : "safe";
    })
    .catch((err) => {
      console.error(err);
    });
});

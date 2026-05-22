chrome.tabs.onUpdated.addListener((tabId, changeInfo, tab) => {
  if (changeInfo.status === "complete" && tab.url.startsWith("http")) {
    console.log("Checking URL:", tab.url);

    fetch("http://127.0.0.1:5001/predict", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ url: tab.url }),
    })
      .then((response) => res.json())
      .then((data) => {
        if (data.label === "safe") {
          return;
        }
        let message = `Risk: ${Math.round(data.risk * 100)}%`;

        if (data.reasons && data.reasons.length > 0) {
          message += "/nReasons:/n " + data.reasons.join("/n- ");
        }
        chrome.notifications.create({
          type: "basic",
          iconUrl: "icon.png",
          title: "⚠️ Phishing Warning!",
          message: message,
        });
      })
      .catch((err) => console.log("Error:", err));
    console.log("Error contacting backend", err);
  }
});

from flask import Flask, request, jsonify
import joblib
import urllib.parse
import re
import pandas as pd

app = Flask(__name__)
model = joblib.load("phishing_model.pkl")

WHITELIST = ["google.com", "youtube.com", "github.com", "stackoverflow.com"]

def extract_features(url):
    features = {}
    features["url_length"] = len(url)
    features["num_digits"] = sum(c.isdigit() for c in url)
    features["num_dots"] = url.count(".")
    features["num_slashes"] = url.count("/")
    features["num_hyphens"] = url.count("-")
    features["has_at"] = int("@" in url)
    features["has_ip"] = int(bool(re.match(r"^http[s]?://\d+\.\d+\.\d+\.\d+", url)))
    keywords = ["login", "verify", "secure", "update", "free"]
    features["num_keywords"] = sum(k in url.lower() for k in keywords)
    features["https"] = int(url.startswith("https"))
    parsed = urllib.parse.urlparse(url)
    features["domain_length"] = len(parsed.netloc)
    return features

@app.route("/predict", methods=["POST"])
def predict():
    url = request.json.get("url")

    parsed = urllib.parse.urlparse(url)
    domain = parsed.netloc.replace("www.", "")

    for trusted in WHITELIST:
        if domain.endswith(trusted):
            return jsonify({
                "label": "safe",
                "risk": 0.0,
                "reason": "Trusted domain (whitelisted)"
            })

    features = extract_features(url)
    df = pd.DataFrame([features])

    proba = model.predict_proba(df)[0][1]

    if proba > 0.7:
        label = "phishing"
        reason = "Suspicious URL structure and phishing-related keywords"
    else:
        label = "safe"
        reason = "No significant phishing indicators detected"

    return jsonify({
        "label": label,
        "risk": round(float(proba), 2),
        "reason": reason
    })

if __name__ == "__main__":
    app.run(port=5001)



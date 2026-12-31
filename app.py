"""Local inference API for the Fake News Detector Chrome extension.

The model artifacts were trained in the accompanying notebook. Keep the text
normalization here aligned with the notebook's clean_text() implementation.
"""
from pathlib import Path
import pickle
import re

from flask import Flask, jsonify, request
from nltk.corpus import stopwords

ROOT = Path(__file__).resolve().parent
MAX_TEXT_LENGTH = 50_000

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 256 * 1024

# These artifacts are produced by SVM_2.ipynb and are expected at repository root.
with (ROOT / "svm_model.pkl").open("rb") as model_file:
    model = pickle.load(model_file)
with (ROOT / "vectorizer.pkl").open("rb") as vectorizer_file:
    vectorizer = pickle.load(vectorizer_file)

try:
    STOP_WORDS = set(stopwords.words("english"))
except LookupError as exc:
    raise RuntimeError(
        "NLTK English stopwords are missing. Run "
        "python -m nltk.downloader stopwords and restart the API."
    ) from exc


def clean_text(text: str) -> str:
    """Mirror the notebook's lowercase, punctuation and stopword cleanup."""
    text = text.lower()
    text = re.sub(r"[^\w\s]", "", text)
    return " ".join(word for word in text.split() if word not in STOP_WORDS)


@app.get("/health")
def health():
    return jsonify({"status": "ok", "model": "tfidf-svm"})


@app.post("/predict")
def predict():
    payload = request.get_json(silent=True)
    if payload is None:
        payload = request.form

    text = payload.get("text") if hasattr(payload, "get") else None
    if not isinstance(text, str) or not text.strip():
        return jsonify({"error": "Provide non-empty news text in the 'text' field."}), 400
    if len(text) > MAX_TEXT_LENGTH:
        return jsonify({"error": f"Text must be {MAX_TEXT_LENGTH:,} characters or fewer."}), 413

    features = vectorizer.transform([clean_text(text)])
    prediction = int(model.predict(features)[0])
    # The notebook's validation examples use 0 = real and 1 = fake.
    return jsonify({
        "prediction": prediction,
        "label": "fake" if prediction == 1 else "real",
        "notice": "This is a model classification, not a fact-check or verification of the claims."
    })


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)

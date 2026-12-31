# SignalCheck — News Classifier

A Chrome extension that sends pasted news text to a locally running Flask API and classifies it with a TF-IDF + Support Vector Machine (SVM) model.

> **Scope:** SignalCheck is a machine-learning text classifier, not a fact-checking service. Its output is a prediction based on patterns learned from its training dataset. It does not verify claims, sources, dates, images, or context.

## How it works

1. Paste a headline or article excerpt into the Chrome extension.
2. The extension sends the text to the local Flask API at `127.0.0.1:5000`.
3. The API applies the same text normalization approach documented in the training notebook.
4. The fitted TF-IDF vectorizer transforms the text.
5. The SVM model returns a class: `0` (real) or `1` (fake), based on the notebook's validation examples.

## Model and reported evaluation

The committed `SVM_2.ipynb` records the following experiment:

| Item | Recorded value |
|---|---|
| Classifier | scikit-learn SVC |
| Kernel | RBF |
| TF-IDF maximum features | 5,000 |
| Hyperparameter search | GridSearchCV, 5-fold CV |
| Selected C | 10 |
| Selected gamma | scale |
| Recorded test accuracy | 0.916 (91.6%) |

The notebook also records a cross-validation warning: the least-populated class had only one sample in the data passed to the 5-fold split. Treat the reported accuracy as a historical experiment result, not a guarantee of real-world performance. Re-run the experiment with a verified, stratified split and class-distribution report before making stronger performance claims.

## Repository layout

```text
.
├── app.py
├── popup.html
├── popup.css
├── popup.js
├── manifest.json
├── svm_model.pkl
├── vectorizer.pkl
├── SVM_2.ipynb
├── train.csv
├── test.csv
├── val.csv
└── requirements.txt
```

## Setup

### 1. Create an environment and install dependencies

Python 3.10–3.11 is recommended for the legacy serialized scikit-learn artifacts.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m nltk.downloader stopwords
```

On Windows PowerShell, activate the environment with:

```powershell
.venv\Scripts\Activate.ps1
```

### 2. Start the local API

Run from the repository root:

```bash
python app.py
```

The API listens on `http://127.0.0.1:5000`.

Check its health:

```bash
curl http://127.0.0.1:5000/health
```

Example prediction request:

```bash
curl -X POST http://127.0.0.1:5000/predict \
  -H "Content-Type: application/json" \
  -d '{"text":"Paste a news article excerpt here"}'
```

### 3. Load the Chrome extension

1. Open `chrome://extensions`.
2. Enable **Developer mode**.
3. Select **Load unpacked**.
4. Choose this repository directory (the folder containing `manifest.json`).
5. Keep the Flask API running and open the SignalCheck extension from the Chrome toolbar.

## API

### `GET /health`

Returns API status and model identifier.

### `POST /predict`

Request:

```json
{"text":"News headline or article text"}
```

Successful response:

```json
{
  "prediction": 0,
  "label": "real",
  "notice": "This is a model classification, not a fact-check or verification of the claims."
}
```

The API accepts JSON and form-encoded input, rejects empty text, and limits input length to 50,000 characters.

## Important limitations

- The extension currently analyses text pasted by the user; it does not automatically extract article text from arbitrary webpages.
- The API and model run locally. The extension requires the local Flask server to be running.
- Predictions reflect the training dataset and may reproduce its biases, time period, source patterns, and labeling errors.
- The serialized model files are version-sensitive. If loading fails under a different scikit-learn version, use the pinned dependencies or retrain and export the model in a controlled environment.
- Do not use this classifier as the sole basis for sharing, suppressing, or judging news.

## Training

The original experiment is documented in `SVM_2.ipynb`. The notebook and datasets are retained as historical training materials. Review label balance, missing values, duplicate records, data leakage, and train/test separation before retraining or reporting new metrics.

## License

No license is currently specified. Add a license before accepting external contributions or permitting reuse.

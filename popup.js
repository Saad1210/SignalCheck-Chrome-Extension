const API_BASE = "http://127.0.0.1:5000";
const form = document.getElementById("news-form");
const textInput = document.getElementById("news-text");
const submitButton = document.getElementById("submit-button");
const apiStatus = document.getElementById("api-status");
const result = document.getElementById("result");
const resultTitle = document.getElementById("result-title");
const resultCopy = document.getElementById("result-copy");
const errorMessage = document.getElementById("error-message");
const charCount = document.getElementById("char-count");

textInput.addEventListener("input", () => {
  charCount.textContent = `${textInput.value.length.toLocaleString()} / 50,000`;
});

async function checkApi() {
  try {
    const response = await fetch(`${API_BASE}/health`);
    if (!response.ok) throw new Error("API unavailable");
    apiStatus.textContent = "API connected";
    apiStatus.className = "status status-online";
  } catch {
    apiStatus.textContent = "API offline";
    apiStatus.className = "status status-offline";
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const text = textInput.value.trim();
  result.hidden = true;
  errorMessage.hidden = true;

  if (!text) {
    errorMessage.textContent = "Paste some news text before analysing.";
    errorMessage.hidden = false;
    return;
  }

  submitButton.disabled = true;
  submitButton.textContent = "Analysing…";

  try {
    const response = await fetch(`${API_BASE}/predict`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text })
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || "The API could not analyse this text.");

    resultTitle.textContent = `Classified as ${data.label}`;
    resultCopy.textContent = data.notice;
    result.hidden = false;
  } catch (error) {
    errorMessage.textContent = error.message.includes("Failed to fetch")
      ? "Cannot reach the local API. Start the Flask server and try again."
      : error.message;
    errorMessage.hidden = false;
  } finally {
    submitButton.disabled = false;
    submitButton.innerHTML = 'Analyse text <span aria-hidden="true">→</span>';
  }
});

checkApi();

const sourceText = document.getElementById("sourceText");
const targetText = document.getElementById("targetText");
const sourceLanguage = document.getElementById("sourceLanguage");
const targetLanguage = document.getElementById("targetLanguage");
const charCount = document.getElementById("charCount");
const statusText = document.getElementById("statusText");

const clearBtn = document.getElementById("clearBtn");
const copyBtn = document.getElementById("copyBtn");
const swapBtn = document.getElementById("swapBtn");
const translateBtn = document.getElementById("translateBtn");
const spinner = document.getElementById("spinner");

function buildOption(value, label, selected = false) {
    const option = document.createElement("option");
    option.value = value;
    option.textContent = label;
    option.selected = selected;
    return option;
}

async function loadLanguages() {
    try {
        const response = await fetch("/api/languages");
        if (!response.ok) {
            throw new Error("Unable to load languages");
        }

        const data = await response.json();
        if (!data.success || !Array.isArray(data.languages)) {
            throw new Error("Invalid language payload");
        }

        sourceLanguage.innerHTML = "";
        targetLanguage.innerHTML = "";

        sourceLanguage.appendChild(buildOption("auto", "Detect language", true));

        for (const language of data.languages) {
            if (!language.code || !language.name) {
                continue;
            }

            sourceLanguage.appendChild(buildOption(language.code, language.name));
            targetLanguage.appendChild(
                buildOption(language.code, language.name, language.code === "en")
            );
        }

        statusText.textContent = "Ready";
    } catch (error) {
        statusText.textContent = "Could not load languages";
    }
}

function updateCharacterCount() {
	const count = sourceText.value.length;
	charCount.textContent = `${count} characters`;
}

async function runTranslate() {
    const text = sourceText.value.trim();
    if (!text) {
        statusText.textContent = "Ready";
        return;
    }

    statusText.textContent = "Translating...";
    targetText.value = "";
    translateBtn.disabled = true;
    spinner.style.display = "inline-block";

    try {
        const response = await fetch("/translate", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                text: text,
                source: sourceLanguage.value,
                target: targetLanguage.value
            })
        });

        if (!response.ok) {
            const errorData = await response.json().catch(() => ({}));
            throw new Error(errorData.error || "Translation failed");
        }

        const data = await response.json();
        targetText.value = data.translatedText;

        if (sourceLanguage.value === "auto" && data.source) {
            const detectedLabel = sourceLanguage.querySelector(`option[value="${data.source}"]`)?.textContent || data.source;
            statusText.textContent = `Translation complete (detected: ${detectedLabel})`;
        } else {
            statusText.textContent = "Translation complete";
        }
    } catch (error) {
        targetText.value = "";
        statusText.textContent = `Error: ${error.message}`;
    } finally {
        translateBtn.disabled = false;
        spinner.style.display = "none";
    }
}

sourceText.addEventListener("input", updateCharacterCount);

clearBtn.addEventListener("click", () => {
	sourceText.value = "";
	targetText.value = "";
	updateCharacterCount();
	statusText.textContent = "Cleared";
});

copyBtn.addEventListener("click", async () => {
	if (!targetText.value.trim()) {
		statusText.textContent = "Nothing to copy";
		return;
	}

	try {
		await navigator.clipboard.writeText(targetText.value);
		statusText.textContent = "Output copied";
	} catch (error) {
		statusText.textContent = "Copy blocked by browser";
	}
});

swapBtn.addEventListener("click", () => {
	if (sourceLanguage.value === "auto") {
		sourceLanguage.value = targetLanguage.value;
	} else {
		const prevSource = sourceLanguage.value;
		sourceLanguage.value = targetLanguage.value;
		targetLanguage.value = prevSource;
	}
});

translateBtn.addEventListener("click", () => {
	runTranslate();
});

updateCharacterCount();
loadLanguages();

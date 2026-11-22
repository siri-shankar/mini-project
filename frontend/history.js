// ======================================
// MEDIKIOSK - MEDICAL HISTORY JAVASCRIPT
// ======================================

// Get HTML elements
const historyForm = document.getElementById("historyForm");

const patientIdInput = document.getElementById("patientId");

const historyTextInput = document.getElementById("historyText");

const historyMessage = document.getElementById("historyMessage");

const saveButton = document.getElementById("saveButton");

const loadHistoryButton =
    document.getElementById("loadHistoryButton");

const historyList = document.getElementById("historyList");


// ======================================
// 1. SAVE MEDICAL HISTORY (POST API)
// ======================================

historyForm.addEventListener("submit", async function(event) {

    event.preventDefault();

    const patientId = patientIdInput.value.trim();

    const historyText = historyTextInput.value.trim();

    if (!patientId || Number(patientId) <= 0) {
        historyMessage.textContent = "Enter a valid Patient ID.";
        return;
    }

    if (!historyText) {
        historyMessage.textContent =
            "Please enter medical history.";
        return;
    }

    try {

        saveButton.disabled = true;
        saveButton.textContent = "Saving...";

        historyMessage.textContent = "";

        const response = await fetch(
            `/api/patients/${encodeURIComponent(patientId)}/history`,
            {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    history_text: historyText
                })
            }
        );

        const result = await response.json();

        if (!response.ok) {
            throw new Error(
                result.error || "Unable to save medical history."
            );
        }

        historyMessage.textContent =
            "Medical history saved successfully!";

        historyMessage.style.color = "green";

        historyTextInput.value = "";

        console.log("History saved:", result);

    }

    catch (error) {

        console.error("History saving error:", error);

        historyMessage.textContent = error.message;
        historyMessage.style.color = "red";

    }

    finally {

        saveButton.disabled = false;
        saveButton.textContent = "Save Medical History";

    }

});


// ======================================
// 2. LOAD MEDICAL HISTORY (GET API)
// ======================================

loadHistoryButton.addEventListener("click", async function() {

    const patientId = patientIdInput.value.trim();

    if (!patientId || Number(patientId) <= 0) {

        historyMessage.textContent =
            "Enter a valid Patient ID.";

        historyMessage.style.color = "red";

        return;
    }

    try {

        loadHistoryButton.disabled = true;
        loadHistoryButton.textContent = "Loading...";

        historyList.textContent = "";

        const response = await fetch(
            `/api/patients/${encodeURIComponent(patientId)}/history`,
            {
                method: "GET"
            }
        );

        const histories = await response.json();

        if (!response.ok) {
            throw new Error(
                histories.error || "Unable to load medical history."
            );
        }

        if (!Array.isArray(histories) || histories.length === 0) {

            historyList.textContent =
                "No medical history found.";

            return;
        }

        histories.forEach(function(history, index) {

            const historyCard = document.createElement("div");

            historyCard.className = "history-item";

            const heading = document.createElement("h3");

            heading.textContent =
                "Medical History " + (index + 1);

            const content = document.createElement("p");

            content.textContent =
                history.history_text || "No details available.";

            historyCard.appendChild(heading);
            historyCard.appendChild(content);

            historyList.appendChild(historyCard);

        });

        historyMessage.textContent =
            "Medical history loaded successfully.";

        historyMessage.style.color = "green";

    }

    catch (error) {

        console.error("History loading error:", error);

        historyMessage.textContent = error.message;
        historyMessage.style.color = "red";

    }

    finally {

        loadHistoryButton.disabled = false;
        loadHistoryButton.textContent = "View Medical History";

    }

});

// ======================================
// 3. GENERATE AI MEDICAL SUMMARY
// ======================================

const generateSummaryButton =
    document.getElementById("generateSummaryButton");

const summaryResult =
    document.getElementById("summaryResult");


generateSummaryButton.addEventListener("click", async function() {

    const patientId = patientIdInput.value.trim();

    if (!patientId || Number(patientId) <= 0) {
        summaryResult.textContent = "Enter a valid Patient ID.";
        return;
    }

    try {

        generateSummaryButton.disabled = true;

        generateSummaryButton.textContent =
            "Generating AI Summary...";

        summaryResult.textContent =
            "Please wait. Generating summary...";

        const response = await fetch(
            `/api/patients/${encodeURIComponent(patientId)}/generate-summary`,
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                }
            }
        );

        const result = await response.json();

        if (!response.ok) {
            throw new Error(
                result.error || "Unable to generate AI summary."
            );
        }

        // Display generated summary safely
        summaryResult.textContent = "";

        const heading = document.createElement("h3");
        heading.textContent = "AI Medical Summary";

        const summaryText = document.createElement("pre");
        summaryText.textContent = result.summary;

        summaryText.style.whiteSpace = "pre-wrap";
        summaryText.style.fontFamily = "Arial, sans-serif";
        summaryText.style.padding = "15px";

        summaryResult.appendChild(heading);
        summaryResult.appendChild(summaryText);

        console.log("AI Summary:", result.summary);

    }

    catch (error) {

        console.error("AI Summary Error:", error);

        summaryResult.textContent =
            "Error: " + error.message;

    }

    finally {

        generateSummaryButton.disabled = false;

        generateSummaryButton.textContent =
            "Generate AI Summary";

    }

});
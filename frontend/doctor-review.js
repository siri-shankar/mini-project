// ==========================================
// MEDIKIOSK - DOCTOR REVIEW
// Flask Backend Integration
// ==========================================

const params = new URLSearchParams(window.location.search);
const patientId = params.get("patient_id");

const reviewForm = document.getElementById("doctorReviewForm");
const submitButton = document.getElementById("submitReview");

const errorMessage = document.getElementById("errorMessage");
const successMessage = document.getElementById("successMessage");

let currentSummaryId = null;

// ==========================================
// API REQUEST FUNCTION
// ==========================================

async function apiRequest(url, options = {}) {

    const response = await fetch(url, options);

    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.error || "API request failed.");
    }

    return data;
}

// Handle different API response formats
function getArray(data, ...keys) {

    if (Array.isArray(data)) return data;

    for (const key of keys) {
        if (Array.isArray(data?.[key])) {
            return data[key];
        }
    }

    return [];
}

function getObject(data, key) {
    return data?.[key] || data || {};
}

// ==========================================
// LOAD PATIENT INFORMATION
// ==========================================

async function loadPatientDetails() {

    if (!patientId || !/^\d+$/.test(patientId)) {

        showError("Invalid patient ID.");
        reviewForm.hidden = true;
        return;
    }

    try {

        const data = await apiRequest(
            `/api/patients/${patientId}`
        );

        const patient = getObject(data, "patient");

        document.getElementById("patientName").textContent =
            patient.patient_name || patient.name || "-";

        document.getElementById("patientId").textContent =
            patient.patient_id || patient.id || patientId;

        document.getElementById("patientAge").textContent =
            patient.age ?? "-";

        document.getElementById("patientGender").textContent =
            patient.gender || "-";

        document.getElementById("patientLanguage").textContent =
            patient.preferred_language || patient.language || "-";

        document.getElementById("pageStatus").textContent =
            "Patient information loaded successfully.";

    } catch (error) {

        showError("Patient information: " + error.message);
        document.getElementById("pageStatus").textContent =
            "Unable to load patient information.";

        reviewForm.hidden = true;
        return;
    }

    // Load other sections independently
    await Promise.allSettled([
        loadMedicalHistory(),
        loadDocuments(),
        loadAISummary(),
        loadPreviousReview()
    ]);
}

// ==========================================
// LOAD MEDICAL HISTORY
// ==========================================

async function loadMedicalHistory() {

    const container =
        document.getElementById("historyContainer");

    try {

        const data = await apiRequest(
            `/api/patients/${patientId}/history`
        );

        const histories = getArray(
            data, "history", "histories", "medical_history"
        );

        container.replaceChildren();

        if (histories.length === 0) {

            container.textContent =
                "No medical history available.";

            return;
        }

        histories.forEach((history, index) => {

            const block = document.createElement("div");
            block.className = "info-block";

            const heading = document.createElement("h3");
            heading.textContent = `Medical History ${index + 1}`;

            block.appendChild(heading);

            const ignoredKeys = [
                "history_id",
                "patient_id"
            ];

            const entries = Object.entries(history)
                .filter(([key, value]) =>
                    !ignoredKeys.includes(key) &&
                    value !== null &&
                    value !== ""
                );

            entries.forEach(([key, value]) => {

                const paragraph = document.createElement("p");

                const label = key
                    .replace(/_/g, " ")
                    .replace(/\b\w/g, char => char.toUpperCase());

                paragraph.textContent =
                    `${label}: ${String(value)}`;

                block.appendChild(paragraph);
            });

            container.appendChild(block);
        });

    } catch (error) {

        container.textContent =
            "Unable to load medical history: " + error.message;
    }
}

// ==========================================
// LOAD UPLOADED DOCUMENTS
// ==========================================

async function loadDocuments() {

    const container =
        document.getElementById("documentsContainer");

    try {

        const data = await apiRequest(
            `/api/patients/${patientId}/documents`
        );

        // Get uploaded documents from API
        const documents = getArray(data, "documents");

        container.replaceChildren();

        if (documents.length === 0) {

            container.textContent =
                "No uploaded documents available.";

            return;
        }

        documents.forEach(medicalDoc => {

            const item = document.createElement("div");
            item.className = "document-item";

            const name = document.createElement("span");

            name.textContent =
                medicalDoc.file_name || "Unnamed document";

            const tag = document.createElement("span");
            tag.className = "file-tag";

            tag.textContent =
                medicalDoc.document_type || "Medical Document";

            item.append(name, tag);
            container.appendChild(item);

        });

    } catch (error) {

        container.textContent =
            "Unable to load documents: " + error.message;
    }
}
// ==========================================
// LOAD AI SUMMARY
// ==========================================

async function loadAISummary() {

    const summaryElement =
        document.getElementById("aiSummary");

    const summaryInfo =
        document.getElementById("summaryInfo");

    try {

        const data = await apiRequest(
            `/api/patients/${patientId}/summaries`
        );

        const summaries = getArray(data, "summaries");

        const latestSummary = summaries[0];

        if (!latestSummary) {

            summaryElement.textContent =
                "No AI summary has been generated yet.";

            summaryInfo.textContent =
                "An AI summary is required before review.";

            submitButton.disabled = true;

            return;
        }

        currentSummaryId =
            latestSummary.summary_id || null;

        summaryElement.textContent =
            latestSummary.summary_text ||
            latestSummary.summary ||
            "Summary content unavailable.";

        summaryInfo.textContent =
            "Generated: " +
            (latestSummary.generated_at || "Date unavailable");

        // Only enable saving if a summary exists.
        submitButton.disabled = false;

    } catch (error) {

        summaryElement.textContent =
            "Unable to load AI summary.";

        summaryInfo.textContent = error.message;

        submitButton.disabled = true;
    }
}

// ==========================================
// LOAD PREVIOUS DOCTOR REVIEW
// ==========================================

async function loadPreviousReview() {

    const card =
        document.getElementById("previousReviewCard");

    const container =
        document.getElementById("previousReviewContainer");

    try {

        const data = await apiRequest(
            `/api/patients/${patientId}/review`
        );

        console.log("Previous Review API:", data);

        const review = data.review || data;

        container.replaceChildren();

        if (review.doctor_notes) {

            const notes = document.createElement("p");

            notes.style.whiteSpace = "pre-wrap";
            notes.textContent = review.doctor_notes;

            container.appendChild(notes);

            const date = document.createElement("p");

            date.textContent =
                "Reviewed At: " +
                (review.reviewed_at || "Not available");

            container.appendChild(date);

            card.hidden = false;

        } else {

            container.textContent =
                "No previous doctor review available.";

            card.hidden = false;
        }

        const status =
            document.getElementById("patientStatus");

        if (status && review.review_status) {

            status.textContent = review.review_status;
            status.className = "status reviewed";
        }

    } catch (error) {

        console.error("Previous review error:", error);

        container.textContent =
            "Unable to load previous review.";

        card.hidden = false;
    }
}

// ==========================================
 // SAVE DOCTOR REVIEW
 // ==========================================

reviewForm.addEventListener("submit", async function(event) {

    event.preventDefault();

    const doctorName =
        document.getElementById("doctorName").value.trim();

    const observations =
        document.getElementById("observations").value.trim();

    const decision =
        document.getElementById("decision").value;

    if (!doctorName || !observations || !decision) {
        showError("Please complete all required fields.");
        return;
    }

    if (!currentSummaryId) {
        showError("A saved AI summary is required.");
        console.error("Summary ID:", currentSummaryId);
        return;
    }

    const confirmed = confirm(
        "Are you sure you want to save this doctor review?"
    );

    if (!confirmed) return;

    const doctorNotes =
        `Doctor: ${doctorName}\n` +
        `Decision: ${decision}\n` +
        `Observations: ${observations}`;

    submitButton.disabled = true;
    submitButton.textContent = "Saving Review...";
    errorMessage.textContent = "";

    try {

        console.log("Submitting Summary ID:", currentSummaryId);

        const result = await apiRequest(
            `/api/patients/${patientId}/review`,
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    summary_id: currentSummaryId,
                    doctor_notes: doctorNotes
                })
            }
        );

        document.getElementById("savedDoctor").textContent =
            "Doctor: " + doctorName;

        document.getElementById("savedDecision").textContent =
            "Decision: " + decision;

        document.getElementById("savedObservations").textContent =
            "Observations: " + observations;

        const finalStatus =
            document.getElementById("finalStatus");

        finalStatus.textContent =
            result.review_status || "Reviewed";

        finalStatus.className = "status reviewed";

        successMessage.classList.remove("hidden");

        const patientStatus =
            document.getElementById("patientStatus");

        patientStatus.textContent =
            result.review_status || "Reviewed";

        patientStatus.className = "status reviewed";

        document.getElementById("pageStatus").textContent =
            "Doctor review saved successfully.";

        successMessage.scrollIntoView({
            behavior: "smooth",
            block: "center"
        });

    } catch (error) {

        showError("Unable to save review: " + error.message);
        console.error(error);

    } finally {

        submitButton.disabled = false;
        submitButton.textContent = "Save Doctor Review";
    }
});
// ==========================================
// INITIALIZE PAGE
// ==========================================

loadPatientDetails();
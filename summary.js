
// ======================================
// MEDIKIOSK - MEDICAL SUMMARY
// ======================================

// HTML elements
const printButton = document.getElementById("printButton");
const generateSummaryButton = document.getElementById("generateSummaryButton");

const patientName = document.getElementById("patientName");
const patientIdElement = document.getElementById("patientId");
const patientAge = document.getElementById("patientAge");
const patientGender = document.getElementById("patientGender");
const patientLanguage = document.getElementById("patientLanguage");
const patientAvatar = document.getElementById("patientAvatar");
const recordStatus = document.getElementById("recordStatus");

const summarySymptoms = document.getElementById("summarySymptoms");
const summaryDuration = document.getElementById("summaryDuration");
const summarySeverity = document.getElementById("summarySeverity");
const summaryConditions = document.getElementById("summaryConditions");
const summarySurgeries = document.getElementById("summarySurgeries");
const summaryMedications = document.getElementById("summaryMedications");
const summaryAllergies = document.getElementById("summaryAllergies");

const generatedSummary = document.getElementById("generatedSummary");
const summaryDraftStatus = document.getElementById("summaryDraftStatus");
const summaryError = document.getElementById("summaryError");
const markReviewedButton =
    document.getElementById("markReviewedButton");

const doctorNotes =
    document.getElementById("doctorNotes");

const reviewMessage =
    document.getElementById("reviewMessage");

// Store the latest summary ID
let currentSummaryId = null;
// Identify whether the page is opened by a doctor or patient
const isDoctor = Boolean(sessionStorage.getItem("doctor_email"));

const activePatientId = isDoctor
    ? sessionStorage.getItem("selected_patient_id")
    : sessionStorage.getItem("patient_id");


// ======================================
// DISPLAY PATIENT DETAILS
// ======================================

function displayPatient(patient) {

    patientName.textContent = patient.name || "Patient";

    patientIdElement.textContent =
        `Patient ID: ${patient.patient_id || patient.id}`;

    patientAge.textContent =
        `Age: ${patient.age ?? "Not available"}`;

    patientGender.textContent =
        `Gender: ${patient.gender || "Not available"}`;

    patientLanguage.textContent =
        `Language: ${patient.language || "Not available"}`;

    patientAvatar.textContent =
        (patient.name || "P").charAt(0).toUpperCase();

    recordStatus.textContent = "Record Loaded";
}


// ======================================
// DISPLAY MEDICAL HISTORY
// ======================================

function displayHistory(historyRecords) {

    if (!historyRecords || historyRecords.length === 0) {
        summarySymptoms.textContent = "No history submitted.";
        summaryDuration.textContent = "Not available";
        summarySeverity.textContent = "Not available";
        summaryConditions.textContent = "Not available";
        summarySurgeries.textContent = "Not available";
        summaryMedications.textContent = "Not available";
        summaryAllergies.textContent = "Not available";
        return;
    }

    // Use the latest history record
    const latestHistory = historyRecords[0];
    const historyText = latestHistory.history_text || "";

    function extractValue(label) {

        const lines = historyText.split("\n");

        const matchingLine = lines.find(line =>
            line.toLowerCase().trim().startsWith(label.toLowerCase() + ":")
        );

        return matchingLine
            ? matchingLine.substring(matchingLine.indexOf(":") + 1).trim()
            : "Not available";
    }

    summarySymptoms.textContent =
        latestHistory.symptoms || extractValue("Symptoms");

    summaryDuration.textContent =
        extractValue("Duration");

    summarySeverity.textContent =
        extractValue("Severity");

    summaryConditions.textContent =
        latestHistory.previous_illnesses || extractValue("Existing conditions");

    summarySurgeries.textContent =
        extractValue("Surgeries");

    summaryMedications.textContent =
        latestHistory.medications || extractValue("Medications");

    summaryAllergies.textContent =
        latestHistory.allergies || extractValue("Allergies");
}


// ======================================
// DISPLAY SAVED MEDICAL SUMMARY
// ======================================

function displaySavedSummary(summary) {

    if (!summary) {
        generatedSummary.textContent =
            "No medical summary has been generated yet.";

        summaryDraftStatus.textContent = "Not Generated";
        currentSummaryId = null;
        return;
    }

    generatedSummary.textContent =
        summary.summary_text || "Summary content unavailable.";

    currentSummaryId = summary.summary_id;

    summaryDraftStatus.textContent =
        summary.review_status || "Pending Review";
}


// ======================================
// LOAD PATIENT DOCUMENTS
// ======================================


async function loadDocuments(patientId) {

    const documentsList = document.getElementById("documentsList");
    const documentCount = document.getElementById("documentCount");

    try {

        const response = await apiGet(
            `/api/patients/${encodeURIComponent(patientId)}/documents`
        );

        const documents = response.documents || [];

        documentCount.textContent =
            `${documents.length} Document${documents.length !== 1 ? "s" : ""}`;

        documentsList.innerHTML = "";

        if (documents.length === 0) {
            documentsList.textContent = "No medical documents uploaded yet.";
            return;
        }

        documents.forEach(document => {

            const fileName = document.file_name || "Unnamed document";

            const fileExtension =
                fileName.includes(".")
                    ? fileName.split(".").pop().toUpperCase()
                    : "FILE";

            const row = document.createElement("div");
            row.className = "document-row";

            const icon = document.createElement("div");
            icon.className = "document-icon";
            icon.textContent =
                ["PNG", "JPG", "JPEG"].includes(fileExtension)
                    ? "🖼️"
                    : "📄";

            const info = document.createElement("div");
            info.className = "document-info";

            const name = document.createElement("strong");
            name.textContent = fileName;

            const details = document.createElement("p");
            details.textContent =
                `${document.document_type || "Medical Document"} · ${
                    document.document_date || "Date not provided"
                }`;

            const label = document.createElement("span");
            label.className = "file-label";
            label.textContent = fileExtension;

            info.appendChild(name);
            info.appendChild(details);

            row.appendChild(icon);
            row.appendChild(info);
            row.appendChild(label);

            documentsList.appendChild(row);
        });

    } catch (error) {

        documentsList.textContent = "Unable to load medical documents.";
        console.error("Document loading error:", error);
    }
}



// ======================================
// LOAD DOCTOR REVIEW STATUS
// ======================================

async function loadDoctorReview(patientId) {

    try {

        const review = await apiGet(
            `/api/patients/${encodeURIComponent(patientId)}/review`
        );

        const reviewStatus = document.getElementById("reviewStatus");
        const doctorNotes = document.getElementById("doctorNotes");
        const reviewMessage = document.getElementById("reviewMessage");

        if (reviewStatus) {
            reviewStatus.textContent =
                review.review_status || "Pending Review";
        }

        if (doctorNotes) {
            if (isDoctor) {
                doctorNotes.value = review.doctor_notes || "";
            } else {
                doctorNotes.value = "";
                doctorNotes.disabled = true;
            }
        }

        const reviewedBy = document.getElementById("reviewedBy");
        const reviewDate = document.getElementById("reviewDate");

        if (reviewedBy) {
            reviewedBy.textContent = review.reviewed_at
                ? "Doctor"
                : "Not assigned";
        }

        if (reviewDate) {
            reviewDate.textContent = review.reviewed_at
                ? new Date(review.reviewed_at).toLocaleString()
                : "Not available";
        }

        if (reviewMessage) {
            reviewMessage.textContent = review.reviewed_at
                ? "A doctor has reviewed this summary."
                : "This summary is waiting for doctor review.";
        }

    } catch (error) {

        console.error("Unable to load doctor review:", error);
    }
}


// ======================================
// LOAD ALL SUMMARY PAGE DATA
// ======================================

async function loadSummaryPage() {

    const patientId = activePatientId;

    if (!patientId) {

        summaryError.textContent =
            "Patient ID not found. Please register the patient first.";

        generatedSummary.textContent =
            "Unable to load medical summary.";

        return;
    }

    summaryError.textContent = "";

    try {

        // Load patient details
        const patient = await apiGet(
            `/api/patients/${encodeURIComponent(patientId)}`
        );

        displayPatient(patient);

        // Load medical history
        const historyRecords = await apiGet(
            `/api/patients/${encodeURIComponent(patientId)}/history`
        );

        const histories = Array.isArray(historyRecords)
            ? historyRecords
            : historyRecords.histories || [];

        displayHistory(histories);

        // Load saved summaries
        const summaryResponse = await apiGet(
            `/api/patients/${encodeURIComponent(patientId)}/summaries`
        );

        const summaries = Array.isArray(summaryResponse)
            ? summaryResponse
            : summaryResponse.summaries || [];

        // Display latest saved summary
        displaySavedSummary(summaries.length > 0 ? summaries[0] : null);
        // Only doctors can generate summaries and submit reviews
        if (!isDoctor) {
            generateSummaryButton.hidden = true;

            if (markReviewedButton) {
                markReviewedButton.hidden = true;
            }

            if (doctorNotes) {
                doctorNotes.disabled = true;
            }
        }

        // Load documents and doctor review
        await loadDocuments(patientId);
        await loadDoctorReview(patientId);

    } catch (error) {

        summaryError.textContent =
            error.message || "Unable to load patient information.";

        console.error("Summary loading error:", error);
    }
}


// ======================================
// GENERATE NEW MEDICAL SUMMARY
// ======================================

generateSummaryButton.addEventListener("click", async function () {

    const patientId = activePatientId;

    if (!patientId) {
        summaryError.textContent =
            "Patient ID not found. Please register first.";
        return;
    }

    const confirmed = confirm(
        "Do you want to generate a new medical summary?"
    );

    if (!confirmed) return;

    summaryError.textContent = "";

    const originalText = generateSummaryButton.textContent;

    generateSummaryButton.disabled = true;
    generateSummaryButton.textContent = "Generating...";

    try {

        const response = await apiPost(
            `/api/patients/${encodeURIComponent(patientId)}/generate-summary`,
            {}
        );

        generatedSummary.textContent =
            response.summary_text ||
            response.summary ||
            "Summary generated successfully.";

        currentSummaryId = response.summary_id;

        summaryDraftStatus.textContent =
            response.review_status || "Pending doctor review";

        // Refresh doctor review status
        await loadDoctorReview(patientId);

    } catch (error) {

        summaryError.textContent =
            error.message || "Unable to generate medical summary.";

    } finally {

        generateSummaryButton.disabled = false;
        generateSummaryButton.textContent = originalText;
    }
});


// ======================================
// PRINT MEDICAL SUMMARY
// ======================================

printButton.addEventListener("click", function () {
    window.print();
});


// ======================================
// SAVE DOCTOR REVIEW
// ======================================

markReviewedButton.addEventListener("click", async function () {

    const patientId = activePatientId;

    if (!patientId) {
        reviewMessage.textContent =
            "Patient ID not found. Please register first.";
        return;
    }

    if (!currentSummaryId) {
        reviewMessage.textContent =
            "Please generate a medical summary before submitting the review.";
        return;
    }

    const notes = doctorNotes.value.trim();

    if (!notes) {
        reviewMessage.textContent =
            "Please enter the doctor's notes.";
        return;
    }

    const confirmed = confirm(
        "Are you sure you want to mark this medical summary as reviewed?"
    );

    if (!confirmed) return;

    const originalText = markReviewedButton.textContent;

    markReviewedButton.disabled = true;
    markReviewedButton.textContent = "Saving Review...";
    reviewMessage.textContent = "";

    try {

        const response = await apiPost(
            `/api/patients/${encodeURIComponent(patientId)}/review`,
            {
                summary_id: currentSummaryId,
                doctor_notes: notes
            }
        );

        document.getElementById("reviewStatus").textContent =
            response.review_status || "Reviewed";

        document.getElementById("reviewedBy").textContent =
            "Doctor";

        document.getElementById("reviewDate").textContent =
            new Date().toLocaleString();

        reviewMessage.textContent =
            "Doctor review saved successfully.";

        markReviewedButton.textContent = "Reviewed";

    } catch (error) {

        reviewMessage.textContent =
            error.message || "Unable to save doctor review.";

        markReviewedButton.disabled = false;
        markReviewedButton.textContent = originalText;
    }
});

// ======================================
// INITIALIZE SUMMARY PAGE
// ======================================

loadSummaryPage();

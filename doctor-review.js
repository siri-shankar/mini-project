
// ======================================
// MEDIKIOSK - DOCTOR REVIEW
// ======================================

const reviewForm = document.getElementById("doctorReviewForm");

const successMessage = document.getElementById("successMessage");
const savedDoctor = document.getElementById("savedDoctor");
const savedDecision = document.getElementById("savedDecision");
const savedObservations = document.getElementById("savedObservations");
const finalStatus = document.getElementById("finalStatus");

// ======================================
// DOCTOR SESSION AND PATIENT SELECTION
// ======================================

const doctorEmail = sessionStorage.getItem("doctor_email");

const patientId = sessionStorage.getItem("selected_patient_id");

const loggedInDoctorName =
    sessionStorage.getItem("doctor_name");

if (loggedInDoctorName) {
    document.getElementById("doctorName").value =
        loggedInDoctorName;
}

if (!doctorEmail || !loggedInDoctorName) {
    alert("Please log in as a doctor first.");
    window.location.href = "doctor-login.html";
}

let currentSummaryId = null;

// ======================================
// DISPLAY PATIENT INFORMATION
// ======================================

function displayPatient(patient) {
    document.getElementById("patientName").textContent =
        patient.name || "Not available";

    document.getElementById("patientId").textContent =
        patient.patient_id ?? patient.id ?? "Not available";

    document.getElementById("patientAge").textContent =
        patient.age ?? "Not available";

    document.getElementById("patientGender").textContent =
        patient.gender || "Not available";

    document.getElementById("patientLanguage").textContent =
        patient.language || "Not available";
}

// ======================================
// EXTRACT INFORMATION FROM HISTORY
// ======================================

function extractValue(historyText, label) {
    const lines = (historyText || "").split("\n");

    const matchingLine = lines.find(line =>
        line.toLowerCase().trim().startsWith(label.toLowerCase() + ":")
    );

    return matchingLine
        ? matchingLine.substring(matchingLine.indexOf(":") + 1).trim()
        : "Not available";
}

// ======================================
// DISPLAY MEDICAL HISTORY
// ======================================

function displayHistory(histories) {
    const fields = {
        reviewSymptoms: "Not available",
        reviewDuration: "Not available",
        reviewSeverity: "Not available",
        reviewConditions: "Not available",
        reviewSurgeries: "Not available",
        reviewMedications: "Not available",
        reviewAllergies: "Not available"
    };

    if (!histories || histories.length === 0) {
        Object.entries(fields).forEach(([id, value]) => {
            document.getElementById(id).textContent = value;
        });
        return;
    }

    const history = histories[0];
    const historyText = history.history_text || "";

    fields.reviewSymptoms =
        history.symptoms || history.chief_complaint ||
        extractValue(historyText, "Symptoms");

    fields.reviewDuration =
        extractValue(historyText, "Duration");

    fields.reviewSeverity =
        extractValue(historyText, "Severity");

    fields.reviewConditions =
        history.previous_illnesses ||
        extractValue(historyText, "Existing conditions");

    fields.reviewSurgeries =
        extractValue(historyText, "Surgeries");

    fields.reviewMedications =
        history.medications ||
        extractValue(historyText, "Medications");

    fields.reviewAllergies =
        history.allergies ||
        extractValue(historyText, "Allergies");

    Object.entries(fields).forEach(([id, value]) => {
        document.getElementById(id).textContent =
            value || "Not available";
    });
}

// ======================================
// DISPLAY UPLOADED DOCUMENTS
// ======================================

function displayDocuments(documents) {
    const container = document.getElementById("reviewDocuments");

    container.replaceChildren();

    if (!documents || documents.length === 0) {
        container.textContent = "No medical documents uploaded.";
        return;
    }

    documents.forEach(document => {
        const item = document.createElement("div");
        item.className = "document-item";

        const name = document.createElement("span");
        name.textContent = "📄 " +
            (document.file_name || "Unnamed document");

        const tag = document.createElement("span");
        tag.className = "file-tag";
        tag.textContent = document.document_type || "Medical Document";

        item.appendChild(name);
        item.appendChild(tag);

        container.appendChild(item);
    });
}

// ======================================
// DISPLAY AI SUMMARY
// ======================================

function displaySummary(summaries) {
    const summaryElement = document.getElementById("reviewSummary");

    if (!summaries || summaries.length === 0) {
        summaryElement.textContent =
            "No medical summary has been generated yet.";

        currentSummaryId = null;
        return;
    }

    const latestSummary = summaries.reduce((latest, current) => {
        return new Date(current.created_at || 0) >
            new Date(latest.created_at || 0)
            ? current
            : latest;
    });

    currentSummaryId = latestSummary.summary_id;

    summaryElement.textContent =
        latestSummary.summary_text || "Summary content unavailable.";

    const status = document.getElementById("reviewStatus");

    status.textContent =
        latestSummary.review_status || "Pending Review";

    status.className =
        latestSummary.review_status === "Reviewed"
            ? "status reviewed"
            : "status pending";
}

// ======================================
// LOAD EXISTING REVIEW
// ======================================

async function loadExistingReview() {
    try {
        const review = await apiGet(
            `/api/patients/${encodeURIComponent(patientId)}/review`
        );

        if (review.doctor_notes) {
            document.getElementById("observations").value =
                review.doctor_notes;
        }

    } catch (error) {
        console.error("Unable to load previous review:", error);
    }
}

// ======================================
// LOAD ALL PATIENT INFORMATION
// ======================================

async function loadDoctorReviewPage() {
    if (!patientId) {
        alert("Patient ID not found. Please select a patient first.");
        return;
    }

    try {
        const [patient, historyResponse, documentResponse, summaryResponse] =
            await Promise.all([
                apiGet(`/api/patients/${encodeURIComponent(patientId)}`),
                apiGet(`/api/patients/${encodeURIComponent(patientId)}/history`),
                apiGet(`/api/patients/${encodeURIComponent(patientId)}/documents`),
                apiGet(`/api/patients/${encodeURIComponent(patientId)}/summaries`)
            ]);

        displayPatient(patient);

        const histories = Array.isArray(historyResponse)
            ? historyResponse
            : historyResponse.histories || [];

        const documents = documentResponse.documents || [];
        const summaries = Array.isArray(summaryResponse)
            ? summaryResponse
            : summaryResponse.summaries || [];

        displayHistory(histories);
        displayDocuments(documents);
        displaySummary(summaries);

        await loadExistingReview();

    } catch (error) {
        console.error("Doctor review loading error:", error);

        document.getElementById("reviewSymptoms").textContent =
            "Unable to load patient information.";

        document.getElementById("reviewDocuments").textContent =
            "Unable to load documents.";

        document.getElementById("reviewSummary").textContent =
            error.message || "Unable to load medical summary.";
    }
}

// ======================================
// SAVE DOCTOR REVIEW
// ======================================

reviewForm.addEventListener("submit", async function (event) {
    event.preventDefault();

    const doctorName =
        document.getElementById("doctorName").value.trim();

    const observations =
        document.getElementById("observations").value.trim();

    const decision =
        document.getElementById("decision").value;

    if (!doctorName || !observations || !decision) {
        alert("Please complete all required fields.");
        return;
    }

    if (!patientId) {
        alert("Patient ID not found. Please select a patient first.");
        return;
    }

    if (!currentSummaryId) {
        alert("Please generate a medical summary before submitting the review.");
        return;
    }

    const confirmed = confirm(
        "Are you sure you want to submit this doctor review?"
    );

    if (!confirmed) return;

    const submitButton =
        reviewForm.querySelector("button[type='submit']");

    const originalText = submitButton.textContent;

    submitButton.disabled = true;
    submitButton.textContent = "Saving Review...";

    try {
        const doctorNotes =
            `Doctor: ${doctorName}\n` +
            `Decision: ${decision}\n` +
            `Observations: ${observations}`;

        const response = await apiPost(
            `/api/patients/${encodeURIComponent(patientId)}/review`,
            {
                summary_id: currentSummaryId,
                doctor_notes: doctorNotes
            }
        );

        savedDoctor.textContent = "Doctor: " + doctorName;
        savedDecision.textContent = "Decision: " + decision;
        savedObservations.textContent =
            "Observations: " + observations;

        finalStatus.textContent =
            response.review_status || "Reviewed";

        successMessage.classList.remove("hidden");

        document.getElementById("reviewStatus").textContent =
            response.review_status || "Reviewed";

        document.getElementById("reviewStatus").className =
            "status reviewed";

        successMessage.scrollIntoView({
            behavior: "smooth",
            block: "center"
        });

        submitButton.textContent = "Review Saved";

    } catch (error) {
        alert(error.message || "Unable to save doctor review.");

        submitButton.disabled = false;
        submitButton.textContent = originalText;
    }
});

// ======================================
// START PAGE
// ======================================

if (doctorEmail && loggedInDoctorName) {
    loadDoctorReviewPage();
}


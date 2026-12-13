
// ======================================
// MEDIKIOSK - DOCTOR DASHBOARD
// ======================================

const tableBody = document.getElementById("patientTableBody");
const searchInput = document.getElementById("searchInput");
const statusFilter = document.getElementById("statusFilter");
const emptyMessage = document.getElementById("emptyMessage");
const patientDetails = document.getElementById("patientDetails");

const patients = [];

let totalSummaryCount = 0;
// ======================================
// DOCTOR SESSION CHECK
// ======================================

const doctorEmail = sessionStorage.getItem("doctor_email");
const doctorName = sessionStorage.getItem("doctor_name");

if (!doctorEmail || !doctorName) {

    alert("Please log in as a doctor to access this dashboard.");

    window.location.href = "doctor-login.html";

} else {

    document.getElementById("doctorWelcome").textContent =
        `Welcome, ${doctorName}!`;

}
// ======================================
// UPDATE DASHBOARD STATISTICS
// ======================================

function updateStatistics() {
    document.getElementById("totalPatients").textContent =
        patients.length;

    document.getElementById("totalSummaries").textContent =
        totalSummaryCount;

    document.getElementById("pendingReviews").textContent =
        patients.filter(patient =>
            patient.status === "Pending Review"
        ).length;

    document.getElementById("reviewedPatients").textContent =
        patients.filter(patient =>
            patient.status === "Reviewed"
        ).length;
}

// ======================================
// DISPLAY PATIENTS
// ======================================

function displayPatients() {
    const searchText = searchInput.value.toLowerCase().trim();
    const selectedStatus = statusFilter.value;

    const filteredPatients = patients.filter(patient => {
        const matchesSearch =
            patient.name.toLowerCase().includes(searchText) ||
            String(patient.id).toLowerCase().includes(searchText);

        const matchesStatus =
            selectedStatus === "all" ||
            patient.status === selectedStatus;

        return matchesSearch && matchesStatus;
    });

    tableBody.replaceChildren();

    filteredPatients.forEach(patient => {
        const row = document.createElement("tr");

        const values = [
            patient.id,
            patient.name,
            patient.age,
            patient.gender
        ];

        values.forEach(value => {
            const cell = document.createElement("td");
            cell.textContent = value ?? "Not available";
            row.appendChild(cell);
        });

        const statusCell = document.createElement("td");
        const statusBadge = document.createElement("span");

        statusBadge.className =
            "status " +
            (patient.status === "Reviewed" ? "reviewed" : "pending");

        statusBadge.textContent = patient.status;

        statusCell.appendChild(statusBadge);
        row.appendChild(statusCell);

        const actionCell = document.createElement("td");

        const viewButton = document.createElement("button");
        viewButton.className = "view-btn";
        viewButton.textContent = "View Details";

        viewButton.addEventListener("click", function () {
            showPatientDetails(patient.id);
        });

        actionCell.appendChild(viewButton);
        row.appendChild(actionCell);

        tableBody.appendChild(row);
    });

    emptyMessage.hidden = filteredPatients.length !== 0;
}

// ======================================
// SHOW PATIENT DETAILS
// ======================================

function showPatientDetails(patientId) {
    const patient = patients.find(p => String(p.id) === String(patientId));

    if (!patient) return;

    document.getElementById("detailName").textContent =
        patient.name;

    document.getElementById("detailId").textContent =
        `Patient ID: ${patient.id}`;

    document.getElementById("detailAge").textContent =
        patient.age ?? "Not available";

    document.getElementById("detailGender").textContent =
        patient.gender || "Not available";

    document.getElementById("detailSymptoms").textContent =
        patient.symptoms || "Not available";

    document.getElementById("detailStatus").textContent =
        patient.status;

    document.getElementById("detailSummary").textContent =
        patient.summary || "No medical summary generated yet.";

    
    const oldSummaryButton = document.getElementById("viewSummaryButton");
    const oldReviewButton = document.getElementById("viewDoctorReviewButton");

    if (oldSummaryButton) oldSummaryButton.remove();
    if (oldReviewButton) oldReviewButton.remove();

    // View Full Medical Summary button
    const summaryButton = document.createElement("button");

    summaryButton.id = "viewSummaryButton";
    summaryButton.className = "view-btn";
    summaryButton.textContent = "View Full Medical Summary";

    summaryButton.addEventListener("click", function () {
    sessionStorage.setItem("selected_patient_id", patient.id);
    window.location.href = "summary.html";
    });
    // View Doctor Review button
    const reviewButton = document.createElement("button");

    reviewButton.id = "viewDoctorReviewButton";
    reviewButton.className = "view-btn";
    reviewButton.textContent = "View Doctor Review";

    reviewButton.style.marginLeft = "10px";

    reviewButton.addEventListener("click", function () {
    sessionStorage.setItem("selected_patient_id", patient.id);
    window.location.href = "doctor-review.html";
    });

    document.querySelector(".summary-box").appendChild(summaryButton);
    document.querySelector(".summary-box").appendChild(reviewButton);


    patientDetails.hidden = false;

    patientDetails.scrollIntoView({
        behavior: "smooth",
        block: "start"
    });
}

// ======================================
// LOAD PATIENT SUMMARIES AND STATUS
// ======================================

async function loadPatientInformation(patient) {
    const patientId = patient.patient_id ?? patient.id;

    patient.id = patientId;
    patient.status = "Pending Review";
    patient.summary = "";
    patient.symptoms = "Not available";

    try {
        const [historyResponse, summaryResponse] = await Promise.all([
            apiGet(`/api/patients/${encodeURIComponent(patientId)}/history`),
            apiGet(`/api/patients/${encodeURIComponent(patientId)}/summaries`)
        ]);

        const histories = Array.isArray(historyResponse)
            ? historyResponse
            : historyResponse.histories || [];

        const summaries = Array.isArray(summaryResponse)
        ? summaryResponse
        : summaryResponse.summaries || [];

        totalSummaryCount += summaries.length;

        if (histories.length > 0) {
            patient.symptoms =
                histories[0].symptoms ||
                histories[0].chief_complaint ||
                histories[0].history_text ||
                "Not available";
        }

        if (summaries.length > 0) {
            const latestSummary = summaries.reduce((latest, current) => {
                return new Date(current.created_at || 0) >
                    new Date(latest.created_at || 0)
                    ? current
                    : latest;
            });

            patient.summary =
                latestSummary.summary_text || "";

            patient.status =
                latestSummary.review_status === "Reviewed"
                    ? "Reviewed"
                    : "Pending Review";
        }

    } catch (error) {
        console.error(
            `Unable to load information for patient ${patientId}:`,
            error
        );
    }
}

// ======================================
// LOAD ALL REGISTERED PATIENTS
// ======================================

async function loadDashboard() {
    tableBody.innerHTML = `
        <tr>
            <td colspan="6">Loading registered patients...</td>
        </tr>
    `;

    try {
        const response = await apiGet("/api/patients");

        const registeredPatients = Array.isArray(response)
            ? response
            : response.patients || [];

        patients.length = 0;
        totalSummaryCount = 0;

        await Promise.all(
            registeredPatients.map(async patient => {
                await loadPatientInformation(patient);
                patients.push(patient);
            })
        );

        updateStatistics();
        displayPatients();

    } catch (error) {
        tableBody.replaceChildren();

        emptyMessage.hidden = false;
        emptyMessage.textContent =
            error.message || "Unable to load registered patients.";

        console.error("Dashboard loading error:", error);
    }
}

// ======================================
// SEARCH AND FILTER
// ======================================

searchInput.addEventListener("input", displayPatients);
statusFilter.addEventListener("change", displayPatients);

// ======================================
// CLOSE PATIENT DETAILS
// ======================================

document.getElementById("closeDetails").addEventListener("click", function () {
    patientDetails.hidden = true;
});

// ======================================
// LOGOUT
// ======================================

document.getElementById("logoutButton").addEventListener("click", function () {
    const confirmed = confirm(
        "Are you sure you want to leave the Doctor Portal?"
    );

    if (confirmed) {
    sessionStorage.removeItem("doctor_email");
    sessionStorage.removeItem("doctor_name");
    sessionStorage.removeItem("selected_patient_id");

    window.location.href = "doctor-login.html";
    }
});

// ======================================
// START DASHBOARD
// ======================================

if (doctorEmail && doctorName) {
    loadDashboard();
}
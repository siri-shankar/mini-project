// ======================================
// DOCTOR DASHBOARD - LIVE FLASK API
// ======================================

let patients = [];

const tableBody = document.getElementById("patientTableBody");
const searchInput = document.getElementById("searchInput");
const statusFilter = document.getElementById("statusFilter");
const emptyMessage = document.getElementById("emptyMessage");
const patientDetails = document.getElementById("patientDetails");

// ======================================
// API HELPER
// ======================================

async function apiGet(url) {
    const response = await fetch(url);

    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.error || "Unable to retrieve data");
    }

    return data;
}

// ======================================
// LOAD PATIENTS FROM DATABASE
// ======================================

async function loadPatients() {
    tableBody.innerHTML = `
        <tr>
            <td colspan="6">Loading patient records...</td>
        </tr>
    `;

    try {
        const patientData = await apiGet("/api/patients");

        patients = await Promise.all(
            patientData.map(async (patient) => {

                const id = patient.patient_id;

                // Retrieve history, summaries and doctor review
                const [histories, summaryData, review] =
                    await Promise.all([
                        apiGet(`/api/patients/${id}/history`),
                        apiGet(`/api/patients/${id}/summaries`),
                        apiGet(`/api/patients/${id}/review`)
                    ]);

                const latestHistory = histories[0] || {};

                const summaries = summaryData.summaries || [];
                const latestSummary = summaries[0] || {};

                let status = review.review_status ||
                             latestSummary.review_status ||
                             "Pending Review";

                // Normalize review status
                status = status.toLowerCase().includes("reviewed")
                    ? "Reviewed"
                    : "Pending Review";

                return {
                    patientId: id,

                    id: "MK-" + String(id).padStart(4, "0"),

                    name: patient.name,
                    age: patient.age,
                    gender: patient.gender,

                    symptoms:
                        latestHistory.history_text ||
                        "No medical history available",

                    status: status,

                    summary:
                        latestSummary.summary_text ||
                        "AI summary not generated yet.",

                    summaryCount: summaries.length
                };
            })
        );

        updateStatistics();
        displayPatients();

        console.log("Live patient records loaded:", patients);

    } catch (error) {

        console.error("Dashboard loading error:", error);

        tableBody.innerHTML = `
            <tr>
                <td colspan="6">
                    Unable to load patient records.
                    Please check your Flask backend.
                </td>
            </tr>
        `;

        emptyMessage.hidden = true;
    }
}

// ======================================
// UPDATE DASHBOARD STATISTICS
// ======================================

function updateStatistics() {

    document.getElementById("totalPatients").textContent =
        patients.length;

    document.getElementById("totalSummaries").textContent =
        patients.reduce(
            (total, patient) => total + patient.summaryCount,
            0
        );

    document.getElementById("pendingReviews").textContent =
        patients.filter(
            patient => patient.status === "Pending Review"
        ).length;

    document.getElementById("reviewedPatients").textContent =
        patients.filter(
            patient => patient.status === "Reviewed"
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
            patient.id.toLowerCase().includes(searchText) ||
            String(patient.patientId).includes(searchText);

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
            cell.textContent = value;

            row.appendChild(cell);
        });

        // Review status
        const statusCell = document.createElement("td");
        const statusBadge = document.createElement("span");

        statusBadge.className =
            "status " +
            (patient.status === "Reviewed"
                ? "reviewed"
                : "pending");

        statusBadge.textContent = patient.status;

        statusCell.appendChild(statusBadge);
        row.appendChild(statusCell);

        // View details button
        const actionCell = document.createElement("td");
        const viewButton = document.createElement("button");

        viewButton.className = "view-btn";
        viewButton.textContent = "View Details";

        viewButton.addEventListener("click", function () {
            showPatientDetails(patient.patientId);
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

    const patient = patients.find(
        p => String(p.patientId) === String(patientId)
    );

    if (!patient) return;

    document.getElementById("detailName").textContent =
        patient.name || "-";

    document.getElementById("detailId").textContent =
        patient.id || "-";

    document.getElementById("detailAge").textContent =
        patient.age ?? "-";

    document.getElementById("detailGender").textContent =
        patient.gender || "-";

    document.getElementById("detailSymptoms").textContent =
        patient.symptoms || "-";

    document.getElementById("detailStatus").textContent =
        patient.status || "Pending Review";

    document.getElementById("detailSummary").textContent =
        patient.summary || "No AI summary available.";

    // Open Doctor Review button
    let reviewButton =
        document.getElementById("openReviewButton");

    if (!reviewButton) {

        reviewButton = document.createElement("button");

        reviewButton.id = "openReviewButton";
        reviewButton.className = "view-btn";
        reviewButton.textContent = "Open Doctor Review";

        patientDetails.appendChild(reviewButton);
    }

    reviewButton.onclick = function () {

        window.location.href =
            `doctor-review.html?patient_id=${encodeURIComponent(patientId)}`;
    };

    patientDetails.hidden = false;

    patientDetails.scrollIntoView({
        behavior: "smooth",
        block: "start"
    });
}
// ======================================
// SEARCH AND FILTER
// ======================================

searchInput.addEventListener("input", displayPatients);

statusFilter.addEventListener("change", displayPatients);

// ======================================
// CLOSE PATIENT DETAILS
// ======================================

document.getElementById("closeDetails")
    .addEventListener("click", function () {

        patientDetails.hidden = true;
    });

// ======================================
// DOCTOR LOGOUT
// ======================================

document.getElementById("logoutButton")
    .addEventListener("click", function () {

        const confirmed = confirm(
            "Are you sure you want to leave the Doctor Portal?"
        );

        if (confirmed) {
            window.location.href = "/doctor-login.html";
        }
    });

// ======================================
// INITIALIZE DASHBOARD
// ======================================

loadPatients();
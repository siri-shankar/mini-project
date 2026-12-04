
const patients = [
    {
        id: "MK-DEMO-001",
        name: "Demo Patient 1",
        age: 25,
        gender: "Male",
        symptoms: "Headache and mild fever",
        status: "Pending Review",
        summary: "The sample patient reports headache and mild fever for two days. Further clinical evaluation is required."
    },
    {
        id: "MK-DEMO-002",
        name: "Demo Patient 2",
        age: 32,
        gender: "Female",
        symptoms: "Cough and cold",
        status: "Reviewed",
        summary: "The sample patient reports cough and cold symptoms. This illustrative summary requires clinical verification."
    },
    {
        id: "MK-DEMO-003",
        name: "Demo Patient 3",
        age: 45,
        gender: "Male",
        symptoms: "Body pain and fatigue",
        status: "Pending Review",
        summary: "The sample patient reports body pain and fatigue. Additional history and clinical assessment may be required."
    },
    {
        id: "MK-DEMO-004",
        name: "Demo Patient 4",
        age: 28,
        gender: "Female",
        symptoms: "Stomach discomfort",
        status: "Reviewed",
        summary: "The sample patient reports stomach discomfort. This is demonstration content, not a medical assessment."
    }
];

const tableBody = document.getElementById("patientTableBody");
const searchInput = document.getElementById("searchInput");
const statusFilter = document.getElementById("statusFilter");
const emptyMessage = document.getElementById("emptyMessage");

const patientDetails = document.getElementById("patientDetails");

function updateStatistics() {
    document.getElementById("totalPatients").textContent =
        patients.length;

    document.getElementById("totalSummaries").textContent =
        patients.filter(p => p.summary).length;

    document.getElementById("pendingReviews").textContent =
        patients.filter(p => p.status === "Pending Review").length;

    document.getElementById("reviewedPatients").textContent =
        patients.filter(p => p.status === "Reviewed").length;
}

function displayPatients() {
    const searchText = searchInput.value.toLowerCase().trim();
    const selectedStatus = statusFilter.value;

    const filteredPatients = patients.filter(patient => {
        const matchesSearch =
            patient.name.toLowerCase().includes(searchText) ||
            patient.id.toLowerCase().includes(searchText);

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

        const statusCell = document.createElement("td");
        const statusBadge = document.createElement("span");

        statusBadge.className = "status " +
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

function showPatientDetails(patientId) {
    const patient = patients.find(p => p.id === patientId);

    if (!patient) return;

    document.getElementById("detailName").textContent =
        patient.name;

    document.getElementById("detailId").textContent =
        patient.id;

    document.getElementById("detailAge").textContent =
        patient.age;

    document.getElementById("detailGender").textContent =
        patient.gender;

    document.getElementById("detailSymptoms").textContent =
        patient.symptoms;

    document.getElementById("detailStatus").textContent =
        patient.status;

    document.getElementById("detailSummary").textContent =
        patient.summary;

    patientDetails.hidden = false;

    patientDetails.scrollIntoView({
        behavior: "smooth",
        block: "start"
    });
}

searchInput.addEventListener("input", displayPatients);
statusFilter.addEventListener("change", displayPatients);

document.getElementById("closeDetails").addEventListener("click", function () {
    patientDetails.hidden = true;
});

document.getElementById("logoutButton").addEventListener("click", function () {
    const confirmed = confirm("Are you sure you want to leave the Doctor Portal?");

    if (confirmed) {
        window.location.href = "doctor-login.html";
    }
});

updateStatistics();
displayPatients();

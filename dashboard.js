
// ======================================
// MEDIKIOSK - PATIENT DASHBOARD
// ======================================

const logoutBtn = document.getElementById("logoutBtn");
const serviceButtons = document.querySelectorAll(".service-btn");
const messageBox = document.getElementById("messageBox");

// ======================================
// CHECK PATIENT SESSION
// ======================================

const patientId = sessionStorage.getItem("patient_id");

if (!patientId) {
    alert("Please register or log in before accessing the dashboard.");
    window.location.href = "index.html";
}

// ======================================
// SHOW MESSAGE
// ======================================

function showMessage(message) {
    messageBox.textContent = message;
    messageBox.classList.add("show");

    setTimeout(() => {
        messageBox.classList.remove("show");
    }, 3000);
}

// ======================================
// SERVICE BUTTON NAVIGATION
// ======================================

serviceButtons.forEach(button => {
    button.addEventListener("click", function () {

        const serviceName = this.dataset.service;

        if (serviceName === "Medical History") {
            window.location.href = "history.html";
        }
        else if (
            serviceName === "Upload Documents" ||
            serviceName === "Upload Medical Documents"
        ) {
            window.location.href = "documents.html";
        }
        else if (serviceName === "AI Health Assistant") {
            window.location.href = "assistant.html";
        }
        else if (serviceName === "Medical Summary") {
            window.location.href = "summary.html";
        }
        else if (serviceName === "Doctor Review") {
            window.location.href = "doctor-review.html";
        }
        else if (serviceName === "Help & Support") {
            window.location.href = "help.html";
        }
        else {
            showMessage(
                serviceName +
                " will be available after we build and connect this module."
            );
        }
    });
});

// ======================================
// PATIENT LOGOUT
// ======================================

logoutBtn.addEventListener("click", function () {

    const confirmLogout = confirm(
        "Are you sure you want to log out?"
    );

    if (confirmLogout) {

        sessionStorage.removeItem("patient_id");
        sessionStorage.removeItem("patient_name");
        sessionStorage.removeItem("history_id");

        window.location.href = "index.html";
    }
});

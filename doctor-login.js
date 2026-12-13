
const loginForm = document.getElementById("doctorLoginForm");
const emailInput = document.getElementById("doctorEmail");
const passwordInput = document.getElementById("doctorPassword");
const togglePassword = document.getElementById("togglePassword");
const loginMessage = document.getElementById("loginMessage");

// ======================================
// SHOW AND HIDE PASSWORD
// ======================================

togglePassword.addEventListener("click", function () {

    if (passwordInput.type === "password") {
        passwordInput.type = "text";
        togglePassword.textContent = "Hide";
    } else {
        passwordInput.type = "password";
        togglePassword.textContent = "Show";
    }
});


// ======================================
// DOCTOR LOGIN API
// ======================================

loginForm.addEventListener("submit", async function (event) {

    event.preventDefault();

    const email = emailInput.value.trim();
    const password = passwordInput.value;

    loginMessage.textContent = "";

    if (!email || !password.trim()) {
        loginMessage.textContent =
            "Please enter your email and password.";

        loginMessage.style.color = "#dc2626";
        return;
    }

    const submitButton = loginForm.querySelector(
        'button[type="submit"]'
    );

    const originalText = submitButton
        ? submitButton.textContent
        : "";

    if (submitButton) {
        submitButton.disabled = true;
        submitButton.textContent = "Logging in...";
    }
    try {

    const response = await apiPost(
        "/api/doctor/login",
        {
            email: email,
            password: password
        }
    );

    // Check backend response
    if (!response || !response.doctor ||
        !response.doctor.email || !response.doctor.name) {

        throw new Error("Invalid login response from server.");
    }

    // Clear previous patient session
    sessionStorage.removeItem("patient_id");
    sessionStorage.removeItem("patient_name");
    sessionStorage.removeItem("history_id");
    sessionStorage.removeItem("selected_patient_id");

    // Store doctor details
    sessionStorage.setItem(
        "doctor_email",
        response.doctor.email
    );

    sessionStorage.setItem(
        "doctor_name",
        response.doctor.name
    );

    loginMessage.textContent =
        "Login successful! Opening dashboard...";

    loginMessage.style.color = "#15803d";

    setTimeout(function () {
        window.location.href = "doctor-dashboard.html";
    }, 1000);

    }  catch (error) {

        loginMessage.textContent =
            error.message || "Login failed. Please try again.";

        loginMessage.style.color = "#dc2626";

        if (submitButton) {
            submitButton.disabled = false;
            submitButton.textContent = originalText;
        }
    }
});


const loginForm = document.getElementById("doctorLoginForm");
const emailInput = document.getElementById("doctorEmail");
const passwordInput = document.getElementById("doctorPassword");
const togglePassword = document.getElementById("togglePassword");
const loginMessage = document.getElementById("loginMessage");

// Show and hide password
togglePassword.addEventListener("click", function () {
    if (passwordInput.type === "password") {
        passwordInput.type = "text";
        togglePassword.textContent = "Hide";
    } else {
        passwordInput.type = "password";
        togglePassword.textContent = "Show";
    }
});

// Login form submission
loginForm.addEventListener("submit", function (event) {
    event.preventDefault();

    const email = emailInput.value.trim();
    const password = passwordInput.value.trim();

    if (!email || !password) {
        loginMessage.textContent =
            "Please enter your email and password.";
        loginMessage.style.color = "#dc2626";
        return;
    }

    // FRONTEND DEMO ONLY
    // Real doctor authentication will be connected through Flask later.

    loginMessage.textContent = "Login successful! Opening dashboard...";
    loginMessage.style.color = "#15803d";

    setTimeout(function () {
        window.location.href = "doctor-dashboard.html";
    }, 1000);
});

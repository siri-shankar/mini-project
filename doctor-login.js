
const loginForm = document.getElementById("doctorLoginForm");
const emailInput = document.getElementById("doctorEmail");
const passwordInput = document.getElementById("doctorPassword");
const togglePassword = document.getElementById("togglePassword");
const loginMessage = document.getElementById("loginMessage");

togglePassword.addEventListener("click", function () {
    if (passwordInput.type === "password") {
        passwordInput.type = "text";
        togglePassword.textContent = "Hide";
    } else {
        passwordInput.type = "password";
        togglePassword.textContent = "Show";
    }
});

loginForm.addEventListener("submit", function (event) {
    event.preventDefault();

    const email = emailInput.value.trim();
    const password = passwordInput.value.trim();

    if (!email || !password) {
        loginMessage.textContent = "Please enter your email and password.";
        loginMessage.style.color = "#dc2626";
        return;
    }

    loginMessage.textContent =
        "Doctor authentication is not connected yet. Please wait for backend integration.";
    loginMessage.style.color = "#b45309";
});

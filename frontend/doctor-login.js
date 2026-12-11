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

// Doctor login using Flask API
loginForm.addEventListener("submit", async function (event) {
    event.preventDefault();

    const email = emailInput.value.trim();
    const password = passwordInput.value;

    if (!email || !password) {
        loginMessage.textContent = "Please enter your email and password.";
        loginMessage.style.color = "#dc2626";
        return;
    }

    const loginButton = loginForm.querySelector(".login-btn");
    loginButton.disabled = true;
    loginButton.textContent = "Logging in...";

    try {
        const response = await fetch("/api/doctor/login", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            credentials: "same-origin",
            body: JSON.stringify({
                email: email,
                password: password
            })
        });

        const result = await response.json();

        if (response.ok) {
            loginMessage.textContent =
                "Login successful! Opening dashboard...";
            loginMessage.style.color = "#15803d";

            window.location.href = "/doctor-dashboard.html";
        } else {
            loginMessage.textContent =
                result.error || "Invalid email or password.";
            loginMessage.style.color = "#dc2626";
        }

    } catch (error) {
        loginMessage.textContent =
            "Unable to connect to the server. Please try again.";
        loginMessage.style.color = "#dc2626";

    } finally {
        loginButton.disabled = false;
        loginButton.textContent = "Login to Dashboard →";
    }
});
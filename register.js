
// ======================================
// MEDIKIOSK PATIENT REGISTRATION
// BACKEND API INTEGRATION
// ======================================

const registrationForm = document.getElementById("registrationForm");

const fullName = document.getElementById("fullName");
const dob = document.getElementById("dob");
const age = document.getElementById("age");
const mobile = document.getElementById("mobile");
const consent = document.getElementById("consent");

const successMessage = document.getElementById("successMessage");
const successText = document.getElementById("successText");
const registrationError = document.getElementById("registrationError");

const submitButton = registrationForm.querySelector(
    'button[type="submit"]'
);

// ======================================
// 1. PREVENT FUTURE DATE OF BIRTH
// ======================================

const today = new Date();

const localToday = [
    today.getFullYear(),
    String(today.getMonth() + 1).padStart(2, "0"),
    String(today.getDate()).padStart(2, "0")
].join("-");

dob.max = localToday;

// ======================================
// 2. AUTOMATIC AGE CALCULATION
// ======================================

dob.addEventListener("change", function () {

    age.value = "";

    const birthDate = new Date(dob.value + "T00:00:00");

    if (!dob.value || dob.value > localToday) {
        document.getElementById("dobError").textContent =
            "Please select a valid date of birth.";
        return;
    }

    const currentDate = new Date();

    let calculatedAge =
        currentDate.getFullYear() - birthDate.getFullYear();

    const monthDifference =
        currentDate.getMonth() - birthDate.getMonth();

    if (
        monthDifference < 0 ||
        (monthDifference === 0 &&
            currentDate.getDate() < birthDate.getDate())
    ) {
        calculatedAge--;
    }

    age.value = calculatedAge + " years";

    document.getElementById("dobError").textContent = "";
});

// ======================================
// 3. MOBILE NUMBER INPUT
// ======================================

mobile.addEventListener("input", function () {

    mobile.value = mobile.value.replace(/\D/g, "").slice(0, 10);

    document.getElementById("mobileError").textContent = "";
});

// ======================================
// 4. REGISTRATION FORM SUBMISSION
// ======================================

registrationForm.addEventListener("submit", async function (event) {

    event.preventDefault();

    // Clear previous errors

    document.getElementById("nameError").textContent = "";
    document.getElementById("dobError").textContent = "";
    document.getElementById("mobileError").textContent = "";
    document.getElementById("consentError").textContent = "";

    registrationError.textContent = "";

    let isValid = true;

    // Validate name

    const namePattern = /^[\p{L}][\p{L}\p{M} .'-]*$/u;

    if (
        fullName.value.trim().length < 2 ||
        !namePattern.test(fullName.value.trim())
    ) {
        document.getElementById("nameError").textContent =
            "Please enter a valid full name.";

        isValid = false;
    }

    // Validate date of birth

    if (!dob.value || dob.value > localToday) {
        document.getElementById("dobError").textContent =
            "Please select a valid date of birth.";

        isValid = false;
    }

    // Validate mobile number

    const mobilePattern = /^[6-9][0-9]{9}$/;

    if (!mobilePattern.test(mobile.value)) {
        document.getElementById("mobileError").textContent =
            "Enter a valid 10-digit Indian mobile number.";

        isValid = false;
    }

    // Validate required fields

    if (!registrationForm.checkValidity()) {
        registrationForm.reportValidity();
        isValid = false;
    }

    // Validate consent

    if (!consent.checked) {
        document.getElementById("consentError").textContent =
            "Please provide your consent before continuing.";

        isValid = false;
    }

    if (!isValid) {
        return;
    }

    // ======================================
    // 5. PREPARE BACKEND DATA
    // ======================================

    const patientData = {
        name: fullName.value.trim(),
        dob: dob.value,
        gender: document.getElementById("gender").value,
        phone: mobile.value.trim(),
        email: document.getElementById("email").value.trim(),
        language: document.getElementById("language").value,
        address: document.getElementById("address").value.trim(),
        consent: consent.checked
    };

    // ======================================
    // 6. SEND DATA TO FLASK BACKEND
    // ======================================

    submitButton.disabled = true;
    submitButton.textContent = "Registering...";

    try {

        const response = await apiPost(
            "/api/patients",
            patientData
        );
        if (!response || !response.patient_id) {
            throw new Error("Registration response is incomplete. Please try again.");
        }

        // Save patient ID for subsequent pages
        sessionStorage.setItem(
            "patient_id",
            response.patient_id
        );

        sessionStorage.setItem(
            "patient_name",
            response.name || patientData.name
        );

        // Hide form and display success
        registrationForm.hidden = true;
        successMessage.hidden = false;

        successText.textContent =
            "Thank you, " + response.name +
            "! Your patient profile has been successfully saved.";

        // Remove the old demo-only message
        const demoNote = successMessage.querySelector(".demo-note");

        if (demoNote) {
            demoNote.textContent =
                "Your registration has been saved successfully.";
        }

        console.log("Patient registered:", response);

    } catch (error) {

        console.error("Registration error:", error);

        registrationError.textContent = error.message;

    } finally {

        submitButton.disabled = false;
        submitButton.innerHTML =
            'Create Patient Profile <span>→</span>';

    }

});

// ======================================
// 7. GO TO PATIENT DASHBOARD
// ======================================

document.getElementById("backButton").addEventListener(
    "click",
    function () {

        const patientId = sessionStorage.getItem("patient_id");

        if (!patientId) {
            alert("Please complete registration before accessing the dashboard.");
            return;
        }

        window.location.href = "dashboard.html";
    }
);